"""Dispatch each LF-delimited command inside one game frame."""
import re
import secrets

from map_fixture import MAPS, QUEST, field, fixture, lines, map_events, marker, number, record

LIST = '<menu(g:a)(b)(sr:1)(line:3)>选择服务器:|[1p210#6]本地测试服'
MENUS = fixture('menus')
STORY = fixture('story')
BATTLE = fixture('battle')
ACK = lines('<cnt>')
HANDLERS = []


def handles(pattern):
    def register(fn):
        HANDLERS.append((re.compile(pattern), fn))
        return fn
    return register


def menu(key):
    title = MENUS['keys'][key] + '【占位】'
    items = f'<menu(s)>{title}|[~detail {key}]查看详情'
    if key == 'r':
        items += '|[~re_cache]刷新菜单'
    return items


def caches(keys='13790'):
    return lines(*(f'<cache>{key}:{menu(key)}' for key in keys))


class Game:
    def __init__(self, store, captures, route):
        self.store, self.captures, self.route = store, captures, route
        self.user = self.slot = self.hp = None
        self.guest = False
        self.automatic = False

    def dispatch(self, commands, sample):
        if not commands:
            return b''
        output = bytearray()
        with self.store.transaction() as db:
            for cmd in commands.split('\n'):
                if not cmd:
                    continue
                for pattern, handler in HANDLERS:
                    match = pattern.fullmatch(cmd)
                    if match:
                        output.extend(handler(self, db, match, sample))
                        break
                else:
                    self.captures.unhandled(cmd, sample)
                    output.extend(ACK)
        return bytes(output)

    def role(self, db):
        return db.execute('SELECT * FROM roles WHERE user=? AND slot=?', (self.user, self.slot)).fetchone()

    def enter(self, db):
        role = self.role(db)
        if not role:
            return self.charset(db)
        return lines('<channel>综合,all|本地,local', '<log_suc>') + caches() + map_events(role)

    def charset(self, db):
        slots = db.execute('SELECT * FROM roles WHERE user=? ORDER BY slot', (self.user,))
        words = [f"[{r['slot']}]{r['sprite']}:{r['name']}" for r in slots]
        return lines(('<r>charset ' + '|'.join(words)).rstrip())

    @handles(r'new [012]')
    def new(self, db, m, sample):
        self.user = self.slot = None
        self.guest = True
        return b''

    @handles(r'([^\x1f]+)\x1f([^\x1e]+)\x1eds')
    def login(self, db, m, sample):
        self.user = self.slot = None
        self.guest = False
        if db.execute('SELECT 1 FROM accounts WHERE user=? AND password=?', m.groups()).fetchone():
            self.user = m[1]
        return b''

    @handles(r'[^\x1d]+\x1d[^\x1d]*\x1d.*|#maps(?: .*)?')
    def metadata(self, db, m, sample):
        return b''

    @handles(r'#chs')
    def ready(self, db, m, sample):
        if self.route == 'ps0f':
            return lines('<cache>borough:' + LIST, '<cache>')
        if not self.user and not self.guest:
            return lines('<pmg>本地账号未匹配')
        return self.charset(db)

    @handles(r'<create>(53|54):(.+)')
    def create(self, db, m, sample):
        sprite, name = m.groups()
        if (not self.guest and not self.user or len(name.encode()) > 48 or
            any(not c.isprintable() or c in '<>|[]{}:' for c in name)):
            return lines('<r>create')
        credentials = b''
        if not self.user:
            self.user, password = secrets.token_hex(6), secrets.token_hex(8)
            db.execute('INSERT INTO accounts VALUES (?,?)', (self.user, password))
            credentials = lines(f'<newacc>{self.user}:{password}')
        existing = db.execute('SELECT slot FROM roles WHERE user=? AND name=?', (self.user, name)).fetchone()
        if existing:
            self.slot = existing[0]
        else:
            slot = db.execute('SELECT COALESCE(MAX(slot),0)+1 FROM roles WHERE user=?', (self.user,)).fetchone()[0]
            if slot > 3:
                return self.charset(db)
            db.execute('INSERT INTO roles(user,slot,name,sprite) VALUES(?,?,?,?)', (self.user, slot, name, sprite))
            self.slot = slot
        return credentials + self.enter(db)

    @handles(r'sel +([123])')
    def select(self, db, m, sample):
        self.slot = int(m[1])
        return self.enter(db)

    @handles(r'#map .*')
    def reload_map(self, db, m, sample):
        role = self.role(db)
        return map_events(role) if role else ACK

    @handles(r'#(1[0-6]|[1-9])')
    def move(self, db, m, sample):
        n = int(m[1])
        role = self.role(db)
        if not role or n in (7, 10, 13, 16):
            return b''
        dx = int(n in (4, 6, 9)) - int(n in (3, 5, 8))
        dy = int(n in (2, 12, 15)) - int(n in (1, 11, 14))
        x, y = role['x'] + dx, role['y'] + dy
        spec = MAPS[role['scene']]
        w, h = spec['size']
        if 0 <= x < w and 0 <= y < h and [x,y] not in spec['blocks']:
            db.execute('UPDATE roles SET x=?,y=? WHERE user=? AND slot=?', (x,y,self.user,self.slot))
        return b''

    @handles(r't l (\d+)')
    def transfer(self, db, m, sample):
        role = self.role(db)
        if not role:
            return ACK
        spec = MAPS[role['scene']]
        if spec['portal'] != [role['x'], role['y'], int(m[1])]:
            return ACK
        db.execute('UPDATE roles SET scene=?,x=?,y=? WHERE user=? AND slot=?',
                   (spec['destination'], *spec['arrival'], self.user, self.slot))
        return ACK + map_events(self.role(db))

    @handles(r'update menu|re_cache')
    def refresh(self, db, m, sample):
        return caches(MENUS['keys'] if m[0] == 're_cache' else '13790') + ACK

    @handles(r'cache ([13790r])')
    def open_menu(self, db, m, sample):
        return caches(m[1]) + lines(menu(m[1]))

    @handles(r'detail ([13790r])')
    def detail(self, db, m, sample):
        key = m[1]
        action = MENUS['actions'][key]
        label = {'story':'观看演出','battle':'开始战斗','input':'填写记录','count':'开始倒计时'}[action]
        return lines(f"<menu(s)>【占位】{MENUS['keys'][key]}详情|[~{action}]{label}")

    @handles(r'input|submit .+|count|5|\?')
    def ui(self, db, m, sample):
        return {'input':lines('<input(x:submit )(t:【占位】记录)>请输入文字'),
                'count':lines('<title>【占位】巡查', '<countdown>15', '<cnt>'),
                '5':lines(menu('r'))}.get(m[0], ACK)

    @handles(r'o 1 1001|quest (accept|finish)')
    def quest(self, db, m, sample):
        role = self.role(db)
        if not role or role['scene'] != 'field':
            return ACK
        stage = role['quest']
        if m[0].startswith('o '):
            if stage == 2:
                return lines('<pmg>【占位】巡查已完成')
            cmd, label = [('accept','接受巡查'), ('finish','交付巡查')][stage]
            return lines('<msg>【占位】向导：请检查脚边的石砖。', f'<menu(s)>【占位】巡查|[~quest {cmd}]{label}')
        if (stage, m[1]) not in ((0,'accept'), (1,'finish')):
            return ACK
        stage += 1
        xp = QUEST['reward'] if stage == 2 else 0
        db.execute('UPDATE roles SET quest=?, xp=? WHERE user=? AND slot=?', (stage,xp,self.user,self.slot))
        return (record(13, number(QUEST['id']) + field(marker(stage))) +
                lines(f"<mission(t:{stage})(name:{QUEST['name']})>", f"<r>exp {xp},{QUEST['maximum']}", '<cnt>'))

    @handles(r'story|storyend patrol')
    def story(self, db, m, sample):
        if m[0] == 'story':
            return lines(*STORY['events'])
        return b''.join(record(op, b''.join(map(number, args))) for op, *args in STORY['tiles']) + ACK

    @handles(r'battle')
    def battle(self, db, m, sample):
        role = self.role(db)
        if not role:
            return ACK
        self.hp = BATTLE['hp']
        self.automatic = False
        return lines('<r>combat 1',
                     f"<r>person 0,0, {role['name']},{role['sprite']*10},1,40,40,0,5,12",
                     f"<r>person 0,0, {BATTLE['pet']},{BATTLE['pet_sprite']*10},2,25,25,0,4,15",
                     f"<r>person 1,1, {BATTLE['foe']},{BATTLE['foe_sprite']*10},3,{self.hp},{self.hp},0,15,8",
                     '<r>ownpet2', '<r>skill <menu(s)>【占位】技能|[~cast]星火', '<r>fight')

    @handles(r'attack 3|peta 3|cast|skill 3|f9|eft .*|escape')
    def fight(self, db, m, sample):
        if self.hp is None:
            return ACK
        if m[0] == 'cast':
            return lines('<r>cnt', '<r>select1 skill')
        if m[0].startswith('eft'):
            if self.hp == 0:
                self.hp = None
                return lines('<r>auto 0','<r>endfight','<r>walk 1') + map_events(self.role(db))
            if not self.automatic:
                return lines('<r>fight')
        if m[0] == 'f9':
            self.automatic = not self.automatic
            if not self.automatic:
                return lines('<r>auto 0', '<r>fight')
        action = 'auto' if self.automatic else {'skill 3':'skill','peta 3':'pet'}.get(m[0], 'attack')
        damage = min(self.hp, BATTLE['damage'][action])
        self.hp = 0 if m[0] == 'escape' else self.hp - damage
        output = lines('<r>auto 1') if m[0] == 'f9' else b''
        return output + lines(f'<r>acty 0,3,-{damage},h,{self.hp}', '<r>act9 10')

    @handles(r'crash(?: .*)?')
    def crash(self, db, m, sample):
        self.captures.crash(m[0], sample)
        return ACK

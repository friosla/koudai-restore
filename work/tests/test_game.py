import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK / 'server'))
from game import Game, ACK
from local_server import Captures
from save import Save


@pytest.fixture
def game(tmp_path):
    return Game(Save(tmp_path/'save.db'), Captures(tmp_path/'requests'), 'p211')


def test_accounts_and_slots(game):
    sample = game.captures.directory / '0001_socket'
    def send(cmd):
        return game.dispatch(cmd, sample)
    send('new 1\n#chs')
    first = send('<create>54:阿晴').splitlines()[0].decode()
    user, pwd = first.removeprefix('<newacc>').split(':')
    send('<create>54:阿晴\n#16\n#4')
    send('<create>53:小林\n<create>54:白星\n<create>53:第四')
    assert send(f'{user}\x1f{pwd}\x1eds\n#chs') == '<r>charset [1]54:阿晴|[2]53:小林|[3]54:白星\n'.encode()
    send('sel  1')
    with game.store.transaction() as db:
        role = game.role(db)
        assert (role['x'],role['y']) == (8,10)
    send(f'{user}\x1fwrong\x1eds')
    assert b'<log_suc>' not in send('sel  1')
    assert b'<newacc>' not in send('<create>54:旁人')


def test_compound_dispatch_and_audit(game):
    sample = game.captures.directory / '0002_socket'
    payload = game.dispatch('new 1\n#maps 60\n#chs\nother\nother\n?\n',sample)
    assert payload == b'<r>charset\n' + ACK * 3
    assert 'other\t2\t0002_socket.req.bin' in game.captures.report.read_text()
    game.dispatch('crash unit-test',sample)
    assert 'crash unit-test' in (sample.parent/'crash'/'0002_socket.txt').read_text()


def test_quest_reward_is_idempotent(game):
    sample = game.captures.directory / '0003_socket'
    game.dispatch('new 1\n<create>54:晨星\nquest accept\nquest finish\nquest finish',sample)
    with game.store.transaction() as db:
        role = game.role(db)
        assert role['quest'] == 2 and role['xp'] == 12


def test_patch_boundary():
    source = WORK.parent / '随手口袋.jar'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == '7dddaaca43354863e7d749d1fde7860fa97a8eb3c236eaa1eda5333c99061f2a'
    with ZipFile(source) as original, ZipFile(WORK/'build/kdjl_local.jar') as local:
        names = {i.filename for i in original.infolist() if not i.is_dir()}
        patched = {i.filename for i in local.infolist() if not i.is_dir()}
        changed = {n for n in names if original.read(n) != local.read(n)}
        assert names <= patched and patched - names == {'LocalTransport.class'}
        assert changed == {'t/list.dat','Heart2.class','OO0OO.class','OO0O.class','O00O00.class',
                           'O00OOOO.class','O00OO0O.class','OOO0O0.class'}
        assert len(names - changed) == 336


def test_menu_cache_miss_and_refresh(game):
    sample = game.captures.directory / '0004_socket'
    out = game.dispatch('cache r\nre_cache\nupdate menu\n5\n?\n', sample)
    assert '选项【占位】'.encode() in out
    for key in '13790r':
        assert f'<cache>{key}:'.encode() in out
    assert out.endswith(ACK)
    assert len(game.captures.report.read_text().splitlines()) == 1

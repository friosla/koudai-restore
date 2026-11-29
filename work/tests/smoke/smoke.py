"""Drive actual MIDP keypresses and retain each run's raw requests and frames."""
import argparse
import fcntl
import json
import os
import re
import runpy
import shutil
import sys
import sqlite3
import subprocess
import tempfile
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
ROOT = WORK / 'captures' / 'smoke'
CREATE = ['53','-6','-6','wait=2300','-6','wait=1450','-6','-6','text=晨星','command=确定','wait=1300']
GROUPS = json.loads((Path(__file__).parent / 'scenarios.json').read_text())


for script in sorted(Path(__file__).parent.glob('S[1-5].py')):
    GROUPS[script.stem] = runpy.run_path(str(script))['SCENARIO']
sys.path.insert(0, str(WORK / 'tools'))
import proto_codec


def bad_log(logs):
    return re.search(r'Exception in thread|Traceback \(most recent call last\)|Uncaught|'
                     r'java\.lang\.\w+(?:Exception|Error):', logs, re.IGNORECASE)


def play(group, actions, expected, state, database, name):
    out = state / name
    out.mkdir()
    env = dict(os.environ, KD_DB=str(database), RMS_HOME=str(state / 'rms'), KD_CAPTURES=str(out))
    with (out / 'client.log').open('w') as log:
        result = subprocess.run([WORK / 'run.sh', out / 'screens', *actions], env=env, stdout=log,
                                stderr=subprocess.STDOUT, timeout=170)
    server = (WORK / 'build/local-server.log').read_text()
    (out / 'server.log').write_text(server)
    logs = (out / 'client.log').read_text() + server
    if result.returncode or bad_log(logs):
        raise RuntimeError(f'进程或日志异常，见 {out}')
    commands = []
    responses = bytearray()
    methods = []
    for p in sorted(out.glob('*.json')):
        metadata = json.loads(p.read_text())
        commands.extend(metadata.get('commands','').split('\n'))
        if 'method' in metadata:
            methods.append(metadata['method'])
        response = p.with_suffix('.resp.synthetic.bin')
        if not response.exists():
            continue
        frame = response.read_bytes()
        if metadata.get('method') == 'POST':
            cid = metadata['path'].split('?')[0].rsplit('/',1)[1].removesuffix('.jsp')
            responses += proto_codec.decode_http_response(frame.split(b'\r\n\r\n',1)[1], sum(map(ord, cid)))
        elif 'tag' in metadata:
            responses += proto_codec.decode_socket_response(frame)[1]
    if (out / 'crash').exists() or any(c.startswith('crash ') for c in commands):
        raise ValueError('crash 上报')
    if len((out / 'unhandled.tsv').read_text().splitlines()) != 1:
        raise ValueError('存在未处理命令，见 ' + str(out))
    if group.startswith('HTTP-') and (not {'GET','POST'} <= set(methods) or list(out.glob('*_socket.json'))):
        raise ValueError('没有完成纯 HTTP 入口与游戏往返')
    movement = GROUPS[group].get('movement')
    if movement and movement != [c for c in commands if c in ('#1','#2','#3','#4') or c.startswith('t l ')]:
        raise ValueError('碰撞或传送路径错误')
    checks = {
        'F1':[b'<channel>'], 'S2':[b'<mission(t:1)', b'<mission(t:2)', b'<r>exp 12,100'],
        'S3':[b'<a>k ', b'<a>z ', b'<a>p ', b'<a>s ',
              bytes.fromhex('000717080b007fff00'),
              bytes.fromhex('000519080b000f'), bytes.fromhex('00061b080b7f8f00')],
        'S4':[b'<r>combat ',b'<r>ownpet',b'<r>acty ',b'<r>auto 1',b'<r>endfight'],
        'S5':[b'<countdown>',b'<input',b'<title>']
    }
    for token in checks.get(group,[]):
        if token not in responses:
            raise ValueError(f'下行缺少 {token!r}')
    pos = 0
    for cmd in expected:
        try:
            pos = commands.index(cmd, pos) + 1
        except ValueError:
            raise ValueError(f'未收到 {cmd!r}，见 {out}') from None
    if len(list((out / 'screens').glob('*.png'))) != len(actions) + 1:
        raise ValueError('截图序列不完整')
    return out


def run(group):
    parent = ROOT / group
    parent.mkdir(parents=True, exist_ok=True)
    state = Path(tempfile.mkdtemp(dir=parent, prefix='run-'))
    db = state / 'save.db'
    if group == 'F2':
        env = dict(os.environ, KD_DB=str(db))
        env.pop('KD_CAPTURES', None)
        cap = WORK / 'captures'
        before = set(cap.glob('*.json'))
        unknown = cap / 'unhandled.tsv'
        prior = unknown.read_text().splitlines()[1:] if unknown.exists() else []
        with (state / 'client.log').open('w') as log:
            subprocess.run([WORK / 'tests/emulator/test_keymap.sh'], env=env, stdout=log,
                           stderr=subprocess.STDOUT, check=True, timeout=160)
        shutil.copytree(WORK / 'tests/emulator/screens', state / 'screens')
        shutil.copy2(unknown, state / unknown.name)
        if unknown.read_text().splitlines()[1:] != prior:
            raise RuntimeError('键位回归出现未处理命令')
        for path in set((WORK / 'captures').glob('*.json')) - before:
            data = json.loads(path.read_text()).get('commands','')
            if any(c.startswith('crash ') for c in data.split('\n')):
                raise RuntimeError('crash 上报')
            for sample in path.parent.glob(path.stem + '.*'):
                shutil.copy2(sample,state)
        shutil.copy2(WORK / 'build/local-server.log', state / 'server.log')
        if bad_log((state/'client.log').read_text() + (state/'server.log').read_text()):
            raise RuntimeError('模拟器异常')
    else:
        spec = GROUPS[group]
        create = CREATE.copy()
        for index, value in sorted(spec.get('insert',[]), reverse=True):
            create[index:index] = value
        play(group, create + spec['keys'], spec['requests'], state, db, 'first')
        if group == 'F3':
            def role():
                with sqlite3.connect(db) as conn:
                    return conn.execute('SELECT name,sprite,x,y FROM roles').fetchall()
            saved = role()
            if saved != [('晨星',53,8,10)]:
                raise ValueError(f'男角色存档异常 {saved}')
            play(group, spec['resume'], ['sel  1','#4'], state, db, 'second')
            if role() != [('晨星',53,9,10)]:
                raise ValueError('重启后位置异常')
    return state


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('groups', nargs='*')
    args = parser.parse_args(argv)
    if any(group not in GROUPS for group in args.groups):
        parser.error("unknown group")
    ROOT.mkdir(parents=True, exist_ok=True)
    failed = []
    with (ROOT / '.port.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for group in args.groups or GROUPS:
            try:
                print(f'{group} 开始', flush=True)
                path = run(group)
                print(f'{group} PASS {path}', flush=True)
            except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
                print(f'{group} FAIL {error}', flush=True)
                failed.append(group)
    print(f'{len(args.groups or GROUPS) - len(failed)} 组通过，{len(failed)} 组失败。', flush=True)
    raise SystemExit(bool(failed))

if __name__ == '__main__':
    main()

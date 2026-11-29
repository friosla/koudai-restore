#!/bin/sh
# End-to-end keymap verification for MicroEmulator (G1 + R1-5).
# Uses an empty temporary RMS_HOME, enters the local map via work/run.sh,
# presses 2/8/4/6 (MIDP 50/56/52/54) AND physical arrows UP/DOWN/LEFT/RIGHT
# (MIDP -1/-2/-3/-4) to verify both produce #1/#2/#3/#4 movement requests,
# and presses 1/9 (MIDP 49/57) to verify original menu hotkeys remain intact.
set -eu

WORK_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
SCREEN_DIR="$WORK_DIR/tests/emulator/screens"
TMP_RMS="$(mktemp -d "${TMPDIR:-/tmp}/kdjl-keymap-rms.XXXXXX")"
trap 'rm -rf "$TMP_RMS"' EXIT

rm -rf "$SCREEN_DIR"
mkdir -p "$SCREEN_DIR"

BEFORE_NUM="$(python3 - "$WORK_DIR/captures" <<'PY'
import sys
from pathlib import Path
cap = Path(sys.argv[1])
nums = [int(p.name.split('_')[0]) for p in cap.glob('[0-9]*_*.json')] if cap.exists() else []
print(max(nums, default=0))
PY
)"

echo "[test_keymap] Running work/run.sh with fresh RMS_HOME=$TMP_RMS (captures after #$BEFORE_NUM)"
RMS_HOME="$TMP_RMS" "$WORK_DIR/run.sh" "$SCREEN_DIR" \
    53 -6 -6 wait=2300 -6 wait=1450 -6 -6 text=键位测试 command=确定 wait=1300 \
    50 56 52 54 -1 -2 -3 -4 49 -7 57

python3 - "$WORK_DIR/captures" "$BEFORE_NUM" "$SCREEN_DIR" <<'PY'
import json
import sys
from pathlib import Path

cap_dir = Path(sys.argv[1])
before_num = int(sys.argv[2])
screen_dir = Path(sys.argv[3])

move_seq = []
new_cmds = []
for p in sorted(cap_dir.glob('[0-9]*_socket.json')):
    num = int(p.name.split('_')[0])
    if num <= before_num:
        continue
    data = json.loads(p.read_text(encoding='utf-8'))
    cmds = data.get('commands', '')
    new_cmds.append((p.name, cmds))
    for line in cmds.splitlines():
        tok = line.strip()
        if tok in ('#1', '#2', '#3', '#4'):
            move_seq.append(tok)

expected_seq = ['#1', '#2', '#3', '#4', '#1', '#2', '#3', '#4']
print('[test_keymap] New socket captures:', len(new_cmds))
print('[test_keymap] Movement command sequence observed:', move_seq)
if move_seq != expected_seq:
    print(f'[test_keymap] FAIL: expected {expected_seq} (50/56/52/54 then -1/-2/-3/-4), got {move_seq}', file=sys.stderr)
    for name, cmds in new_cmds:
        print(f'  {name}: {cmds!r}', file=sys.stderr)
    sys.exit(1)

expected_screens = [
    '011-wait-1300.png',
    '012-50.png',
    '013-56.png',
    '014-52.png',
    '015-54.png',
    '016--1.png',
    '017--2.png',
    '018--3.png',
    '019--4.png',
    '020-49.png',
    '021--7.png',
    '022-57.png',
]
for name in expected_screens:
    path = screen_dir / name
    if not path.is_file() or path.stat().st_size == 0:
        print(f'[test_keymap] FAIL: missing screenshot {path}', file=sys.stderr)
        sys.exit(1)

map_bytes = (screen_dir / '019--4.png').read_bytes()
menu1_bytes = (screen_dir / '020-49.png').read_bytes()
menu9_bytes = (screen_dir / '022-57.png').read_bytes()
if menu1_bytes == map_bytes:
    print('[test_keymap] FAIL: key 1 (49) did not change map screen', file=sys.stderr)
    sys.exit(1)
if menu9_bytes == map_bytes:
    print('[test_keymap] FAIL: key 9 (57) did not change map screen', file=sys.stderr)
    sys.exit(1)

print('[test_keymap] PASS: numeric 2/8/4/6 AND physical arrows -1/-2/-3/-4 both verified (#1/#2/#3/#4 x2), plus 1/9 menu hotkeys.')
print('[test_keymap] Screenshots saved in:', screen_dir)
PY

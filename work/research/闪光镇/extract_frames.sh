#!/bin/sh
# Reproducible frame extraction script for Shanguangzhen video (G2).
# Extracts:
#   1) 1 frame every 2 seconds (t_MMmSSs.png)
#   2) Scene-change frames detected by ffmpeg gt(scene,0.22) (sc_MMmSSs_cc.png)
#   3) Key dialogue / popup / UI forensic frames between 2s ticks (ev_MMmSSs_cc.png)
# Output: work/research/闪光镇/frames/ + frames/index.tsv
set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
VIDEO="$REPO_ROOT/视频/诺基亚JAVA网游口袋精灵之英雄大陆（主线任务闪光镇篇） [BV1wf4y117fF].mp4"
OUT_DIR="$SCRIPT_DIR/frames"

if command -v ffmpeg >/dev/null 2>&1; then
    FFMPEG="$(command -v ffmpeg)"
elif [ -x /opt/homebrew/bin/ffmpeg ]; then
    FFMPEG=/opt/homebrew/bin/ffmpeg
else
    echo "ffmpeg not found" >&2
    exit 1
fi

if [ ! -f "$VIDEO" ]; then
    echo "Missing source video: $VIDEO" >&2
    exit 1
fi

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/kdjl-frames-sgz.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT

mkdir -p "$OUT_DIR"
rm -f "$OUT_DIR"/t_*.png "$OUT_DIR"/sc_*.png "$OUT_DIR"/ev_*.png "$OUT_DIR/index.tsv"

# 1) Every 2 seconds (exact timestamps via showinfo)
"$FFMPEG" -hide_banner -loglevel info -i "$VIDEO" \
    -vf "fps=0.5,showinfo" -fps_mode vfr "$TMP_DIR/every2s_%05d.png" \
    2>"$TMP_DIR/every2s.log"

# 2) Scene changes (threshold 0.22 catches map transitions, black flashes, battle transitions, major UI switches)
"$FFMPEG" -hide_banner -loglevel info -i "$VIDEO" \
    -vf "select='gt(scene,0.22)',showinfo" -fps_mode vfr "$TMP_DIR/scene_%05d.png" \
    2>"$TMP_DIR/scene.log"

# 3) Key dialogue / popup / UI timestamps that fall between 2-second ticks
KEY_TIMES="
14.50 20.50 25.50 30.50 35.50 37.50 43.53 45.50 47.33 47.90
53.00 57.50 60.00 61.00 64.50 65.50 66.50 67.50 69.00 69.50
70.00 72.00 75.00 76.50 83.00 84.00 85.50 86.50 87.50 88.50
89.80 92.50 93.50 94.50 95.00 95.50 96.50 97.50 100.00 101.00
102.50 103.50 104.20 108.50 109.50 112.00 112.50 114.50 116.50 117.50
118.50 123.00 128.00 128.45 128.80 134.50 138.00 141.50 145.50 149.27
156.00 159.50 167.00 171.50 181.00 185.50 191.50 195.50 199.50 203.00
204.00 209.50 210.50 211.50 212.00 213.50 218.00 219.00 219.50 220.00
231.00 242.00 242.50 243.50 244.00 247.00 253.00 253.60 253.80 253.95
256.60 261.00 263.50 264.00 275.80 297.00 299.50 304.35 335.00 373.00
374.30 374.97 375.35 375.73 376.50 377.50 380.00 381.50 390.00 396.00
401.50 408.00 414.50 419.50 422.00 426.00 428.70 431.00 434.50 435.00
439.00 439.80 441.00 444.00 446.40 447.05 447.95 451.20 460.50 461.50
477.50 479.50 480.50 483.00 485.50 487.00 499.00 506.50 514.00 518.00
523.00 529.00 529.83 534.00 540.70 545.00 548.00 549.00 551.50 552.50
553.50 566.50 567.70 568.00 568.90 569.50 573.00 573.50 574.00 574.50
584.50 586.50 589.00 590.50 592.00 593.00 594.50 595.50 597.00 598.00
601.00 608.00 612.00 614.00 618.80 628.00 630.00 631.87 635.00 638.00
641.00 646.50 659.00 668.50 671.00 673.50 674.50 675.93
"

for ts in $KEY_TIMES; do
    mm=$(python3 -c "t=float('$ts'); print(f'{int(t//60):02d}')")
    ss=$(python3 -c "t=float('$ts'); s=t-int(t//60)*60; print(f'{int(s):02d}')")
    cs=$(python3 -c "t=float('$ts'); s=t-int(t//60)*60; print(f'{int(round((s-int(s))*100)):02d}')")
    "$FFMPEG" -hide_banner -loglevel error -ss "$ts" -i "$VIDEO" -frames:v 1 "$OUT_DIR/ev_${mm}m${ss}s_${cs}.png"
done

python3 - "$TMP_DIR" "$OUT_DIR" "$KEY_TIMES" <<'PY'
import re
import shutil
import sys
from pathlib import Path

tmp_dir = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
key_times = [float(x) for x in sys.argv[3].split() if x.strip()]
pat = re.compile(r'n:\s*(\d+)\s+pts:\s*\d+\s+pts_time:([0-9.]+)')

rows = []

def process(log_name, prefix, mode):
    log_text = (tmp_dir / log_name).read_text(encoding='utf-8', errors='replace')
    matches = pat.findall(log_text)
    for idx_str, ts_str in matches:
        idx = int(idx_str) + 1
        ts = float(ts_str)
        src = tmp_dir / f'{prefix}_{idx:05d}.png'
        if not src.exists():
            continue
        mm = int(ts // 60)
        ss = ts - mm * 60
        if mode == 'every2s':
            sec_int = int(round(ss))
            if sec_int == 60:
                mm += 1
                sec_int = 0
            dst_name = f't_{mm:02d}m{sec_int:02d}s.png'
        else:
            sec_i = int(ss)
            cs = int(round((ss - sec_i) * 100))
            if cs == 100:
                sec_i += 1
                cs = 0
            if sec_i == 60:
                mm += 1
                sec_i = 0
            dst_name = f'sc_{mm:02d}m{sec_i:02d}s_{cs:02d}.png'
        dst = out_dir / dst_name
        shutil.move(str(src), str(dst))
        rows.append((ts, f'{mm:02d}:{ss:05.2f}', mode, dst_name))

process('every2s.log', 'every2s', 'every2s')
process('scene.log', 'scene', 'scene')

for ts in key_times:
    mm = int(ts // 60)
    ss = ts - mm * 60
    sec_i = int(ss)
    cs = int(round((ss - sec_i) * 100))
    name = f'ev_{mm:02d}m{sec_i:02d}s_{cs:02d}.png'
    if (out_dir / name).exists():
        rows.append((ts, f'{mm:02d}:{ss:05.2f}', 'key_event', name))

rows.sort(key=lambda r: (r[0], r[2]))

with (out_dir / 'index.tsv').open('w', encoding='utf-8') as f:
    f.write('seconds\ttimestamp\tkind\tfile\n')
    for ts, ts_fmt, kind, name in rows:
        f.write(f'{ts:.3f}\t{ts_fmt}\t{kind}\t{name}\n')

n_2s = sum(1 for r in rows if r[2] == 'every2s')
n_sc = sum(1 for r in rows if r[2] == 'scene')
n_ev = sum(1 for r in rows if r[2] == 'key_event')
print(f'[extract_frames] Extracted {n_2s} every-2s + {n_sc} scene-change + {n_ev} key-event frames -> {out_dir}')
PY

#!/bin/sh
# Reproducible frame extraction script for Shanguangpingyuan video (G4).
# Extracts:
#   1) 1 frame every 2 seconds (t_MMmSSs.png)
#   2) Scene-change frames detected by ffmpeg gt(scene,0.22) (sc_MMmSSs_cc.png)
#   3) Key dialogue / popup / UI / battle / map forensic frames (ev_MMmSSs_cc.png)
# Output: work/research/闪光平原/frames/ + frames/index.tsv
set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
VIDEO="$REPO_ROOT/视频/诺基亚JAVA网游口袋精灵之英雄大陆（闪光平原主线任务篇） [BV15v411B7XG].mp4"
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

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/kdjl-frames-sgpy.XXXXXX")"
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

# 3) Key dialogue / popup / UI forensic timestamps (exact -ss extraction)
KEY_TIMES="
0.25 2.15 3.25 4.85 5.75 6.75 9.75 13.85 29.25 30.25
39.75 40.75 41.75 43.75 44.75 55.85 57.75 60.75 61.75 64.25
64.95 66.25 69.75 82.75 83.25 90.80 91.50 92.25 104.25 110.60
116.75 132.25 132.90 133.50 134.05 134.55 135.05 143.25 162.75 163.15
169.00 172.75 174.33 175.00 175.17 175.50 175.92 176.40 178.15 179.25
180.00 181.50 187.35 189.75 191.50 195.75 196.75 208.00 210.50 215.65
217.75 259.85 262.00 264.50 267.00 268.25 269.50 270.75 271.85 273.25
285.20 286.00 286.47 287.25 287.85 288.75 289.50 291.15 297.75 298.50
299.50 302.75 325.75 339.75 340.45 341.25 341.75 344.75 349.25 350.75
351.75 352.75 353.50 354.25 355.00 358.50 360.25 361.50 362.25 362.75
363.25 363.75 364.25 365.55 371.00 373.75 374.25 375.83 376.50 376.97
377.37 377.75 378.50 379.25 379.75 380.80 381.75 385.25 402.25 408.75
409.25 409.75 409.90 414.75 420.10 434.25 435.25 461.25 463.75 466.25
477.75 478.25 478.75 479.25 479.85 480.75 481.25 481.75 482.25 483.55
490.75 491.25 491.85 492.75 493.50 494.00 494.85 495.75 496.50 497.50
504.50 505.75 506.25 506.75 507.50 508.25 509.25 510.15 514.25 515.75
516.25 517.00 518.25 518.85 519.85 520.75 521.25 521.75 523.25 525.00
532.75 532.95 533.85 553.00 555.50 560.50 565.35 570.25 571.35 584.75
597.42 602.00 606.85 607.40 608.25 608.75 612.75 617.75 621.25 624.92
628.75 632.42 636.25 651.00 654.75 658.75 671.85 672.75 673.25 679.50
680.25 680.93 681.33 682.00 682.75 683.75 684.50 688.50 689.50 690.25
690.75 691.50 691.93 692.75 693.75 694.75 696.00 696.50 711.50 712.25
713.00 713.75 714.25 715.00 716.50 717.23 717.75 718.50 719.25 720.00
721.00 727.75 728.25 728.75 729.25 729.75 730.25 731.25 740.75 741.50
742.75 743.50 744.75 747.25 749.50 751.25 752.65 758.75 760.25 761.25
764.50 765.25 767.00 767.75 768.80 774.50 781.00 785.80 786.75 787.50
791.75 792.25 792.75 793.25 794.00 794.75 795.75 798.75 799.25 799.75
800.50 801.03 801.35 802.25 803.25 805.50 826.25 827.35 830.75 831.50
835.25 835.75 836.25 837.00 838.25 838.75 840.00 840.75 842.80 851.50
853.85 855.75 857.00 858.00 860.80 864.75 866.25 870.00 870.75 871.75
873.75 875.00 878.00 880.00 884.00 885.25 886.80 890.50 893.25 900.75
902.00 902.75 903.50 904.25 905.25 906.00 908.30 910.75 914.25 915.25
919.25 920.25 920.75 921.80 928.75 931.25 932.75 933.25 942.75 943.20
943.53 943.93 944.80 950.25 957.50 966.50 966.90 967.50 968.20 985.00
1015.00 1035.00 1077.75 1078.50 1079.25 1080.00 1082.00 1085.67 1086.20 1087.20
1088.00 1097.75 1097.95 1098.40 1099.25 1100.30 1106.75 1107.25 1107.75 1121.47
1121.80 1122.75 1123.25 1126.75 1142.00 1146.05 1147.75 1150.25 1152.00 1153.75
1155.50 1159.05 1160.25 1162.25 1165.00 1185.50 1186.50 1193.00 1197.95 1200.25
1203.25 1204.25 1205.25 1206.00 1219.50 1241.00 1243.50 1256.50 1259.50 1266.50
1267.00 1271.50 1274.25 1300.10 1301.50 1301.70 1313.25 1313.75 1314.25 1314.75
1315.75 1316.25 1317.25 1318.75 1319.25 1319.75 1320.25 1320.75 1321.50 1322.50
1329.83 1331.85 1336.00 1336.35 1338.85 1341.85 1343.00 1344.65 1346.65 1350.15
1354.25 1354.85 1355.75 1356.25 1356.75 1357.85 1358.75 1359.80 1376.00 1381.60
1383.85 1387.25 1389.30 1390.00 1390.65 1391.50 1397.25 1407.00 1407.35 1411.50
1413.73 1417.75 1419.25 1421.00 1421.50 1431.50 1435.25 1444.53 1444.93 1448.75
1451.85 1454.35 1458.50 1461.15 1461.50 1463.07 1463.75 1468.00 1481.75 1482.25
1486.75 1487.75 1488.25 1489.00 1489.75 1490.50 1491.25 1492.50 1494.75 1503.60
1509.80 1514.25 1514.85 1518.50 1519.75
"

python3 - "$FFMPEG" "$VIDEO" "$OUT_DIR" "$KEY_TIMES" <<'PY_EV'
import concurrent.futures, subprocess, sys
from pathlib import Path

ffmpeg, video, out_dir, kt_raw = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
times = [float(x) for x in kt_raw.split() if x.strip()]

def extract_one(ts):
    mm = int(ts // 60)
    rem = ts - mm * 60
    ss = int(rem)
    cs = int(round((rem - ss) * 100))
    if cs == 100:
        ss += 1; cs = 0
    if ss == 60:
        mm += 1; ss = 0
    dst = out_dir / f'ev_{mm:02d}m{ss:02d}s_{cs:02d}.png'
    subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
                    '-ss', f'{ts:.2f}', '-i', video, '-frames:v', '1', str(dst)], check=True)

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    list(ex.map(extract_one, times))
PY_EV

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
    if cs == 100:
        sec_i += 1
        cs = 0
    if sec_i == 60:
        mm += 1
        sec_i = 0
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

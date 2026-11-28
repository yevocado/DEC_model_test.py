#!/usr/bin/env bash
# 사용: ./run.sh case004 [case005 ...]
# 정답 검증 → 타임라인·사운드 → 미리보기 캡처 → MP4 → 릴스 문구 순서로 만든다. 검증 실패 시 중단.
set -euo pipefail
cd "$(dirname "$0")"
./setup.sh >/dev/null
python3 verify.py "$@"
for k in "$@"; do
  python3 build.py "$k"
  node render.js "$k" preview
  node render.js "$k" video
  python3 - "$k" <<'PY'
import json, sys
import re
k = sys.argv[1]; e = json.load(open(f"episodes/{k}.json", encoding="utf-8")); r = dict(e["reel"])
T = json.load(open(f"out/{k}.spec.json", encoding="utf-8"))["T"]
for f in ("caption", "pinned"): r[f] = re.sub(r"\d+초 안에", f"{T}초 안에", r[f])
open(f"out/{k}_reel.txt", "w", encoding="utf-8").write(
  f"[CASE {e['case']}] {e['type']} · {e['level']}\n\n■ 릴스 캡션\n{r['caption']}\n\n{r['hashtags']}\n\n■ 고정 댓글\n{r['pinned']}\n\n■ 정답(업로드 전 확인용)\n{e['answer']}\n")
PY
  echo "done: out/$k.mp4  out/${k}_reel.txt"
done

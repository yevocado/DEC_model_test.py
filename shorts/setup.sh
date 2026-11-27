#!/usr/bin/env bash
# 글꼴을 npm 레지스트리에서 받아 shorts/fonts 에 풀어둔다 (한 번만 실행하면 됨)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p fonts; cd fonts
[ -d pretendard ] || { npm pack -q pretendard@1.3.9 >/dev/null && tar xzf pretendard-1.3.9.tgz && mkdir -p pretendard && cp package/dist/public/static/Pretendard-{Medium,Bold,ExtraBold,Black}.otf pretendard/ && rm -rf package pretendard-1.3.9.tgz; }
for p in nanum-myeongjo nanum-gothic-coding; do
  d=fontsource-$p-5.3.0
  [ -d $d ] || { npm pack -q @fontsource/$p@5.3.0 >/dev/null && mkdir -p $d && tar xzf $d.tgz -C $d && rm $d.tgz; }
done
python3 -c "import numpy" 2>/dev/null || pip install -q numpy
echo "fonts ready"

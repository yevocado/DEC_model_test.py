# 〈잠깐, 정답 뭐야?〉 종이 퍼즐북 쇼츠 제작 도구

밝은 종이 퍼즐북 스타일의 9:16 퀴즈 영상(MP4)과 릴스 문구를 만든다.

```
./run.sh case004 case005     # 검증 → 사운드 → 미리보기 → MP4 → 릴스 문구
```

결과물은 `out/`에 생긴다 (git에는 올리지 않음).
- `out/caseNNN.mp4`: 1080×1920, 30fps 영상
- `out/caseNNN_reel.txt`: 릴스 캡션, 해시태그, 고정 댓글
- `out/preview_caseNNN/*.png`: 장면별 캡처 (배치 확인용)

## 매일 루틴

1. `history.md`를 읽고 다음 CASE 번호와 이미 쓴 소재를 확인한다.
2. 세 유형(story, code, scene) 중 **무작위로 서로 다른 두 개**를 고른다.
   `python3 -c "import random; print(random.sample(['story','code','scene'], 2))"`
3. 유형마다 **새 문제**를 하나씩 만들어 `episodes/caseNNN.json`으로 저장한다.
   - 소재, 단서 구조, 정답 패턴이 `history.md`의 기록과 겹치면 안 된다.
   - 난이도는 쉬움·보통·어려움 중에서 고르고, `think`는 7·9·11초로 맞춘다.
   - 도발 문구의 초 수는 `think`와 같아야 한다.
4. `./run.sh caseNNN caseMMM`을 실행한다. 검증에 실패하면 단서를 고쳐 다시 실행한다.
5. `out/preview_caseNNN/`의 캡처를 열어 글자 잘림이나 겹침이 없는지 확인한다.
6. `history.md`에 한 줄씩 추가하고, `episodes/`와 함께 커밋·푸시한다.
7. MP4와 `_reel.txt`를 사용자에게 보낸다.

## 에피소드 JSON 형식

공통 필드:

| 필드 | 설명 |
|---|---|
| `type` | `story` / `code` / `scene` |
| `case` | `"004"`처럼 세 자리 |
| `level`, `think` | 쉬움 7, 보통 9, 어려움 11 |
| `hook` | 첫 0.8초 도발 문구. 예: `9초 안에 풀면 상위 5%.` |
| `h1` | 질문. 두 줄 이내, 줄바꿈은 `\n`, 한 줄 최대 약 10자 |
| `h2` | 조건 한 줄 (약 22자 이내) |
| `reveal_head` | 정답 헤드라인 HTML. 핵심 단어는 `<span class="r">…</span>` |
| `e1`, `e2` | 해설 두 줄 (각 약 26자 이내) |
| `answer` | 검증 결과와 같아야 하는 정답 문자열 |
| `logic` | 정답 검증용. 유형별 형식은 아래 참고 |
| `reel` | `caption`, `hashtags`, `pinned`(고정 댓글) |

유형별 필드(예시는 `episodes/case001~003.json` 참고):

- **story** (상황 추리)
  - `clues`: `[["진술 01 · 이름", "“진술”", "진실" 또는 "거짓"], …]`, 3개
  - `logic`: `{"people": [...], "statements": {"이름": "c == '누구'" 같은 파이썬 식}, "liars": 1}`
  - 식 안의 `c`는 범인으로 가정한 사람이다.
- **code** (비밀번호)
  - `clues`: `[["①", "단서"], …]`, 3개
  - `decisive`: 정답을 확정한 단서의 번호(0부터)
  - `logic`: `{"digits": "123", "repeat": false, "length": 3, "conditions": ["s[0] != '2'", …]}`
  - 식 안의 `s`는 후보 문자열이다.
  - 정답 칸 연출이 3칸이라 길이는 3자리로 둔다.
- **scene** (그림 관찰)
  - `legend`: 예: `"① 스탠드   ② 이불   ③ 머그컵"`
  - `scene.svg`: viewBox 920×560 안에 그리는 SVG
    - 그룹은 `g0`~`g3` 네 개이고, 이 순서대로 그려지는 애니메이션이 나온다.
    - 번호표 그룹은 `tags`, 김처럼 움직이는 요소는 `steam`(없어도 됨)으로 둔다.
    - 정답 원은 `id="ring"`이고, `pathLength="1"`과 `stroke-dasharray:1;stroke-dashoffset:1`을 준다.
    - 선은 `class="ln" pathLength="1"`로 그린다.
  - `scene.zoom`: 정답 확대 중심 `[x, y]`. 정답 원의 중심으로 둔다.
  - `logic`: `{"claim": "주장", "checks": [["① 물건", "상태", 주장과 일치하면 true]]}`
  - 모순(`false`)은 정확히 하나여야 한다.

## 디자인 규칙

- 배경은 바랜 종이색 #EFE6D2, 글자는 진한 갈색 #2B241C, 포인트는 탁한 빨강 #B5452F 하나만 쓴다.
- 귀여운 캐릭터·이모지·말풍선은 쓰지 않는다. 무서운 연출(어두운 화면, 붉은 조명, 심장박동, 암전)도 넣지 않는다.
- 긴장감은 빨라지는 초침과 타이머만으로 만든다. 정답이 나올 때는 밝은 '딩' 소리를 쓴다.
- 화면 하단 Y 1500px 아래는 비워둔다. 쇼츠·릴스 UI가 덮는 자리다.

# 롱폼 합본 #4 — Count 1 to 10 with Coco (6편, 2:06)

작성: 듀엣 · 2026-12-28 KST · 상태: **구성·설정 준비 완료, 하피 제작 대기** (정건 "셋 다 진행", 12/28)

설정 `examples/longform-compilation/count_wide.json` · 세로판 도구 `examples/longform-compilation/portrait_from_wide.py`

12/28 주간 리포트 제안 1번. 틱톡 주간 1위가 Count 시리즈(Ep32 6 7 2,123회 · Ep37 10 1,238회)라
**Count with Coco #1~#6(1~10)** 을 한 편으로 묶어 처음부터 끝까지 세게 합니다.

## 0. 하피 작업 메모 (12/28 듀엣 → 하피)

- **언제**: 12/29(화) 05:30 작업 때 제작. **공개는 정건님 OK 후**. 제안 시각은 OK가 온 날 17:00 KST(유튜브·틱톡, 인스타 릴스는 선택) — 08:00·19:30 쇼츠 슬롯과 안 겹치게. OK가 없으면 예약하지 말고 기다려 주세요.
- **아동용 설정은 정건님 결정에 따름.** 유튜브 시청자층 질문(롱폼 합본 만들기 작업)에 정건님 답이 아직 없습니다. 결정 전이면 업로드 화면에서 멈추고 정건님께 물어봐 주세요.
- **순서**: 아래 3절 1~8단계. 합본 #2·#3과 같은 폴더·폰트·BGM·키아트.
- **자막은 queue.json 장면 문구로 쓴 추정값**입니다(`shots_estimated: true`). 각 편 원본(cfg·업로드 카피)과 대조해 `shots`를 고쳐 주세요. 특히 ep-32는 세기 TTS를 +15%/+20%로 빠르게 해 14.09초에 끝났으니 컷(4·9·14초)과 자막이 맞는지 확인. 고친 뒤 `shots_estimated: false`, `shots_checked`에 날짜.
- **원본 파일**: ep-32·35·36·37은 queue `video_file` 경로에 있습니다. ep-13·18은 queue에 경로가 없으니 12/15·12/16 작업 폴더에서 찾아 `count_wide.json`의 `file` 이름을 실제 이름으로 고쳐 주세요.
- **플레이트 번호**: ep13·ep18·ep32·ep35·ep36·ep37 (`wide/src/ep13_s1.png …`). 합본 #3 Countdown은 ep101~103을 썼으니 ep32와 겹치지 않습니다. 같은 폴더를 쓰면 기존 파일 이름부터 확인하세요.
- **과금**: 플레이트는 무료(`free_plates.py`) 먼저. `gen_plates.py 13 18 32 35 36 37`(AI 24장)은 **정건님이 비용을 OK한 경우에만**. (`gen_plates.py all`에는 이 6편이 들어가지 않게 해 두었습니다.)
- **캐릭터**: 새로 그리는 그림(썸네일 포함)은 `docs/characters.md` 고정 규칙(trio LOCK)을 따릅니다.
- 문제가 생기면 멈추고 정건님께 보고. 엔진 코드는 고치지 말고 듀엣에 넘길 제안으로 적어 주세요.
- 공개 뒤 `analytics/channel-status.md` 롱폼 로그에 **합본 #4** 로 링크·조회 기록(#3과 같은 형식).

## 1. 구성

| 항목 | 값 |
| --- | --- |
| 편 | ① 1 2 3(ep-13) → ② 4 5(ep-18) → ③ 6 7(ep-32) → ④ 8(ep-35) → ⑤ 9(ep-36) → ⑥ 10(ep-37) |
| 순서 이유 | 숫자 순서 그대로 1→10. 마지막 `5 + 5 = 10`으로 끝나 "다시 처음부터" 반복 시청을 유도 |
| 길이 | 126.1초 = **2:06** (인트로 3.9 + 19초×6 + 범퍼 0.8×5 + 아웃트로 4.2). 1분 이상이라 틱톡 롱폼 조건 충족 |
| 규격 | 유튜브 1920×1080 풀화면 16:9 / 틱톡·릴스 1080×1920 세로, -14 LUFS |
| 새 녹음 | edge-tts `en-US-AnaNeural --rate=-8%` 2줄: 인트로 "Let's count with Coco! One to ten!" · 아웃트로 "Great counting! See you tomorrow!" |
| 아웃트로 | `GREAT COUNTING!` / `You counted to ten!` / 버튼 `SEE YOU TOMORROW!` (구독 조르기 없음, 지침 6절) |

### 챕터 (유튜브 설명란)

```
0:00 1 2 3 🍎
0:23 4 5 ⭐
0:43 6 7 🍪
1:03 8 ❄️
1:23 9 🧦
1:42 10 🎁
```

(`BLOX_WIDE_CFG=count_wide.json python3 build_audio_wide.py plan` 으로 확인, 12/28 듀엣 확인)

### 화면 자막 (챕터별 4숏, queue 장면 문구 기준 — 원본 대조 필요)

| 챕터 | 숏1 | 숏2 | 숏3 | 숏4 |
| --- | --- | --- | --- | --- |
| 1 2 3 | 1 2 3 (Count with us!) | ONE APPLE | TWO BALLS | THREE DUCKS |
| 4 5 | 4 5 (Count with us!) | FOUR STARS | FIVE CARS | 1 TO 5! |
| 6 7 | 6 7 (Count with us!) | SIX COOKIES | SEVEN BELLS | 1 TO 7! |
| 8 | 8 (Count with us!) | EIGHT SNOWFLAKES | 5 + 3 = 8 | 1 TO 8! |
| 9 | 9 (Count with us!) | NINE STOCKINGS | 5 + 4 = 9 | 1 TO 9! |
| 10 | 10 (We made it to ten!) | 1 2 3 4 5 | 6 7 8 9 10 | 5 + 5 = 10 |

가짜 플레이트로 스틸 9장 렌더해 자막 폭(1600px 안)·아웃트로 칩 5개 배치 확인함(12/28 듀엣, 실제 폰트·플레이트로는 미확인).

## 2. 업로드 문안 (초안 — 정건 확인 전)

**유튜브 제목** (검색어형)
`Counting for Toddlers! 🔢 Count 1 to 10 with Coco (2-Minute Compilation)`

**유튜브 설명**
```
Count from 1 to 10 with Bibo, Bobi & Coco! 🔢
Apples, stars, cookies, snowflakes, stockings and presents — let's count them all, one by one.

ONE · TWO · THREE · FOUR · FIVE · SIX · SEVEN · EIGHT · NINE · TEN

(챕터 목록)

🖍 Free 1 to 10 worksheet & counting game: https://t8v5mvfywd-ux.github.io/
New shorts every day.

#counting #toddlerlearning #englishforkids #BloxABC
```
- 재생목록 `Compilations`(4번째) + `Count with Coco`.
- 태그: counting for toddlers, count to 10, numbers for kids, 1 to 10, toddler english, english for kids, learn numbers, counting song for kids, preschool math, BloxABC
- 카테고리 교육 · 동영상 언어 영어 · 유료 프로모션 없음 · **시청자층은 정건님 결정에 따름**.
- 효과 약속 문구 없음. 아이 개인정보 요청 없음. 'Number Blocks' 표현 안 씀.

**틱톡 캡션**
`Count 1 to 10 with Coco! 🍎⭐🍪❄️🧦🎁 Can you count all the way to ten? #counting #englishforkids #toddlerlearning #kidslearning #numbers #엄마표영어 #유아영어`

**첫 댓글 (채널 계정, 게시 직후)**
`Team 🍪, Team ❄️ or Team 🎁? Which one did you count best? 👇❤️`

**썸네일** (1280×720) — 10편 숏1 플레이트(선물 10개 + 코코) + 큰 글자 `COUNT 1 TO 10!` + 칩 `APPLES · SNOWFLAKES · PRESENTS`. 캐릭터는 characters.md 기준.

## 3. 제작 순서 (작업 폴더 = `$BLOX_LF_DIR`, #2·#3과 같은 폴더)

1. `media/` 에 원본 6편 복사(파일명은 `count_wide.json`의 `file`, 실제 이름이 다르면 JSON을 고침)
2. 숏 대표 프레임 24장 → `wide/src/ep13_s1.png … ep37_s4.png` (숏 구간 4/5/5/5초의 가운데 프레임)
3. 플레이트: `python3 free_plates.py 13 18 32 35 36 37 --sheet` (무료). AI(`gen_plates.py 13 18 32 35 36 37`)는 정건님 비용 OK 때만
4. 6편 `shots`를 원본과 대조해 수정, TTS 2줄 생성(위 1절)
5. 빌드
   ```bash
   export BLOX_WIDE_CFG=count_wide.json
   python3 build_audio_wide.py plan            # 챕터 시각 확인 (2:06)
   python3 build_audio_wide.py                 # audio/mix_count.wav
   python3 render_wide.py stills 2.0 30 70 110 124
   python3 render_wide.py video                # out/picture_count_w.mp4
   python3 render_wide.py mux                  # out/bloxabc_count_1to10_wide_raw.mp4  (유튜브)
   python3 portrait_from_wide.py               # out/bloxabc_count_1to10_wide_portrait.mp4  (틱톡·릴스)
   ```
6. 검증: 두 파일 모두 126.1s · -14 LUFS ±0.5 · 0.35초 이상 무음 없음 · 스틸 육안(자막 폭 1600px 안, 캐릭터 고정, 화면 속 물건 개수 = 자막 숫자)
7. 업로드 파일이 25MiB를 넘으면 #2처럼 2-pass 재인코딩(오디오 복사)
8. **정건님 OK 후** 17:00 공개, 첫 댓글, `analytics/` 기록

## 4. 캠페인 표

| 목표(지표·숫자) | 기간 | 채널별 실행 | 하피·예약에 넘길 일 | 정건 할 일 |
| --- | --- | --- | --- | --- |
| 틱톡 7일 조회 **500회**, 유튜브 7일 **30회**·평균 시청 1:00 이상, 인스타 릴스(선택) 300회 | 12/28 기획 → 12/29 05:30 제작 → 정건 OK 날 17:00 공개 → 공개 7일 뒤 측정 | 유튜브: 16:9 + 챕터 + `Compilations`·`Count with Coco` 재생목록. 틱톡: 세로판 + 이모지 첫 댓글. 인스타: 같은 세로판(선택) | 하피: 3절 1~8단계, 자막 원본 대조, 공개 후 `analytics/` 기록·7일 조회 비교. 예약 작업: 없음 | ① 구성·문안 OK ② 아동용 설정 결정 ③ 무료 플레이트 시트 확인(AI는 필요할 때만) ④ 공개 OK |

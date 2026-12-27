# 롱폼 합본 #3 — Christmas Words for Toddlers (5편, 1:46)

작성: 듀엣 · 2026-12-21 KST · 상태: **12/22 정건 OK로 main 반영 → 하피 12/24 05:30 제작 → 12/24 08:45 AI 플레이트 재제작·검증 완료 → 2026-12-27 17:00 KST 유튜브·틱톡 예약 완료**(유튜브 https://www.youtube.com/watch?v=p4gHNKw36aE · 틱톡 https://www.tiktok.com/@bloxabc_kids/video/7723798824409533703 · 상세 `analytics/channel-status.md` 합본 #3)

설정 `examples/longform-compilation/christmas_wide.json` · 세로판 도구 `examples/longform-compilation/portrait_from_wide.py`

12/21 주간 리포트 제안 1번(정건 "셋 다 진행해", 12/21). 지난주 틱톡 상위인 **코코 이야기형**(Santa Coco 428 · Snowman 310)에
21:00 **Christmas Countdown** 3편(109~140)을 끼워, 크리스마스 이브에 한 편으로 묶습니다.

## 0. 하피 작업 메모 (12/21 듀엣 → 하피)

- **언제**: 12/24(목) 05:30 작업 때 제작 완료. 12/24 17:00까지 정건님 OK가 없어 **공개 목표를 12/25(금) 17:00 KST로 옮김**(유튜브·틱톡. 인스타 릴스는 선택). 08:00·19:30 쇼츠 슬롯과 겹치지 않게 17:00. 12/25 05:30 작업 전까지 정건님 OK가 오면 그때 예약, 없으면 계속 대기.
- **공개는 정건님 OK 후**. 제작까지 하고 OK가 없으면 예약만 걸지 말고 기다려 주세요.
- **아동용 설정은 정건님 결정에 따름.** 12/20부터 쇼츠가 "아동용 아님"으로 바뀐 건에 정건님 답이 아직 없습니다. 합본은 그 결정과 같게 하고, 결정 전이면 업로드 화면에서 멈추고 정건님께 물어봐 주세요.
- **순서**: 아래 3절 1~7단계. 합본 #2와 같은 폴더·폰트·BGM·키아트.
- **Countdown #1~#3 자막은 추정값**입니다(queue 밖 하피 자체 기획이라 대본이 저장소에 없음). `christmas_wide.json`에서 `shots_estimated: true`인 챕터 3개의 `shots`·`shoot_cuts`를 원본(`work/c25`·`d18d`·`e19d`, 카피 `ep25`·`ep28`·`ep32-upload-copy.md`)에 맞춰 고쳐 주세요. 특히 Countdown #2(2 1)의 4번째 숏은 `JINGLE!`로 넣어 뒀습니다.
- **플레이트 번호**: Countdown 원본 파일명(ep25·28·32)이 리스트의 다른 편과 겹쳐서, 플레이트는 **ep101·ep102·ep103**(= Countdown #1·#2·#3)으로 씁니다. `wide/src/ep101_s1.png …` 로 대표 프레임을 저장하면 `free_plates.py 101 102 103`이 그대로 동작합니다.
- **과금**: 플레이트는 무료(`free_plates.py`) 먼저. `gen_plates.py`(AI 20장)는 **정건님이 비용을 OK한 경우에만**.
- **캐릭터**: 새로 그리는 그림(썸네일 포함)은 `docs/characters.md` 고정 규칙(trio LOCK, Bibo 모자 뒤로·파란 반바지, Bobi 민트 리본·분홍 티, Coco 크림+노란 귀)을 따릅니다.
- 문제가 생기면 멈추고 정건님께 보고. 엔진 코드는 고치지 말고 듀엣에 넘길 제안으로 적어 주세요.
- 공개 뒤 `analytics/channel-status.md` 롱폼 로그에 **합본 #3** 으로 링크·조회 기록(#2와 같은 형식).

## 1. 구성

| 항목 | 값 |
| --- | --- |
| 편 | ① Santa Coco(ep-26) → ② Countdown #1 → ③ Snowman(ep-34) → ④ Countdown #2 → ⑤ Countdown #3 |
| 순서 이유 | 가장 강한 Santa Coco로 열고, 약한 Countdown 사이에 Snowman을 끼워 이탈을 막음. Countdown은 1→2→3 순서 유지, 마지막은 "Santa's Gift"(테디베어)로 선물 마무리 |
| 길이 | 106.3초 = **1:46** (인트로 3.9 + 19초×5 + 범퍼 0.8×4 + 아웃트로 4.2). 1분 이상이라 틱톡 롱폼 조건 충족 |
| 규격 | 유튜브 1920×1080 풀화면 16:9 / 틱톡·릴스 1080×1920 세로, -14 LUFS |
| 새 녹음 | edge-tts `en-US-AnaNeural --rate=-8%` 2줄: 인트로 "Christmas time! Three, two, one!" · 아웃트로 "Merry Christmas! See you tomorrow!" |
| 아웃트로 | `GREAT JOB!` / `Merry Christmas, everyone!` / 버튼 `SEE YOU TOMORROW!` (구독 조르기 없음, 지침 6절) |

### 챕터 (유튜브 설명란)

```
0:00 Santa Coco 🎅
0:23 3 2 1 Christmas Countdown 🎄
0:43 Where's the Snowman's Nose? ⛄
1:03 2 1 Christmas Countdown 🔔
1:23 3 2 1 Santa's Gift 🎁
```

(`BLOX_WIDE_CFG=christmas_wide.json python3 build_audio_wide.py plan` 으로 확인)

### 화면 자막 (챕터별 4숏)

| 챕터 | 숏1 | 숏2 | 숏3 | 숏4 |
| --- | --- | --- | --- | --- |
| Santa Coco | Santa Coco? | A SOCK | A SLIPPER | A BONE |
| Countdown #1 (원본 확인) | 3 2 1 Christmas! | 3 CANDY CANES | 2 STOCKINGS | 1 STAR |
| Snowman | No nose! | BANANA | BALL | CARROT |
| Countdown #2 (원본 확인) | 2 1 Christmas! | 2 CANDY CANES | 1 SHINY BELL | MERRY CHRISTMAS |
| Countdown #3 (원본 확인) | 3 2 1 Santa's Gift! | 3 GIFTS | 2 CANDY CANES | 1 TEDDY BEAR |

> 2026-12-24 하피: 위 Countdown 3개 챕터와 Santa Coco 자막을 원본(c25·d18d·e19d cfg, ep26 d18b cfg, 업로드 카피)과 대조해 수정함.
> Countdown #2 4번째 숏은 JINGLE!이 아니라 MERRY CHRISTMAS(원본 자막)이며 크기는 170(폭 1600 안).

## 2. 업로드 문안 (초안 — 정건 확인 전)

**유튜브 제목** (검색어형, 93자)
`Christmas Words for Toddlers! 🎄 Santa Coco, Snowman & 3 2 1 Countdown (2-Minute Compilation)`

**유튜브 설명**
```
Christmas words with Bibo, Bobi & Coco! 🎄
Santa Coco brings silly presents, the snowman loses its nose, and we count down 3, 2, 1 to Christmas.

SOCK · SLIPPER · BONE · CANDY CANE · SOCKS · STAR · BANANA · BALL · CARROT · BELL · GIFT · TEDDY BEAR

(챕터 목록)

🖍 Free worksheets & mini games: https://t8v5mvfywd-ux.github.io/
New shorts every day.

#christmas #toddlerlearning #englishforkids #BloxABC
```
- 재생목록 `Compilations`(3번째) + `Coco's Silly Weekend`.
- 태그: christmas words for toddlers, christmas for kids, toddler english, english for kids, learn english christmas, snowman for kids, santa for kids, christmas countdown for kids, counting for toddlers, BloxABC
- 카테고리 교육 · 동영상 언어 영어 · 유료 프로모션 없음 · **시청자층은 정건님 결정에 따름**.
- 효과 약속 문구("영어 실력 향상" 등) 없음. 아이 개인정보 요청 없음.

**틱톡 캡션**
`Christmas words with Santa Coco & the snowman ⛄🎅 3, 2, 1… Merry Christmas! 🎄 #christmas #englishforkids #toddlerlearning #kidslearning #cozychristmas #엄마표영어 #유아영어`

**첫 댓글 (채널 계정, 게시 직후)**
`Team 🎅, Team ⛄ or Team 🧸? Which one is your favorite? 👇❤️`

**썸네일** (1280×720) — Santa Coco 숏1 플레이트(산타 모자 코코) + 큰 글자 `CHRISTMAS WORDS!` + 칩 `SANTA · SNOWMAN · 3 2 1`. 캐릭터는 characters.md 기준.

## 3. 제작 순서 (작업 폴더 = `$BLOX_LF_DIR`, #2와 같은 폴더)

1. `media/` 에 원본 5편 복사(파일명은 `christmas_wide.json`의 `file`):
   `roblox-english-ep26-santa-coco.mp4` · `…ep25-christmas-countdown1.mp4` · `…ep34-snowman-nose.mp4` · `…ep28-christmas-countdown2.mp4` · `…ep32-christmas-countdown3.mp4`
2. 숏 대표 프레임 20장 → `wide/src/ep26_s1.png … ep26_s4.png`, `ep101_*`(Countdown #1), `ep34_*`, `ep102_*`(#2), `ep103_*`(#3)
3. 플레이트: `python3 free_plates.py 26 101 34 102 103 --sheet` (무료). AI(`gen_plates.py`)는 정건님 비용 OK 때만
4. Countdown 3편 `shots` 를 원본에 맞게 수정, TTS 2줄 생성(위 1절)
5. 빌드
   ```bash
   export BLOX_WIDE_CFG=christmas_wide.json
   python3 build_audio_wide.py plan            # 챕터 시각 확인
   python3 build_audio_wide.py                 # audio/mix_christmas.wav
   python3 render_wide.py stills 2.0 30 60 95
   python3 render_wide.py video                # out/picture_christmas_w.mp4
   python3 render_wide.py mux                  # out/bloxabc_christmas_wide_raw.mp4  (유튜브)
   python3 portrait_from_wide.py               # out/bloxabc_christmas_wide_portrait.mp4  (틱톡·릴스)
   ```
   세로판은 본편 구간에 **세로 원본 영상**을, 인트로·범퍼·아웃트로에 와이드 화면(흐린 배경 위)을 쓰고, 오디오는 와이드 최종본을 그대로 복사해 싱크가 같습니다.
6. 검증: 두 파일 모두 106.3s · 3,189프레임 · -14 LUFS ±0.5 · 0.35초 이상 무음 없음 · 스틸 육안(자막 폭 1600px 안, 캐릭터 고정)
7. 업로드 파일 크기가 브라우저 한도(25MiB)를 넘으면 #2처럼 2-pass 재인코딩(오디오 복사)
8. **정건님 OK 후** 12/25 17:00 공개, 첫 댓글, `analytics/` 기록

## 4. 캠페인 표

| 목표(지표·숫자) | 기간 | 채널별 실행 | 하피·예약에 넘길 일 | 정건 할 일 |
| --- | --- | --- | --- | --- |
| 틱톡 7일 조회 **300회**(롱폼 최고 기록), 유튜브 7일 **30회**·평균 시청 0:50 이상, 인스타 릴스(선택) 300회 | 12/21 기획 → 12/24 05:30 제작 → 12/25 17:00 공개(12/24에서 옮김) → 1/1 측정 | 유튜브: 16:9 + 챕터 + `Compilations`·`Coco's Silly Weekend` 재생목록. 틱톡: 세로판 + 이모지 첫 댓글. 인스타: 같은 세로판(선택) | 하피: 3절 1~8단계, Countdown 자막 원본 대조, 공개 후 `analytics/` 기록·12/31 조회 비교. 예약 작업: 없음 | ① 구성·문안 OK ② 아동용 설정 결정 ③ 무료 플레이트 시트 확인(AI는 필요할 때만) ④ 12/25 17:00 공개 OK |

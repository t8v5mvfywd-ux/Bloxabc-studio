# 롱폼 합본 #2 — Phonics Egg A to O (2라운드, 3:26)

작성: 듀엣 · 2026-12-15 KST · 상태: **하피 제작 대기** (12/15 11:06 정건 결정: 하피에게 맡김 — 아래 0절 메모부터 보세요)

상세 대본(타임코드·화면 글자·대사·효과음): [`longform-02-phonics-script.md`](longform-02-phonics-script.md)

합본 #1(Ep1~9 섞음, 3:04)은 12/15 07:53 유튜브·틱톡 공개(하피). #2는 채널에서 가장 잘 된 **파닉스**만 묶습니다
(틱톡 Ep4 ABC 432회 = 2위의 2.3배, `analytics/channel-status.md` 12/14 기준).

## 0. 하피 작업 메모 (12/15 듀엣 → 하피)

정건님이 12/15에 **#2 제작을 하피에게 맡기기로** 정했습니다. 소스(에피소드 mp4·#1 플레이트·키아트·폰트·BGM)가 하피 쪽에 있고, Google Drive가 저장공간 초과로 업로드가 막혀 듀엣이 받을 수 없기 때문입니다.

- **언제**: ep-16(M N O) 유튜브 공개(12/15 19:30) 뒤, 목표 **12/16 제작 → 12/17 공개**.
- **순서**: 아래 3절 1~6단계. 단 **3단계 플레이트는 무료 먼저**:
  `python3 free_plates.py 11 16 --sheet` → `wide/plates/contact_ep11.png`·`contact_ep16.png`를 정건님께 보여 드리고 OK 받기.
  (기본 `blur` = 세로 원본을 가운데 두고 양옆은 흐린 배경. 화면 안 자막이 남으므로 거슬리면 `--mode crop --y 0.5`로 비교. 머리·발 잘림 확인)
- **과금**: `gen_plates.py 11 16`(AI 8장)은 **정건님이 비용을 OK한 경우에만**. 무료판으로 OK 나면 쓰지 않습니다.
- **TTS 2줄**은 #1과 같은 edge-tts 설정으로 생성. 안 되면 `phonics_wide.json`에서 `card_tts`·`intro_tts`를 빼고 무음으로 진행.
- `phonics_wide.json`의 ep-11·16 파일명은 추정값이니 실제 이름에 맞춰 고쳐 주세요.
- **업로드**는 정건님 확인 후. 공개 뒤 `analytics/channel-status.md` 롱폼 로그에 링크·조회 기록(#1과 같은 형식).
- 문제가 생기면 멈추고 정건님께 보고. 엔진 코드는 고치지 말고 듀엣에 넘길 제안으로 적어 주세요.

## 1. 구성

| 항목 | 값 |
| --- | --- |
| 편 | Phonics Egg #1~#5 — ep-04 ABC · ep-06 DEF · ep-08 GHI · ep-11 JKL · ep-16 MNO |
| 방식 | **Round 1 보기 → Round 2 따라 말하기**(같은 5편 한 번 더). 아이 반복 학습형 구성 |
| 길이 | 205.9초 = **3:26** (인트로 2.9 + 19초×10 + 범퍼 0.8×8 + 라운드2 카드 2.4 + 아웃트로 4.2) |
| 규격 | 1920×1080 풀화면 16:9 (합본 #1 v2 방식), -14 LUFS |
| 설정 | `examples/longform-compilation/phonics_wide.json` |
| 조건 | **ep-16(M N O) 공개 후** 제작 (12/15 예정) |

### 연결 대사 (edge-tts `en-US-AnaNeural`, `--rate=-8%`)

| 파일 | 대사 | 위치 |
| --- | --- | --- |
| `audio/tts_phonics_intro.mp3` | Phonics egg time! A to O! | 인트로 |
| `audio/tts_round2.mp3` | Round two! Say it with me! | 1:41 라운드2 카드 |
| `audio/tts_outro_a.mp3` | Great job! See you tomorrow! | 아웃트로 (#1 것 재사용) |

아웃트로 버튼 문구는 `LIKE & SUBSCRIBE` 대신 **`SEE YOU TOMORROW!`** — 지침 6절(아이에게 구독 조르기 금지).

### 챕터 (유튜브 설명란)

```
0:00 Round 1 · A B C
0:22 Round 1 · D E F
0:42 Round 1 · G H I
1:02 Round 1 · J K L
1:22 Round 1 · M N O
1:43 Round 2 · A B C
2:03 Round 2 · D E F
2:23 Round 2 · G H I
2:42 Round 2 · J K L
3:02 Round 2 · M N O
```

(`BLOX_WIDE_CFG=phonics_wide.json python3 build_audio_wide.py plan` 으로 다시 뽑을 수 있음)

## 2. 업로드 문안 (초안 — 정건 확인 전)

**제목**
`Phonics Egg A to O! 🥚 Letter Sounds with Bibo, Bobi & Coco | Kids English (3 Mins)`

**설명**
```
Crack the Phonics Eggs with Bibo, Bobi & Coco! 🥚
15 letter sounds from A to O — Round 1: watch. Round 2: say it together!

A apple · B ball · C cat · D dog · E egg · F frog · G gift · H hat · I igloo
J juice · K kite · L lion · M mittens · N nose · O octopus

(챕터 목록)

🖍 Free worksheets & mini games: https://t8v5mvfywd-ux.github.io/
New shorts every day at 8 AM (KST).

#phonics #abc #lettersounds #kidsenglish #BloxABC
```
- 아동용(예) 설정 유지, 재생목록 `Phonics Egg` 에 추가.
- "영어 실력 향상" 같은 효과 약속 문구 없음. 아이 개인정보·댓글 요청 없음.

**썸네일** — 인트로 프레임(`render_wide.py stills 2.5`)을 1280×720으로 줄여 사용. 더 강하게 하려면 키아트 + `A to O` 큰 글자.

## 3. 제작 순서 (작업 폴더 = `$BLOX_LF_DIR`, 합본 #1과 같은 폴더)

1. `media/` 에 ep-11·ep-16 최종 mp4 추가. 파일명은 `phonics_wide.json` 의 `file` 과 맞춤
   (기본값 `roblox-english-ep11-jkl-phonics.mp4`, `roblox-english-ep16-mno-phonics.mp4` — 실제 이름이 다르면 JSON만 고침)
2. 숏 대표 프레임 8장 → `wide/src/ep11_s1.png … ep16_s4.png` (숏 구간 4/5/5/5초의 가운데 프레임)
3. 플레이트: 먼저 `python3 free_plates.py 11 16 --sheet`(무료, 과금 없음) → 정건님 확인. 품질이 부족해 정건님이 비용을 OK한 경우에만, 무료판 `wide/plates/ep11_*`·`ep16_*`를 지운 뒤 `python3 gen_plates.py 11 16`(AI 8장, 과금 — 이미 있는 파일은 건너뜀). ep04·06·08 플레이트는 #1 것 재사용
4. TTS 2개 생성 (위 표)
5. 빌드
   ```bash
   export BLOX_WIDE_CFG=phonics_wide.json
   python3 build_audio_wide.py                 # audio/mix_phonics.wav
   python3 render_wide.py stills 2.0 70 101.8 203.5
   python3 render_wide.py video                # out/picture_phonics_w.mp4
   python3 render_wide.py mux                  # out/bloxabc_phonics_a_to_o_wide_raw.mp4
   ```
6. 검증: ffprobe 205.9s · -14 LUFS ±0.5 · 0.35초 이상 무음 없음 · 스틸 육안
7. 정건 확인 후 업로드

## 4. 캠페인 표

| 목표(지표·숫자) | 기간 | 채널별 실행 | 하피·예약에 넘길 일 | 정건 할 일 |
| --- | --- | --- | --- | --- |
| 유튜브 롱폼 첫 7일 조회 **50회**, 평균 시청 **1:00 이상**, `Phonics Egg` 재생목록 조회 증가 | 12/15 ep-16 공개 → 12/16 제작 → 12/17 공개 → 12/24 측정 | 유튜브: 16:9 롱폼 + 챕터 + 재생목록. 틱톡·인스타: 이번엔 없음(세로판은 #1 빌더만 지원) | 하피: 위 1~6단계 제작, 업로드 후 `analytics/` 에 링크·조회 기록. 예약: 없음 | ① ~~main 병합 OK~~ (12/15 완료) ② 2라운드 구성·문안 OK ③ 무료 플레이트 시트 확인(유료 AI는 필요할 때만) ④ 업로드 주체(정건/하피) 결정 |

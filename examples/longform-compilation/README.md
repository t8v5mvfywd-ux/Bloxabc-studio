# 롱폼 합본 — Bibo, Bobi & Coco's Big English Compilation

에피소드 쇼츠(19초) 9편을 **3분 안팎의 롱폼 합본**으로 묶는 빌더입니다.
쇼츠와 달리 16:9 가로 프레임과 9:16 세로 프레임을 따로 조립하고, 에피소드 사이에
챕터 범퍼를 넣습니다.

| 산출물 | 규격 | 길이 |
| --- | --- | --- |
| `out/bloxabc_compilation_landscape_raw.mp4` | 1920×1080 · 30fps · H.264/AAC 48k · -14 LUFS | 3:04.5 |
| `out/bloxabc_compilation_portrait_raw.mp4` | 1080×1920 · 30fps · H.264/AAC 48k · -14 LUFS | 3:04.5 |
| 썸네일 | 1280×720 (JPG/PNG) | — |

유튜브는 **3분 이하 세로·정사각 영상을 Shorts로 자동 분류**하므로, 일반 롱폼으로 올릴 때는
반드시 16:9(`landscape`) 파일을 씁니다. 세로(`portrait`) 파일은 틱톡 롱폼용입니다.

## 구성

```
 0:00  intro       3.0s 미만 타이틀 범퍼 (키아트 포스터 + START!)
 0:03  Chapter 1   BIG & SMALL      (19s)
 0:22  Chapter 2   HOT & COLD       (19s)
 0:41  Chapter 3   UP & DOWN        (19s)
 1:00  Chapter 4   A B C            (19s, Phonics Egg #1)
 1:18  Chapter 5   FAST & SLOW      (19s)
 1:37  Chapter 6   D E F            (19s, Phonics Egg #2)
 1:56  Chapter 7   WHAT AM I?       (19s, 3-Second Riddle #1)
 2:15  Chapter 8   G H I            (19s, Phonics Egg #3)
 2:33  Chapter 9   RED BLUE YELLOW  (19s, Colors #1)
 2:52  outro       4.2s (GREAT JOB! + 구독 유도 + 사이트)
```

- 에피소드 사이에 **0.8초 챕터 범퍼**(CHAPTER n + 제목 + 다음 편 미리보기 프레임)를 넣습니다.
- 에피소드 끝 0.25초는 화이트로 페이드아웃, 다음 에피소드 첫 0.12초는 화이트에서 페이드인 —
  이어지는 "플래시" 트랜지션이 되어 뚝 끊기지 않습니다.
- 오디오는 에피소드별 통합 라우드니스를 -14.0 LUFS로 맞춰 붙이고, 전체를 다시 -14 LUFS / TP -1 dBTP로
  정규화합니다(2패스 loudnorm). 범퍼 구간에는 whoosh·ding·sparkle을 깔아 무음이 생기지 않게 했습니다.

## 가로 프레임 — 2026-12-14 v2: 풀화면 16:9 (패널 없음)

> 2026-12-14 정건 피드백: "가로형은 롱폼 처럼 좌우에 다른거넣지말고 풀화면으로".
> 아래 1차 버전(9:16을 가운데 두고 좌우 패널)은 폐기. 현재 가로형은 **1920×1080 풀프레임**입니다.

### 방식

세로 원본(1080×1920)은 위/아래에 큰 자막과 캐릭터가 나뉘어 있어 중앙 크롭하면 반드시 잘립니다.
그래서 각 편을 4개 숏(4s/5s/5s/5s, Ep7만 4.5/4.5/4.5/5.5)으로 나눠 **숏마다 대표 프레임을 16:9로
아웃페인트**(AI 이미지 `--edit`, 화면 글자 제거)하고, 그 와이드 플레이트를 느린 푸시/드리프트로
움직이며 브랜드 스티커 자막을 얹습니다. 오디오·대본·챕터 순서·길이는 승인된 9:16 빌드와 동일합니다.

| 산출물 | 규격 | 길이 |
| --- | --- | --- |
| `out/bloxabc_compilation_wide_raw.mp4` (= `downloads/longform/BloxABC_Big-English-Compilation_16x9_1080p.mp4`) | 1920×1080 · 30fps · H.264 High · AAC 48k · -14 LUFS | 3:04.5 |
| `downloads/longform/preview_16x9_720p.mp4` | 1280×720 · H.264 Main · crf31 · faststart | 3:04.5 · 18 MB |

### 파일

- `wide.json` — 챕터·숏·플레이트·자막 데이터 (수정은 여기서)
- `render_wide.py` — 풀화면 프레임 렌더러 (인트로/챕터 범퍼/본편/아웃트로 + 자막 + 콘페티) · 인코딩 · mux
- `gen_plates.py` — 플레이트 생성기(숏 대표 프레임 → `images --edit` 16:9 아웃페인트)

작업 폴더(`$BLOX_WIDE_DIR`, 기본 `$BLOX_LF_DIR/wide`) 구조:

```
wide/src/ep01_s1.png … ep09_s4.png     # 원본에서 뽑은 숏 대표 프레임 (36장)
wide/plates/ep01_s1.png … ep09_s4.png  # 16:9 아웃페인트 플레이트 (36장, 커밋 안 함)
wide/review/                            # 검토 스틸
```

### 빌드

```bash
export BLOX_LF_DIR=/path/to/longform-work
export BLOX_WIDE_DIR=$BLOX_LF_DIR/wide
export BLOX_FONT=$BLOX_LF_DIR/assets/Baloo2.ttf

python3 gen_plates.py all          # (최초 1회) 숏 대표 프레임 36장 → 16:9 플레이트
python3 render_wide.py stills 1.2 10.0 126.5 183   # 검토 스틸
python3 render_wide.py video out/picture_w.mp4     # 무음 영상(약 9분)
python3 render_wide.py mux                         # 오디오 붙여 loudnorm 2패스
```

`render_wide.py video <out> <f0> <f1>`로 프레임 구간을 나눠 인코딩한 뒤 `ffmpeg -f concat -c copy`로 이어도 됩니다
(한 프레임 1920×1080에 약 95ms).

### 안전영역

- 자막은 하단 여백 95px 이상, 폭 1600px 이내. 좌상단 `CH n · 시리즈` 태그, 우하단 `BloxABC` 락업은 항상 10px 이상 여백.
- 모든 숏에 0.12초 화이트 플래시 + 콘페티로 컷 리듬을 주고, 챕터 경계에는 0.8초 범퍼를 둡니다.

### 검증 (ffprobe / loudnorm)

| 항목 | 값 |
| --- | --- |
| 길이 | 184.5s (3:04.5) · 5,535프레임 |
| 영상 | 1920×1080, 30fps, H.264 High, yuv420p |
| 오디오 | AAC-LC 48kHz 스테레오 192kbps |
| 라우드니스 | 통합 -14.04 LUFS · True Peak -0.89 dBTP · LRA 2.8 LU |
| 무음 | -45dB 기준 0.35초 이상 무음 구간 없음 |

## 설정 파일로 다른 합본 만들기 (2026-12-15 듀엣)

`render_wide.py` 와 새 `build_audio_wide.py` 는 `BLOX_WIDE_CFG` 로 설정 JSON을 고릅니다(기본 `wide.json` = 합본 #1, 결과 동일).

- `phonics_wide.json` — 합본 #2 **Phonics Egg A to O** (5편 × 2라운드, 3:26). 기획·문안: `docs/campaigns/longform-02-phonics-a-to-o.md`
- `christmas_wide.json` — 합본 #3 **Christmas Words for Toddlers** (5편, 1:46). 기획·문안: `docs/campaigns/longform-03-christmas.md`
- `portrait_from_wide.py` — 와이드 최종본(`out/<output_stem>_raw.mp4`)에서 틱톡·릴스용 1080×1920 세로판을 만듭니다. 본편은 세로 원본 영상, 인트로·범퍼·아웃트로는 와이드 화면을 흐린 배경 위에 얹고, 오디오는 와이드 최종본을 그대로 복사(싱크 동일). `python3 portrait_from_wide.py plan`으로 구간 확인
- 설정에서 바꿀 수 있는 것: `intro`(타이틀 3줄 + 칩), `outro`, 챕터별 `card_s`·`card_title`·`card_label`·`card_tts`(긴 범퍼 + 대사),
  `file`(에피소드 mp4), `output_stem`·`picture`·`audio_mix`(출력 파일 이름)
- 진행 점·아웃트로 칩 개수는 챕터·칩 수에 맞춰 자동 배치

```bash
export BLOX_WIDE_CFG=phonics_wide.json
python3 build_audio_wide.py plan     # 타임라인 + 유튜브 챕터 출력
python3 build_audio_wide.py          # audio/mix_phonics.wav
python3 render_wide.py video && python3 render_wide.py mux
```

## 가로 프레임 (v1 — 폐기: 좌우 패널)

9:16 원본을 556×988로 줄여 가운데에 흰 매트와 그림자로 앉히고, 양옆 패널이 수업 자료 역할을 합니다.

- 왼쪽: 시리즈 배지, 오늘의 단어(반대말은 두 장 + 화살표 / 파닉스는 A·B·C 타일 + 단어 3개 /
  컬러는 색 스와치), `Watch · Say it · Learn!`
- 오른쪽: `CHAPTER n / 9`, `UP NEXT` 카드, 키아트 사진, `SUBSCRIBE` 버튼

## 필요한 자산 (커밋하지 않음)

작업 폴더(`$BLOX_LF_DIR`)에 아래를 둡니다. 바이너리는 `.gitignore`로 막혀 있습니다.

```
keyart_raw.png                     # 썸네일·인트로·아웃트로용 키아트 (아래 프롬프트로 생성)
media/roblox-english-ep1-big-small-v2.mp4
media/roblox-english-ep2-hot-cold.mp4
media/roblox-english-ep3-up-down.mp4
media/roblox-english-ep4-abc-phonics.mp4
media/roblox-english-ep5-fast-slow.mp4
media/roblox-english-ep6-def-phonics.mp4
media/roblox-english-ep7-xmas-riddle.mp4
media/roblox-english-ep8-ghi-phonics.mp4
media/roblox-english-ep9-colors.mp4
assets/Baloo2.ttf                  # 브랜드 폰트
assets/bgm_new.mp3                 # 120BPM BGM (쇼츠와 동일)
assets/key/ep01.png … ep09.png     # 각 편의 kf1_hook.png (챕터 범퍼 미리보기)
audio/tts_intro_a.mp3              # edge-tts en-US-AnaNeural -8%  "Big English compilation!"
audio/tts_outro_a.mp3              # 같은 목소리 "Great job! See you tomorrow!"
```

키아트 프롬프트(그대로 사용). 캐릭터 외형은 [`docs/characters.md`](../../docs/characters.md) v1 기준이고, 기준 그림 `trio_v1.png`가 생기면 `--edit`로 함께 넣습니다:

```
Bright cheerful kids YouTube thumbnail key art, wide 16:9 landscape composition. Three cute blocky
toy-style 3D characters together: a smiling boy with a red baseball cap worn backwards, plain yellow
t-shirt, blue shorts and red sneakers; a smiling girl with a mint ribbon headband with a small mint bow,
plain pastel pink t-shirt and lavender shorts; and a small cream-white blocky toy puppy with butter-yellow
ears and tail and a thin red collar. They stand in a colorful toy-block park with big pastel
building blocks, floating 3D alphabet blocks with the letters A, B and C, a sunny blue sky with
fluffy clouds, and soft green grass. High contrast, glossy plastic toy look, vibrant primary colors,
clean bright lighting, cheerful and playful. Leave the upper third fairly simple and uncluttered for
text. No text, no words, no letters other than A B C on the blocks, no watermark, no logo.
```

## 빌드

```bash
# 0) 준비: python3 + numpy + pillow, ffmpeg
export BLOX_LF_DIR=/path/to/longform-work       # keyart·media·assets·audio가 있는 폴더
export BLOX_MEDIA_DIR=$BLOX_LF_DIR/media
export BLOX_FONT=$BLOX_LF_DIR/assets/Baloo2.ttf
export BLOX_VLIB_DIR=/path/to/bloxabc-studio/engine

python3 render.py            # 프레임 PNG 9장(가로)·9장(세로) + 리뷰 스틸 + 썸네일
python3 build.py video       # 가로 세그먼트 19개 → picture_l.mp4
python3 build.py audio       # 타임라인 오디오 → audio/mix_master.wav
python3 build.py mux         # 가로 최종 mp4 (loudnorm 2패스)
python3 build.py portrait    # 세로 세그먼트 + picture_p.mp4
python3 build.py portrait_mux
```

`build.py`는 이미 만든 세그먼트를 건너뜁니다. 프레임을 고쳤으면 `segments/`에서 해당 파일을 지우고
다시 돌립니다.

## 검증 (ffprobe / loudnorm)

| 항목 | 값 |
| --- | --- |
| 길이 | 184.5s (3:04.5) · 5,535프레임 |
| 가로 | 1920×1080, 30fps, H.264 High, yuv420p |
| 세로 | 1080×1920, 30fps, H.264 High, yuv420p |
| 오디오 | AAC-LC 48kHz 스테레오 192kbps |
| 라우드니스 | 통합 -14.04 LUFS · True Peak -0.89 dBTP · LRA 2.8 LU |
| 에피소드 간 편차 | 각 편 -14.03~-14.27 LUFS → 개별 게인 보정 후 재정규화 |

### 무료 16:9 플레이트 (`free_plates.py`)

AI 플레이트(`gen_plates.py`, 과금) 대신 쓸 수 있는 무료판입니다. 같은 `wide/src/ep{N}_s{1..4}.png`를 읽어 `wide/plates/ep{NN}_s{1..4}.png`를 씁니다.

```bash
python3 free_plates.py 11 16 --sheet              # blur: 세로 원본 가운데 + 흐린 양옆 (자막은 남음)
python3 free_plates.py 11 16 --mode crop --y 0.5 --force --sheet   # 16:9 띠로 자르기 (머리·발 잘림 확인)
```

이미 있는 플레이트는 `--force` 없이는 덮어쓰지 않습니다. `--sheet`는 편마다 2×2 확인용 `contact_epNN.png`를 만듭니다.

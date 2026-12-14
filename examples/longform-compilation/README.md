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

## 가로 프레임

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

키아트 프롬프트(그대로 사용):

```
Bright cheerful kids YouTube thumbnail key art, wide 16:9 landscape composition. Three cute blocky
toy-style 3D characters together: a smiling boy wearing a red baseball cap, yellow t-shirt and blue
shorts; a smiling girl with a mint-lavender ribbon headband and pastel pink t-shirt; and a small
cream-and-yellow blocky cartoon puppy. They stand in a colorful toy-block park with big pastel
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

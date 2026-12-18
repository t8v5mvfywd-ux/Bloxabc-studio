# BloxABC Studio

영유아·초등 저학년 영어 쇼츠 채널 **BloxABC (`@bloxabc_kids`)** 의 제작 파이프라인 저장소입니다.
렌더 코드(`engine/`), 예제 에피소드(`examples/`), 앞으로 만들 편성(`episodes/queue.json`),
채널 현황(`analytics/`)만 담습니다. 영상·음원·폰트 같은 바이너리와 계정 정보는 저장소에 넣지 않습니다.

```
episodes/queue.json      편성 큐 (대본·훅·프롬프트·상태)      ← 사람 / Claude 가 작성
        │
        ▼  status: "ready"
images / videos (AI 생성) → 클립 4개 → build_base.sh → base.mp4 (19초, 1080×1920)
        │
        ├─ tts.sh (edge-tts en-US-AnaNeural) → narration mp3
        ├─ render_ep6.py (engine/vlib.py)    → 자막·배지·이펙트·카메라 → ep?_video.mp4
        └─ mix_audio.py (engine/audiolib.py) → 나레이션 + 카툰 SFX + 덕킹 BGM → mix.wav
                     │
                     ▼  mux → 최종 mp4 (-14 LUFS, 18~19초 루프)
        유튜브 · 틱톡 · 인스타 릴스 3채널 예약 업로드
                     │
                     ▼  status: "scheduled" / "published", analytics/ 갱신
```

---

## 1. Claude + 하피 협업 자동화 가이드

이 저장소는 **Claude(맥북/로컬)** 와 **하피(자동 실행)** 가 같은 `main` 브랜치를 통해 이어서 일하는 구조입니다.
서로의 작업은 커밋으로만 주고받고, 계정·비밀번호·실제 영상 파일은 저장소 밖(각자 로컬, 또는 하피의 볼트)에 둡니다.

> 댓글·답글·카피·홍보글을 쓰거나 올릴 때는 모두 [`docs/community-guidelines.md`](docs/community-guidelines.md) 를 따릅니다.

### Claude (맥북/로컬 — 사람과 함께 하는 제작·개발)

- `engine/` 렌더·자막·오디오·이펙트 코드 고도화 (`vlib.py`, `audiolib.py`, `segs.py`, `asr.py`)
- `episodes/queue.json` 에 대본·훅·장면 프롬프트 작성, 상태를 `"idea"` → `"ready"` 로 올림
- 새 에피소드의 예제 스크립트는 `examples/<episode-id>/` 로 복사해 다듬고, 잘 된 패턴은 `engine/` 으로 올림
- 작업 단위로 커밋 후 `main` 에 push

```bash
git pull --rebase
# ... engine/ 또는 episodes/queue.json 수정 ...
git add -A && git commit -m "engine: 자막 팝인 이징 조정" && git push
```

### 하피 (매일 05:30 KST 자동 실행 — 그날 올릴 편의 제작·업로드)

1. `main` 브랜치 pull — 최신 `engine/` 코드와 `episodes/queue.json` 을 받습니다. **캐릭터가 나오는 그림은 [`docs/characters.md`](docs/characters.md) 규칙대로**(0절 작업 메모가 있으면 먼저).
2. `episodes/queue.json` 에서 `status: "ready"` 인 편(또는 오늘 슬롯의 다음 대기 편)을 고릅니다.
3. 최신 `engine/` 코드로 **AI 이미지·영상 클립 생성 → TTS/BGM 믹싱 → 렌더 → 검증**
   (`ffprobe` 규격 확인 + `faster-whisper` 대사 확인 + 스틸 3장 육안 확인)
4. 유튜브·틱톡·인스타 **3채널 예약 업로드**
5. 완료한 편의 상태를 `"scheduled"` 로 바꾸고, `analytics/channel-status.md` 에 결과·반응을 갱신해 push
6. 대본이 모자라면(`ready` 편이 없으면) `"idea"` 목록에서 꺼내 쓰거나 새 편을 `"idea"` 로 추가만 하고, 대본·구성은 임의로 확정하지 않고 보고

> 상태 값은 **하피가 임의로 `"ready"` 를 만들지 않습니다.** `"ready"` 는 대본·훅·장면이 확정됐다는 뜻이고,
> 그 확정은 사람(정건) 또는 Claude 쪽에서 합니다. 하피는 `"idea"` 를 `"ready"` 로 올리기 전에 먼저 알립니다.

### 충돌을 줄이는 규칙

- 같은 파일을 동시에 고치지 않습니다. Claude 는 `engine/`·`examples/`·`queue.json` 의 대본,
  하피는 `queue.json` 의 `status`·`published_at`·`links` 와 `analytics/` 만 손댑니다.
- push 전 `git pull --rebase`. 하피는 하루 1커밋(`chore(daily): 12-13 Ep 6~9` 형태)으로 묶습니다.
- 편성 큐 한 편은 한 객체. 하피가 상태를 바꿀 때 다른 편 객체는 건드리지 않습니다.

---

## 2. 브랜드·캐릭터

| 항목 | 내용 |
| --- | --- |
| 채널명 | BloxABC — `@bloxabc_kids` (유튜브·틱톡·인스타 동일 아이디) |
| 사이트 | https://t8v5mvfywd-ux.github.io/ (무료 워크시트·게임·소개) |
| 대상 | 영유아(3~5세) 파닉스·반대말 + 초등 저학년(6~8세) 3초 퀴즈·수수께끼 |
| 스타일 | 로블록스 스타일 블록 캐릭터, 고명암 원색, 경쾌한 120BPM |

**마스코트 3인조**

- **Bibo** — 뒤로 쓴 빨간 모자 · 노란 티 · 파란 반바지 남자아이. 리액션 담당(정답에 모자 들림, 눈 반짝임)
- **Bobi** — 민트 리본 머리띠 · 파스텔 핑크 티 · 라벤더 반바지 여자아이. 박수·설명 담당
- **Coco** — 크림 몸 · 노란 귀·꼬리 · 빨간 목걸이 작은 블록 강아지. 장난·개그·반전 담당 (주말 `Coco's Silly Weekend`)

> 외형·고정 프롬프트·기준 그림·생성 규칙은 [`docs/characters.md`](docs/characters.md) 가 기준입니다(프롬프트 원문은 `engine/characters.py`). **캐릭터가 나오는 스틸은 항상 기준 그림을 참조로 넣어 생성**합니다.

**배경** — `Blox House`(실내) / `Blox Park`(야외). 12월은 산타 모자·선물상자·눈송이 시즌 소품.

---

## 3. 영상 규격 (모든 편 공통)

| 항목 | 값 |
| --- | --- |
| 해상도·비율 | **1080×1920** (9:16 세로), 30fps, H.264 + AAC 48k 스테레오 |
| 길이 | **18~19초 루프형** (현행 템플릿 19.0초: 훅 4초 + 장면 3×5초 + CTA 2초) |
| 음성 | `edge-tts` **`en-US-AnaNeural`**, `--rate=-8%`, 리듬감 있는 끊어 읽기(`"D-D-Dog!"`) |
| 음량 | **-14 LUFS** 통합 라우드니스 (숏폼 표준) |
| BGM | 경쾌한 120BPM, 나레이션 구간 자동 덕킹(-11dB), 인트로 0.35초 페이드인 · 엔딩 1.2초 페이드아웃 |
| SFX | **첫 0.5초 시그니처 알 두드리는 소리/징글**, 장면마다 카툰 SFX(크랙·팝·보잉·스플래시·긱글) |
| 엔딩 | **1.5초 CTA** — `Like & Follow to get smarter! 🧠` + 주제 질문 `Comment below! 👇` + 다음 편 예고 |
| 엔딩 사인 | 시그니처 2음 **딩-동!** (`audiolib.dingdong()`) |
| 커버 | 첫 프레임에 시리즈 배지(`Phonics #2`, `Riddle #1`) + 큼직한 단어·이모지 → **음소거 상태로 0.5초 안에 이해** |
| 대비 | 자막은 원색 채우기 + 두꺼운 외곽선(고명암), 팝인 이징 `ease_out_back` |

---

## 4. 폴더 구조

```
engine/                     공용 모듈 (에피소드가 공유)
  vlib.py                   캡션·배지·글로우·별·선버스트·팝인·카메라 줌/셰이크·렌더 루프
  audiolib.py               나레이션 배치, 카툰 SFX 합성, 덕킹 BGM 믹스, -14 LUFS
  segs.py                   나레이션 구간(세그먼트) 분석 — 타이밍 맞출 때
  asr.py                    faster-whisper 로 완성 영상 대사 검증
  characters.py             캐릭터 고정 프롬프트 블록 (외형 문구는 여기 한 곳만)

examples/ep6-def-phonics/   기준 예제 (Ep 6 · D E F Phonics Egg #2)
  build_base.sh             클립 4개 정규화 + 4/5/5/5초 컷 → base.mp4
  tts.sh, tts2.sh           나레이션 mp3 생성 (두 가지 큐 이름 규칙)
  render_ep6.py             자막·배지·CTA·이펙트·카메라 → ep6_video.mp4
  mix_audio.py              나레이션 + SFX + BGM 믹스 → mix_v2.wav
  ep6-upload-copy.md        3채널 업로드 문안(제목·설명·해시태그) 예시

examples/longform-compilation/ 롱폼 합본 빌더 — 쇼츠 9편 → 3분 16:9/9:16 + 썸네일
examples/character-lock/     캐릭터 기준 그림 만들기(gen_refs.py)·기준 그림 참조 스틸 생성(still.py)·queue 프롬프트 정리
docs/characters.md          캐릭터 바이블 — 외형·색·금지사항·생성 규칙·스틸 검수표
docs/community-guidelines.md 커뮤니티·홍보 활동 지침 (댓글·카피·홍보글 공통)
episodes/queue.json         앞으로 만들 편성 큐 (스키마 + 예시)
analytics/channel-status.md 채널 현황, 에피소드 로그, 반응 요약
```

### 로컬에서 한 편 렌더하기

```bash
# 준비: python3 + numpy + pillow, ffmpeg, edge-tts, faster-whisper
pip install numpy pillow faster-whisper
pip install edge-tts

export BLOX_ROOT="$PWD"
export BLOX_EP_DIR="$PWD/work/ep06"          # 작업 폴더 (base.mp4, mp3, 결과물)
export BLOX_FONT="$PWD/assets/Baloo2.ttf"    # 폰트는 저장소에 없음 (라이선스 파일을 각자 로컬에)

cp examples/ep6-def-phonics/* "$BLOX_EP_DIR"/   # 스크립트 복사 후 장면·대사 수정
bash "$BLOX_EP_DIR/build_base.sh"               # 클립 4개(clip1_hook·clip2_·clip3_·clip4_) 필요
bash "$BLOX_EP_DIR/tts.sh"
python3 "$BLOX_EP_DIR/render_ep6.py" "$BLOX_EP_DIR/picture.mp4"
python3 "$BLOX_EP_DIR/mix_audio.py"
ffmpeg -i "$BLOX_EP_DIR/picture.mp4" -i "$BLOX_EP_DIR/mix_v2.wav" \
       -c:v copy -c:a aac -b:a 192k -shortest "$BLOX_EP_DIR/final.mp4"
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$BLOX_EP_DIR/final.mp4"
```

- `BLOX_ROOT` / `BLOX_EP_DIR` / `BLOX_FONT` 은 모두 선택 사항입니다. 지정하지 않으면 저장소 기준 상대 경로를 씁니다.
- 폰트(Baloo2 등)는 저장소에 커밋하지 않습니다. 각자 로컬 `assets/` 에 두고 경로만 넘깁니다.

---

## 5. 편성 큐 (`episodes/queue.json`)

한 편 = 한 객체. 상태 흐름은 **`idea` → `ready` → `scheduled` → `published`**.

| 필드 | 뜻 |
| --- | --- |
| `id` | `ep-10` 처럼 편 번호. 파일명·링크 기록의 키 |
| `title` | 업로드 제목 (이모지 포함, `| BloxABC #shorts` 로 끝) |
| `series` | `Phonics Egg` / `Opposite Words` / `3-Second Riddle` / `3-Second Quiz` / `Colors` / `Coco's Silly Weekend` / `Mystery Box` / `Count with Coco` — 유튜브 재생목록과 1:1 (사이트 연동: `Mystery Box` → `games/mystery-box.html`, `Count with Coco` → `games/count-with-coco.html`) |
| `target_age` | `3-5` / `6-8` 등 |
| `platforms` | `{"youtube": "08:00", "tiktok": "08:00", "instagram": "08:00"}` (KST 공개 시각) |
| `status` | `idea` / `ready` / `scheduled` / `published` |
| `hook` | 0~4초 훅. 첫 프레임 배지 문구 + 첫 대사 |
| `scenes` | 장면 배열: `t`(시작 초), `visual`(AI 생성 프롬프트 요지), `caption`, `sfx`, `video`(선택 · 이미지→영상 클립 생성용 모션·카메라 프롬프트, 장면 길이·루프 연결 포함) |
| `narration` | `[초, 대사]` 배열 — `tts.sh` 의 문장과 일치해야 함 |
| `cta` | 엔딩 1.5초 문구 + 다음 편 예고 |
| `notes` | 제작 메모(검증 결과, 반응, 다음 편에 반영할 점) |
| `links` | 업로드 후 채널별 URL·영상 ID (하피가 기록) |

`ready` 로 올리기 전에 확인할 것: 훅 3초 안에 주제가 보이는가, 나레이션이 19초 안에 들어가는가,
장면 `visual`이 `engine/characters.py` 고정 블록으로 돼 있는가(일관성, `examples/character-lock/normalize_queue.py`), CTA에 다음 편 떡밥이 있는가.

---

## 6. 비밀정보·바이너리 원칙

이 저장소는 **비공개**지만, 아래는 어떤 경우에도 커밋하지 않습니다.

- 이메일 주소·비밀번호·OAuth 토큰·쿠키, 채널 로그인 계정 정보 (로그인은 각자 볼트/브라우저 세션 사용)
- 개인 로컬 절대 경로(`/Users/...`, 특정 작업 폴더 경로)
- 대용량 바이너리: `*.mp4` `*.wav` `*.mp3` `*.png` `*.jpg` `*.ttf` — `.gitignore` 로 막혀 있습니다
- 아이 얼굴·가족 사진 등 개인 자료

영상·음원은 각자의 `work/` 폴더에서 만들고, 저장소에는 **코드·문서·JSON만** 올립니다.

---

## 7. 채널

- 유튜브: `@bloxabc_kids` (브랜드 채널, 채널 ID `UCjVpb0DmikMrMwCruIiKGAQ`) — 재생목록 `Opposite Words`, `Phonics Egg`, `3-Second Riddle`
- 틱톡: `@bloxabc_kids` — 하루 4편(08:00 · 12:30 · 17:00 · 21:00 KST)
- 인스타그램 릴스: `@bloxabc_kids` — Meta Business Suite 예약, 하루 3편(08:00 · 13:30 · 19:30 KST)
- 사이트: https://t8v5mvfywd-ux.github.io/ — 무료 워크시트(PDF)·미니게임, 모든 영상 설명에 링크

현재 편수·반응은 [`analytics/channel-status.md`](analytics/channel-status.md) 참고.

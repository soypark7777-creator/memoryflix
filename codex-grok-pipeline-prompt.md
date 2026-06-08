# Codex 백엔드 작업 프롬프트 — Grok 파이프라인 & API 안정화

> **작성일:** 2026-06-08
> **전 단계 요약:** Round 3 (codex-next-prompt.md)의 모든 작업이 완료되었습니다.
> 음성 피드백 업로드 API, Grok Job 인프라(CRUD + polling), Mock Grok Worker,
> 마이그레이션 20260608_0004 — 모두 적용 완료. 테스트 38 passed.
>
> **이번 단계 목표:** 프론트 연결 중 발견된 API 공백 메우기 + Grok 실제 생성 파이프라인 기반 구축
>
> **절대 원칙:**
> - `backend/` 폴더만 수정
> - `frontend/`, `shared/` 건드리지 마세요
> - 모든 응답은 `{ success, data }` 또는 `{ success: false, error: { code, message } }` 형식

---

## 현재 프론트 연결 상태 (Claude 작업 결과)

프론트엔드 담당 Claude가 모든 페이지 연결을 완료했습니다.
아래 항목들이 **현재 API 미구현으로 graceful-fail 중**이거나 **응답 필드 확인이 필요**합니다.

| 페이지 | 호출 중인 API | 현재 상태 |
|---|---|---|
| `mypage.html` 시청 기록 | `GET /api/movies/history` | 응답 여부 불확실 |
| `movie-detail.html` 관련 영화 | `GET /api/movies/{id}/related` | 응답 여부 불확실 |
| `player.html` 비디오 재생 | stub movie의 `video_url` 필드 | null 가능성 |
| `home.html` 이어보기 섹션 | home sections의 `resume` or `continue_watching` key | key 이름 불확실 |
| `upload.html` 라이브러리 수정/삭제 | `PATCH /api/media/{id}`, `DELETE /api/media/{id}` | 테스트 통과 확인 필요 |

---

## Priority 0 — 즉시 확인 및 보완 (Blocking)

> 아래 항목들이 없으면 PM smoke test에서 핵심 흐름이 막힙니다.
> Priority 1 작업 전에 반드시 처리해주세요.

### 0-A. `GET /api/movies/history` 구현 여부 확인

프론트 `mypage.html`이 다음을 호출합니다:

```http
GET /api/movies/history?page=1&size=8
Authorization: Bearer {access_token}
```

필요한 응답 형식:

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "movie": {
          "id": 1,
          "title": "봄날의 여행",
          "poster_url": "/uploads/...",
          "duration_sec": 240
        },
        "progress_sec": 87,
        "watched_at": "2026-06-08T10:00:00"
      }
    ],
    "page": 1,
    "size": 8,
    "total": 3,
    "has_next": false
  }
}
```

**작업:**
1. `views` 테이블 또는 시청 기록 모델이 있는지 확인
2. 없으면 `MovieView` 모델 + 마이그레이션 추가
3. 엔드포인트가 없으면 `routers/movies.py` 또는 `routers/views.py`에 추가
4. 최근 본 순 내림차순 정렬, 중복 제거(영화 1개당 최신 기록 1건)

---

### 0-B. `GET /api/movies/{id}/related` 구현 여부 확인

프론트 `movie-detail.html`이 호출합니다:

```http
GET /api/movies/{movie_id}/related
Authorization: Bearer {access_token}
```

필요한 응답 형식:

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": 2,
        "title": "여름 바다",
        "poster_url": "/uploads/...",
        "duration_sec": 180,
        "created_at": "2026-06-01T00:00:00"
      }
    ]
  }
}
```

**작업:**
1. 엔드포인트가 없으면 같은 가족의 다른 영화(최근 4개)를 반환하는 단순 구현으로 추가
2. 응답에 최소 `id`, `title`, `poster_url`, `duration_sec`, `created_at` 포함

---

### 0-C. Home API `resume` / `continue_watching` 섹션 key 확인

프론트 `home.html`은 home sections 응답에서 key가 `resume` 또는 `continue_watching`이면
해당 카드를 `player.html`로 직접 연결합니다.

```http
GET /api/home/sections
```

**확인 사항:**
- 현재 sections 응답에 이어보기 섹션이 있는지 확인
- 있다면 그 `key` 값을 알려주세요 (e.g. `"resume"`, `"continue_watching"`)
- 없다면 해당 섹션을 추가해주세요:

```json
{
  "key": "resume",
  "title": "이어보기",
  "movies": [
    {
      "id": 1,
      "title": "...",
      "poster_url": "...",
      "progress_sec": 87,
      "duration_sec": 240
    }
  ]
}
```

---

### 0-D. Stub Movie `video_url` 필드 확인

Mock Grok Worker가 생성하는 stub movie에 `video_url`이 포함되어 있는지 확인합니다.

`player.html`은 다음 방식으로 재생합니다:

```js
video.src = `${API_BASE_URL}/movies/${movieId}/stream?token=${accessToken}`;
```

**확인 사항:**
- `GET /api/movies/{id}`의 응답에 `video_url` 필드가 있는지
- stub movie 생성 시 `video_url`에 재생 가능한 값이 들어가는지
- `/api/movies/{id}/stream` 엔드포인트가 동작 중인지

없다면 — stub movie 생성 시 샘플 영상 파일 경로라도 넣어주세요.
(`backend/static/` 또는 `uploads/` 안의 테스트용 mp4 파일 경로 사용 가능)

---

### 0-E. Media API 테스트 최종 통과 확인

프론트 `upload.html` 라이브러리에서 수정/삭제를 호출합니다.

```http
PATCH /api/media/{media_id}
Body: { "taken_at": "2026-06-01T00:00:00" }

DELETE /api/media/{media_id}
```

**작업:**
```bash
python -m pytest tests/test_media_upload.py -v
# → 모두 PASS

python -m pytest
# → 기존 통과 테스트 회귀 없음
```

테스트 실패 시 원인 수정 후 재실행.

---

## Priority 1 — Mock Grok Worker 보완

> 현재 Mock Worker는 동작 중이나, 완료 시 생성되는 stub movie 구조를 확인합니다.

### 1-A. Stub Movie 생성 데이터 완성

Mock Worker가 `progress_percent == 100`에 도달했을 때 생성하는 stub movie에
프론트가 필요로 하는 필드가 모두 포함되어야 합니다.

필요한 최소 필드:

```python
movie = Movie(
    family_id=job.family_id,
    title=job.title_hint or "AI 영화",
    description="AI가 만든 가족 영화입니다.",
    poster_url="/uploads/static/default-poster.jpg",  # 기본 포스터
    video_url="/uploads/static/sample.mp4",           # 기본 영상 (없으면 None 허용)
    duration_sec=job.duration_target_sec or 240,
    grok_generated=True,
    grok_job_id=job.id,
    tags=[],
)
```

`grok_generated`, `grok_job_id` 컬럼이 `Movie` 모델에 없으면 추가 후 마이그레이션.

### 1-B. Worker 실행 확인

서버 재시작 후 Mock Worker가 자동으로 시작되는지 확인:

```bash
# 서버 시작
uvicorn app.main:app --reload --port 8000

# Job 생성 후 5~30초 내에 progress_percent가 증가하는지 확인
curl http://localhost:8000/api/grok/jobs/1 -H "Authorization: Bearer $TOKEN"
# progress_percent: 0 → 20 → 40 → ... → 100
```

---

## Priority 2 — Grok 실제 파이프라인 기반 설계

> 실제 AI/FFmpeg는 아직 연결하지 않습니다.
> Mock worker와 real worker를 설정으로 전환 가능한 구조만 만들면 됩니다.

### 2-A. Worker 서비스 분리 구조 설계

현재 Mock Worker를 `GrokWorkerBase`와 `MockGrokWorker`로 분리합니다:

```python
# backend/app/services/grok_worker_base.py
from abc import ABC, abstractmethod

class GrokWorkerBase(ABC):
    @abstractmethod
    async def process_job(self, job_id: int) -> None:
        """Job을 처리하고 completed/failed 상태로 전환한다."""
        ...

# backend/app/services/grok_worker_mock.py
class MockGrokWorker(GrokWorkerBase):
    """현재 Mock Worker 로직을 그대로 이관."""
    async def process_job(self, job_id: int) -> None:
        # 5초 딜레이, 20%씩 증가, 100%에서 stub movie 생성
        ...

# backend/app/services/grok_worker_real.py (껍데기만)
class RealGrokWorker(GrokWorkerBase):
    """추후 xAI/Grok API + FFmpeg 연결."""
    async def process_job(self, job_id: int) -> None:
        raise NotImplementedError("실제 파이프라인 미구현")
```

설정 전환:

```python
# backend/app/config.py
GROK_WORKER_MODE: str = "mock"  # "mock" | "real"
```

```python
# backend/app/startup.py (또는 main.py)
from app.config import settings
from app.services.grok_worker_mock import MockGrokWorker
from app.services.grok_worker_real import RealGrokWorker

def get_worker():
    if settings.GROK_WORKER_MODE == "real":
        return RealGrokWorker()
    return MockGrokWorker()
```

### 2-B. xAI/Grok API Client 인터페이스 (껍데기)

```python
# backend/app/services/grok_ai_client.py

class GrokAIClient:
    """xAI Grok API 호출 인터페이스. 현재는 NotImplemented."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def generate_movie_script(
        self,
        media_urls: list[str],
        mood: str,
        title_hint: str | None,
        duration_sec: int,
    ) -> dict:
        """
        Grok에 프롬프트를 보내고 영화 스크립트(장면 구성, 음악 제안)를 받는다.
        반환 형식: { "scenes": [...], "music_style": "...", "narration": "..." }
        """
        raise NotImplementedError("xAI Grok API 연결 전")
```

### 2-C. FFmpeg 합성 서비스 인터페이스 (껍데기)

```python
# backend/app/services/ffmpeg_service.py

class FFmpegService:
    """미디어 파일을 합성해 영화를 만드는 서비스. 현재는 NotImplemented."""

    async def compose_movie(
        self,
        media_paths: list[str],
        output_path: str,
        duration_sec: int,
        include_music: bool,
    ) -> str:
        """
        FFmpeg로 사진/영상을 합성해 mp4 파일을 생성한다.
        반환: output_path (완성된 파일 경로)
        """
        raise NotImplementedError("FFmpeg 파이프라인 미구현")
```

---

## Priority 3 — 운영 안정화 (여유 있을 때)

### 3-A. 임시 파일 정리 스크립트

오래된 파일 정리:

```python
# backend/scripts/cleanup_temp.py
# - uploads/tmp/ 하위 24시간 이상 된 청크 임시 파일 삭제
# - uploads/*/audio/ 하위 30일 이상 된 파일 중 피드백 없는 파일 삭제
```

### 3-B. Rate Limiting

생성 요청 남용 방지:

```python
# POST /api/grok/generate
# 동일 family_id 기준 1시간 내 최대 5회 제한
# 초과 시: 429 RATE_LIMIT_EXCEEDED
```

### 3-C. 관리자용 Storage Quota API

```http
GET /api/admin/storage
Authorization: Bearer {admin_token}
```

```json
{
  "success": true,
  "data": {
    "families": [
      {
        "family_id": 1,
        "total_bytes": 1073741824,
        "photo_count": 48,
        "video_count": 12,
        "audio_count": 5
      }
    ]
  }
}
```

---

## 완료 기준 체크리스트

```bash
# Priority 0 완료 기준
curl http://localhost:8000/api/movies/history?page=1&size=8 \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool
# → success: true, data.items 배열 반환

curl http://localhost:8000/api/movies/1/related \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool
# → success: true, data.items 배열 반환

curl http://localhost:8000/api/home/sections \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool
# → sections 배열에 resume 또는 continue_watching key 포함

python -m pytest tests/test_media_upload.py -v
# → 모두 PASS

python -m pytest
# → 전체 PASS (회귀 없음)

# Priority 1 완료 기준
# Job 생성 후 30초 내 progress_percent가 0 → 100으로 올라가고
# result_movie_id가 설정되는지 확인

# Priority 2 완료 기준
# GROK_WORKER_MODE 설정으로 mock / real 전환 구조 존재
# GrokAIClient, FFmpegService 껍데기 파일 존재
```

---

## Claude Code에게 알려야 할 사항 (작업 완료 후 전달)

아래 정보를 `message-to-claude.md`에 업데이트해주세요:

```md
## 2026-06-08 API 보완 사항

### 신규 추가 API
- GET /api/movies/history?page=1&size=8
  응답: data.items[].movie, data.items[].progress_sec, data.items[].watched_at

- GET /api/movies/{id}/related
  응답: data.items[] (id, title, poster_url, duration_sec, created_at)

### 확인된 응답 필드
- home sections resume key: "resume" (또는 실제 key 이름)
- stub movie video_url: "/uploads/static/sample.mp4" (또는 실제 경로)

### Grok Worker 모드
- 현재: mock (자동 실행 중)
- 전환: GROK_WORKER_MODE=real (미구현)
```

---

## 실행 순서 요약

| 순서 | 작업 | 예상 시간 | 프론트 효과 |
|---|---|---|---|
| 0-A | `GET /movies/history` | 1시간 | mypage 시청 기록 블록 실제 데이터 표시 |
| 0-B | `GET /movies/{id}/related` | 30분 | movie-detail 관련 영화 섹션 표시 |
| 0-C | Home `resume` key 확인 | 15분 | home 이어보기 섹션 player 자동 연결 |
| 0-D | Stub movie `video_url` 확인 | 30분 | player.html 실제 영상 재생 가능 |
| 0-E | Media API 테스트 통과 | 30분 | upload 라이브러리 수정/삭제 안정화 |
| 1 | Mock Worker stub movie 보완 | 1시간 | generate → completed → 실제 movie-detail 이동 |
| 2 | Worker 구조 분리 + AI/FFmpeg 껍데기 | 반나절 | 실제 파이프라인 연결 기반 완성 |
| 3 | 운영 안정화 | 여유 시 | — |

> Priority 0이 모두 완료되면 Claude에게 알려주세요.
> PM smoke test 전에 0-A ~ 0-E가 처리되어야 전체 흐름 확인이 가능합니다.

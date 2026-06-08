# Codex 백엔드 작업 프롬프트 — Round 3

> **작성일:** 2026-06-08  
> **우선순위 순서대로 실행:** Priority 1 → Priority 2  
> **전제:** `backend/` 폴더만 수정. `frontend/`, `shared/` 절대 건드리지 마세요.  
> **응답 형식:** 모든 응답은 `{ success, data }` 또는 `{ success: false, error: { code, message, details } }` 형식 준수.

---

## ✅ 현재 상태 확인 (요청 전 필수 체크)

| 항목 | 파일 | 상태 |
|------|------|------|
| `Feedback` 모델 `audio_url` 컬럼 | `models/feedback.py` | ✅ 이미 있음 |
| `POST /feedbacks` 텍스트 작성 | `routers/feedbacks.py` | ✅ 이미 있음 |
| `GrokJob` 모델 | `models/grok_job.py` | ✅ 기본 구조 있음 |
| `routers/grok.py` | — | ❌ 없음 |
| `schemas/grok.py` | — | ❌ 없음 |
| `POST /feedbacks/audio` 파일 업로드 | — | ❌ 없음 |

---

## 🔴 Priority 1 — 음성 피드백 파일 업로드 API

> **왜 필요한가:**  
> 프론트 `feedback.html`에서 브라우저 마이크로 녹음한 WebM Blob을 서버에 올린 뒤  
> 반환된 `audio_url`을 `POST /feedbacks`의 `audio_url` 필드에 담아 피드백을 저장한다.  
> 현재 `Feedback` 모델에 `audio_url` 컬럼은 있지만, 파일을 받아 저장하는 엔드포인트가 없다.

```
=== CODEX PRIORITY 1 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix 음성 피드백 파일 업로드 API를 구현해주세요.

## 필수 문서 읽기 (먼저 읽고 시작)
1. ./shared/api-spec.md — #5 Feedbacks 섹션
2. ./backend/app/routers/feedbacks.py — 기존 피드백 라우터 구조
3. ./backend/app/models/feedback.py — Feedback 모델 확인
4. ./backend/app/routers/media.py — 파일 저장 방식 참고
5. ./backend/app/services/storage_service.py — UPLOAD_ROOT 경로 확인

## 작업 내용

### 1. 새 엔드포인트 추가: `POST /api/movies/{movie_id}/feedbacks/audio`

**기능:** 음성 파일을 서버에 저장하고, 저장 경로를 `audio_url`로 반환한다.
이 URL은 이후 `POST /api/movies/{movie_id}/feedbacks`의 `audio_url` 필드에 사용된다.

**파일 저장 경로:**
```
uploads/family_{family_id}/audio/{uuid4_hex}.{ext}
```

**허용 확장자:** `webm`, `mp3`, `m4a`, `ogg`  
**최대 파일 크기:** 10MB  
**인증:** Bearer 토큰 필요. 해당 영화와 같은 가족이어야 함.

**Request:**
```
POST /api/movies/{movie_id}/feedbacks/audio
Content-Type: multipart/form-data

audio: <파일>
```

**Response 201:**
```json
{
  "success": true,
  "data": {
    "audio_url": "/uploads/family_1/audio/a3f9c12d.webm"
  }
}
```

**Error codes:**
- `404 MOVIE_NOT_FOUND` — 영화 없음
- `403 NOT_YOUR_FAMILY` — 다른 가족 영화
- `400 UNSUPPORTED_AUDIO_FORMAT` — 허용되지 않는 확장자 (code: `UNSUPPORTED_AUDIO_FORMAT`)
- `400 AUDIO_TOO_LARGE` — 10MB 초과 (code: `AUDIO_TOO_LARGE`)

### 2. `app/routers/feedbacks.py` 수정

기존 파일에 아래 라우터를 추가:

```python
from fastapi import UploadFile, File
import uuid, shutil
from pathlib import Path
from app.services.storage_service import UPLOAD_ROOT

ALLOWED_AUDIO_EXT  = {"webm", "mp3", "m4a", "ogg"}
MAX_AUDIO_BYTES    = 10 * 1024 * 1024  # 10MB

@router.post(
    "/api/movies/{movie_id}/feedbacks/audio",
    response_model=SuccessResponse[dict],
    status_code=status.HTTP_201_CREATED,
)
async def upload_feedback_audio(
    movie_id: int,
    audio: UploadFile = File(...),
    current_user: Annotated[Member, Depends(get_current_user)] = ...,
    db: Annotated[Session, Depends(get_db)] = ...,
):
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    ext = (audio.filename or "").rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_AUDIO_EXT:
        raise HTTPException(400, detail={"code": "UNSUPPORTED_AUDIO_FORMAT"})

    # 크기 확인 (스트리밍 읽기 후 되감기)
    content = await audio.read()
    if len(content) > MAX_AUDIO_BYTES:
        raise HTTPException(400, detail={"code": "AUDIO_TOO_LARGE"})

    out_dir = UPLOAD_ROOT / f"family_{current_user.family_id}" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.{ext}"
    (out_dir / filename).write_bytes(content)

    audio_url = f"/uploads/family_{current_user.family_id}/audio/{filename}"
    return SuccessResponse(data={"audio_url": audio_url})
```

> **주의:** `fastapi.HTTPException`을 import하여 사용하거나, 기존 커스텀 예외 패턴에 맞게 조정.

### 3. `app/exceptions.py` 수정 (필요 시)

기존 예외 클래스 패턴에 맞춰 `UnsupportedAudioFormatError`, `AudioTooLargeError`를 추가해도 됨.
단, 기존 코드 스타일과 일치시킬 것.

## 테스트

```python
# tests/test_feedback_audio.py

def test_upload_audio_webm(client, auth_headers, db, sample_movie):
    audio_bytes = b"RIFF....WEBM"  # 최소 바이트
    files = {"audio": ("test.webm", audio_bytes, "audio/webm")}
    res = client.post(
        f"/api/movies/{sample_movie.id}/feedbacks/audio",
        headers=auth_headers,
        files=files,
    )
    assert res.status_code == 201
    data = res.json()["data"]
    assert "audio_url" in data
    assert data["audio_url"].endswith(".webm")

def test_upload_audio_invalid_format(client, auth_headers, sample_movie):
    files = {"audio": ("test.exe", b"binary", "application/octet-stream")}
    res = client.post(
        f"/api/movies/{sample_movie.id}/feedbacks/audio",
        headers=auth_headers,
        files=files,
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "UNSUPPORTED_AUDIO_FORMAT"

def test_upload_audio_too_large(client, auth_headers, sample_movie):
    big = b"x" * (10 * 1024 * 1024 + 1)
    files = {"audio": ("big.webm", big, "audio/webm")}
    res = client.post(
        f"/api/movies/{sample_movie.id}/feedbacks/audio",
        headers=auth_headers,
        files=files,
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "AUDIO_TOO_LARGE"

def test_upload_audio_wrong_family(client, other_family_headers, sample_movie):
    files = {"audio": ("test.webm", b"data", "audio/webm")}
    res = client.post(
        f"/api/movies/{sample_movie.id}/feedbacks/audio",
        headers=other_family_headers,
        files=files,
    )
    assert res.status_code == 403
```

## 완료 기준
```bash
pytest tests/test_feedback_audio.py -v
# → 모두 PASS

# 수동 확인
curl -X POST http://localhost:8000/api/movies/1/feedbacks/audio \
  -H "Authorization: Bearer $TOKEN" \
  -F "audio=@test.webm" | python -m json.tool
# → { "success": true, "data": { "audio_url": "/uploads/..." } }
```

=== CODEX PRIORITY 1 PROMPT END ===
```

---

## 🔴 Priority 2 — Grok AI 영화 생성 플로우 구현

> **왜 필요한가:**  
> 프론트 `mypage.html` (또는 별도 generate 페이지)에서 가족이 미디어를 선택해  
> AI 영화 자동 생성을 요청한다. `GrokJob` 모델은 이미 있지만  
> 라우터, 스키마, 서비스가 전부 없다.  
> **실제 AI 생성 로직은 이번 범위 밖** — 작업 큐 CRUD와 상태 polling만 구현한다.

```
=== CODEX PRIORITY 2 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix Grok AI 영화 생성 플로우의 백엔드 인프라를 구현해주세요.

## 필수 문서 읽기 (먼저 읽고 시작)
1. ./shared/api-spec.md — #6 Grok AI Movie Generation 섹션
2. ./backend/app/models/grok_job.py — 기존 GrokJob 모델 확인
3. ./backend/app/routers/media.py — 라우터 패턴 참고
4. ./backend/app/main.py — 라우터 등록 방식 확인

## ⚠️ 이번 범위 (명확히 제한)

| 포함 | 제외 |
|------|------|
| Job CRUD (생성/조회/목록) | 실제 AI/FFmpeg 생성 로직 |
| 상태 polling 엔드포인트 | 영상 합성 |
| 미디어 ID 유효성 검사 (최소 3개, 내 가족 파일인지) | 외부 API 호출 |
| Job 상태 수동 업데이트 (테스트/관리용) | 백그라운드 큐 워커 |

실제 생성은 나중에 붙인다. 지금은 Job을 만들고, polling하고, 수동으로 상태를 바꿀 수 있는 인프라만 완성한다.

## 작업 내용

### Step 1. GrokJob 모델 컬럼 보강

`app/models/grok_job.py`에 없는 컬럼 추가 (기존 컬럼은 건드리지 말 것):

```python
# 추가할 컬럼
title_hint: Mapped[str | None] = mapped_column(String(200))
mood: Mapped[str | None] = mapped_column(String(50))
duration_target_sec: Mapped[int | None] = mapped_column()
include_music: Mapped[bool] = mapped_column(default=True, nullable=False)
additional_prompt: Mapped[str | None] = mapped_column(Text)
progress_percent: Mapped[int] = mapped_column(default=0, nullable=False)
current_step: Mapped[str | None] = mapped_column(String(200))
estimated_seconds: Mapped[int | None] = mapped_column()
error_message: Mapped[str | None] = mapped_column(Text)
member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
```

그리고 Alembic 마이그레이션 파일 추가 후 `alembic upgrade head` 실행.

### Step 2. `app/schemas/grok.py` 신규 생성

```python
from pydantic import BaseModel, field_validator
from datetime import datetime
from app.models.grok_job import GrokJobStatus

VALID_MOODS = {"warm", "nostalgic", "playful", "cinematic", "quiet"}

class GrokGenerateRequest(BaseModel):
    title_hint: str | None = None
    media_ids: list[int]           # 최소 3개 (validator로 검사)
    mood: str | None = "warm"
    duration_target_sec: int | None = 240
    include_music: bool = True
    additional_prompt: str | None = None

    @field_validator("media_ids")
    @classmethod
    def check_min_media(cls, v):
        if len(v) < 3:
            raise ValueError("최소 3개의 미디어가 필요합니다")
        return v

    @field_validator("mood")
    @classmethod
    def check_mood(cls, v):
        if v and v not in VALID_MOODS:
            raise ValueError(f"mood는 {VALID_MOODS} 중 하나여야 합니다")
        return v

class GrokJobOut(BaseModel):
    job_id: int
    status: GrokJobStatus
    progress_percent: int
    current_step: str | None
    estimated_seconds: int | None
    estimated_remaining_seconds: int | None
    result_movie_id: int | None
    error_message: str | None
    created_at: datetime
    completed_at: datetime | None

class GrokJobCreateOut(BaseModel):
    job_id: int
    status: GrokJobStatus
    estimated_seconds: int | None
    created_at: datetime

class GrokJobList(BaseModel):
    items: list[GrokJobOut]
    page: int
    size: int
    total: int
    has_next: bool
```

### Step 3. `app/routers/grok.py` 신규 생성

```python
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from app.database import get_db
from app.dependencies import get_current_user
from app.models.member import Member
from app.models.grok_job import GrokJob, GrokJobStatus
from app.models.mediafile import MediaFile
from app.schemas.common import SuccessResponse
from app.schemas.grok import GrokGenerateRequest, GrokJobOut, GrokJobCreateOut, GrokJobList
from app.services.permission_service import ensure_same_family

router = APIRouter(prefix="/api/grok", tags=["grok"])

def _to_job_out(job: GrokJob) -> GrokJobOut:
    return GrokJobOut(
        job_id=job.id,
        status=job.status,
        progress_percent=job.progress_percent,
        current_step=job.current_step,
        estimated_seconds=job.estimated_seconds,
        estimated_remaining_seconds=None,  # 추후 계산 로직 추가
        result_movie_id=job.result_movie_id,
        error_message=job.error_message,
        created_at=job.created_at,
        completed_at=job.completed_at,
    )


@router.post("/generate", response_model=SuccessResponse[GrokJobCreateOut], status_code=status.HTTP_202_ACCEPTED)
def generate_movie(
    payload: GrokGenerateRequest,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    # 미디어 ID 유효성 검사 (내 가족 파일인지 + 존재 여부)
    media_files = (
        db.query(MediaFile)
        .filter(MediaFile.id.in_(payload.media_ids), MediaFile.family_id == current_user.family_id)
        .all()
    )
    if len(media_files) < 3:
        raise HTTPException(
            status_code=400,
            detail={"code": "NOT_ENOUGH_MEDIA", "message": "최소 3개의 미디어가 필요합니다"}
        )

    job = GrokJob(
        family_id=current_user.family_id,
        member_id=current_user.id,
        status=GrokJobStatus.pending,
        source_files=payload.media_ids,
        prompt=payload.additional_prompt,
        title_hint=payload.title_hint,
        mood=payload.mood,
        duration_target_sec=payload.duration_target_sec,
        include_music=payload.include_music,
        estimated_seconds=180,  # 기본 추정값
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    return SuccessResponse(data=GrokJobCreateOut(
        job_id=job.id,
        status=job.status,
        estimated_seconds=job.estimated_seconds,
        created_at=job.created_at,
    ))


@router.get("/jobs/{job_id}", response_model=SuccessResponse[GrokJobOut])
def get_job_status(
    job_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    job = db.query(GrokJob).filter(GrokJob.id == job_id).first()
    if job is None:
        raise HTTPException(404, detail={"code": "JOB_NOT_FOUND"})
    if job.family_id != current_user.family_id:
        raise HTTPException(403, detail={"code": "NOT_YOUR_FAMILY"})
    return SuccessResponse(data=_to_job_out(job))


@router.get("/jobs", response_model=SuccessResponse[GrokJobList])
def list_my_jobs(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: int = 1,
    size: int = 10,
):
    page = max(page, 1)
    size = min(max(size, 1), 50)
    query = db.query(GrokJob).filter(GrokJob.family_id == current_user.family_id)
    total = query.count()
    jobs = query.order_by(GrokJob.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return SuccessResponse(data=GrokJobList(
        items=[_to_job_out(j) for j in jobs],
        page=page, size=size, total=total, has_next=page * size < total,
    ))
```

### Step 4. `app/main.py` 라우터 등록

`app/main.py`에 grok 라우터 추가:
```python
from app.routers import auth, families, feedbacks, grok, likes, media, members, movies, tags, views
# ...
app.include_router(grok.router)
```

### Step 5. MediaFile 모델에 `family_id` 컬럼 확인

`app/models/mediafile.py`에 `family_id` 컬럼이 있는지 확인한다.
없다면 — Alembic 마이그레이션으로 추가하고, media 업로드 시 `family_id`를 저장하도록 수정.

## 테스트

```python
# tests/test_grok.py

def test_generate_movie_success(client, auth_headers, db, sample_media_files):
    # sample_media_files: fixture로 3개 이상의 MediaFile 생성
    media_ids = [m.id for m in sample_media_files[:3]]
    res = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": media_ids, "mood": "warm"},
    )
    assert res.status_code == 202
    data = res.json()["data"]
    assert data["status"] == "pending"
    assert "job_id" in data

def test_generate_movie_not_enough_media(client, auth_headers, db, sample_media_files):
    res = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": [sample_media_files[0].id, sample_media_files[1].id]},
    )
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "NOT_ENOUGH_MEDIA"

def test_get_job_status(client, auth_headers, db, sample_grok_job):
    res = client.get(f"/api/grok/jobs/{sample_grok_job.id}", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["status"] == "pending"
    assert data["progress_percent"] == 0

def test_list_my_jobs(client, auth_headers, db, sample_grok_job):
    res = client.get("/api/grok/jobs", headers=auth_headers)
    assert res.status_code == 200
    assert len(res.json()["data"]["items"]) >= 1

def test_get_job_wrong_family(client, other_family_headers, db, sample_grok_job):
    res = client.get(f"/api/grok/jobs/{sample_grok_job.id}", headers=other_family_headers)
    assert res.status_code == 403

def test_generate_invalid_mood(client, auth_headers, sample_media_files):
    media_ids = [m.id for m in sample_media_files[:3]]
    res = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": media_ids, "mood": "invalid_mood"},
    )
    assert res.status_code == 422
```

## 완료 기준
```bash
# Alembic 마이그레이션 적용
python -m alembic upgrade head

# 테스트 전체 통과
pytest tests/test_grok.py -v
# → 모두 PASS

# 기존 테스트 회귀 없는지 확인
pytest -v
# → 기존 passing 테스트 모두 PASS 유지

# 수동 확인
curl -X POST http://localhost:8000/api/grok/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"media_ids": [1,2,3], "mood": "warm"}' | python -m json.tool
# → { "success": true, "data": { "job_id": 1, "status": "pending", ... } }

curl http://localhost:8000/api/grok/jobs/1 \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool
# → { "success": true, "data": { "status": "pending", "progress_percent": 0, ... } }
```

=== CODEX PRIORITY 2 PROMPT END ===
```

---

## 요약 — 실행 순서

| 순서 | 프롬프트 | 예상 소요 | 완료 후 프론트 효과 |
|------|---------|----------|-------------------|
| 1 | 음성 피드백 업로드 API | 1~2시간 | `feedback.html` 녹음 버튼 → 음성 피드백 저장 가능 |
| 2 | Grok 생성 플로우 인프라 | 반나절 | `mypage.html` AI 영화 생성 요청 + 진행률 polling 가능 |

> **Priority 1이 완료되면** Claude는 즉시 `feedback.html` 녹음 UI를 붙일 수 있습니다.  
> **Priority 2가 완료되면** Claude는 `mypage.html` + AI 생성 페이지 프론트를 진행합니다.  
> 두 작업은 독립적이므로 병렬 진행도 가능합니다.

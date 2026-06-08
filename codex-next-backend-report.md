# Codex Next Backend 작업 보고

작성일: 2026-06-08

## 완료한 작업

### 1. 음성 피드백 업로드 API

새 엔드포인트:

```http
POST /api/movies/{movie_id}/feedbacks/audio
Content-Type: multipart/form-data
Authorization: Bearer {access_token}
```

Form field:

```text
audio: File
```

응답:

```json
{
  "success": true,
  "data": {
    "audio_url": "/uploads/family_1/audio/{uuid}.webm"
  }
}
```

지원 확장자:

```text
webm, mp3, m4a, ogg
```

제한:

```text
최대 10MB
```

에러 코드:

```text
UNSUPPORTED_AUDIO_FORMAT
AUDIO_TOO_LARGE
MOVIE_NOT_FOUND
NOT_YOUR_FAMILY
```

사용 흐름:

1. 프론트에서 녹음 파일을 `/feedbacks/audio`로 업로드
2. 응답의 `audio_url`을 받음
3. 기존 `POST /api/movies/{movie_id}/feedbacks`에 `audio_url`을 넣어 피드백 생성

### 2. Grok AI 영화 생성 Job 인프라

실제 AI/FFmpeg 생성은 아직 붙이지 않고, 생성 요청과 진행률 polling 기반을 만들었습니다.

새 엔드포인트:

```http
POST /api/grok/generate
GET /api/grok/jobs/{job_id}
GET /api/grok/jobs?page=1&size=10
PATCH /api/grok/jobs/{job_id}/status
```

`POST /api/grok/generate` 요청 예시:

```json
{
  "title_hint": "봄날의 가족 여행",
  "media_ids": [1, 2, 3],
  "mood": "warm",
  "duration_target_sec": 240,
  "include_music": true,
  "additional_prompt": "따뜻하고 잔잔한 분위기"
}
```

요구 조건:

```text
media_ids는 현재 가족의 MediaFile이어야 함
최소 3개 이상 필요
```

허용 mood:

```text
warm, nostalgic, playful, cinematic, quiet
```

응답 예시:

```json
{
  "success": true,
  "data": {
    "job_id": 1,
    "status": "pending",
    "estimated_seconds": 180,
    "created_at": "..."
  }
}
```

상태 조회 응답에는 다음 값이 포함됩니다:

```text
status
progress_percent
current_step
estimated_seconds
estimated_remaining_seconds
result_movie_id
error_message
created_at
completed_at
```

관리자용 상태 업데이트:

```http
PATCH /api/grok/jobs/{job_id}/status
```

관리자만 호출 가능하며 프론트 진행률 UI 테스트에 사용할 수 있습니다.

### 3. 공통 Validation Error 보강

Pydantic validator가 만든 `ValueError` 객체가 JSON 직렬화 실패를 일으킬 수 있어, 공통 validation error handler에서 `jsonable_encoder`로 안전하게 변환하도록 수정했습니다.

### 4. DB 마이그레이션

추가 마이그레이션:

```text
20260608_0004_grok_job_infra.py
```

추가 컬럼:

```text
grok_jobs.title_hint
grok_jobs.mood
grok_jobs.duration_target_sec
grok_jobs.include_music
grok_jobs.additional_prompt
grok_jobs.progress_percent
grok_jobs.current_step
grok_jobs.estimated_seconds
grok_jobs.error_message
grok_jobs.member_id
```

MySQL 적용 완료:

```text
alembic head: 20260608_0004
```

## 검증 결과

```text
python -m py_compile: 통과
python -m pytest tests/test_feedback_audio.py tests/test_grok.py -v: 12 passed
python -m pytest: 38 passed
python -m alembic upgrade head: 통과
```

서버 상태:

```text
Backend: http://127.0.0.1:8000
PID: 27800
Health: OK

Frontend: http://127.0.0.1:5501/pages/home.html
PID: 11176
```

## 다음 백엔드 진행 계획

### Priority 1. Grok 실제 생성 파이프라인 준비

- `GrokJob` 상태를 `pending -> processing -> completed/failed`로 전환하는 worker 구조 설계
- FFmpeg 합성 파이프라인 인터페이스 추가
- Grok/xAI API 호출 서비스 껍데기 추가
- 실패 시 `error_message` 기록 및 재시도 정책 추가

### Priority 2. 생성 결과 Movie 연결

- 생성 완료 시 `movies` row 자동 생성
- `result_movie_id` 연결
- 생성된 poster/video URL 저장
- `grok_generated=true` 설정

### Priority 3. 운영 안정화

- 오래된 audio/temp/chunk 파일 정리 스크립트
- 관리자용 Job 목록/필터
- storage quota API
- rate limit

## Claude Code에게 알릴 사항

프론트엔드에서 이제 음성 피드백과 AI 생성 진행률 UI를 연결할 수 있습니다.

### 음성 피드백 연결 순서

1. 브라우저 `MediaRecorder`로 `webm` Blob 생성
2. `FormData`에 `audio` 필드로 파일 추가
3. `POST /api/movies/{movie_id}/feedbacks/audio` 호출
4. 응답의 `audio_url`을 기존 피드백 생성 API에 전달

```js
const formData = new FormData();
formData.append('audio', audioBlob, 'feedback.webm');

const upload = await apiRequest(`/movies/${movieId}/feedbacks/audio`, {
  method: 'POST',
  body: formData,
});

await apiRequest(`/movies/${movieId}/feedbacks`, {
  method: 'POST',
  body: JSON.stringify({
    content,
    audio_url: upload.data.audio_url,
  }),
});
```

### Grok 생성 UI 연결 순서

1. 사용자가 미디어 3개 이상 선택
2. `POST /api/grok/generate`
3. 반환된 `job_id` 저장
4. `GET /api/grok/jobs/{job_id}`를 주기적으로 polling
5. `status === "completed"`이고 `result_movie_id`가 있으면 영화 상세/플레이어로 이동

### Claude 주의사항

- `media_ids`는 최소 3개 이상이어야 합니다.
- 선택한 미디어가 현재 가족 파일이 아니면 `NOT_ENOUGH_MEDIA`로 실패할 수 있습니다.
- mood는 `warm`, `nostalgic`, `playful`, `cinematic`, `quiet` 중 하나만 사용하세요.
- 실제 AI 생성은 아직 연결 전이므로 현재는 pending/processing 상태 UI 검증용입니다.
- 관리자 테스트 화면에서만 `PATCH /api/grok/jobs/{job_id}/status`를 사용하세요.

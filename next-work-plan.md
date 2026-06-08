# MemoryFlix 다음 작업계획서

작성일: 2026-06-08

## 1. 현재 기준점

다음 문서를 기준으로 현재 상태를 재정리했습니다.

- `sprint-plan.md`
- `codex-now-backend-report.md`
- `codex-next-backend-report.md`
- `codex-next-prompt.md`
- `message-to-claude.md`
- `claude-code-next-prompt.md`

현재 MemoryFlix는 원래 Sprint Plan 기준으로 Week 4-5 기능 대부분과 Week 7 Grok Job 인프라 일부가 앞당겨 완료된 상태입니다.

## 2. 이미 완료된 백엔드 범위

### Auth / Family

- 가족 생성
- 가족 참여
- 로그인
- 토큰 refresh
- 현재 사용자 조회
- 가족 격리 권한 처리

### Movies / Home / Members

- 홈 섹션 API
- 영화 CRUD
- 영화 상세
- 좋아요
- 시청 기록
- 이어보기
- 검색
- 태그
- 멤버 목록/내 정보 수정

### Media

- 단일 업로드
- 배치 업로드
- 청크 업로드
- 미디어 라이브러리
- 라이브러리 summary
- EXIF/GPS 추출
- FFmpeg 썸네일
- S3/R2 전환 가능한 저장소 구조

### Player

- Range Request 기반 비디오 스트리밍
- `<video src>`에서 사용 가능한 query token 방식

```js
video.src = `${API_BASE_URL}/movies/${movieId}/stream?token=${accessToken}`;
```

### Feedback

- 영화별 피드백 목록
- 피드백 생성
- 피드백 삭제
- 가족 전체 피드백 타임라인
- 음성 피드백 업로드

음성 업로드 연결:

```http
POST /api/movies/{movie_id}/feedbacks/audio
```

Form field:

```text
audio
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

### Grok Job 인프라

- Grok 생성 요청 Job 생성
- Job 목록
- Job 상세 polling
- 관리자용 상태 업데이트
- `title_hint`, `progress_percent`, `result_movie_id` 응답 포함
- Mock Grok Worker
  - 5초마다 pending/processing Job 처리
  - 진행률 20%씩 증가
  - 100% 도달 시 stub movie 생성
  - `title_hint === "fail"`이면 failed 처리

```http
POST /api/grok/generate
GET /api/grok/jobs
GET /api/grok/jobs/{job_id}
PATCH /api/grok/jobs/{job_id}/status
```

## 3. 현재 서버 상태

```text
Backend:  http://127.0.0.1:8000
Frontend: http://127.0.0.1:5501/pages/home.html
```

현재 백엔드는 `20260608_0004` 마이그레이션까지 적용된 상태입니다.

## 4. 다음 진행 원칙

### 원칙 1. 프론트 연결 검증을 먼저 끝낸다

백엔드는 이미 Week 4-5와 Grok Job 인프라를 앞당겨 제공했습니다. 따라서 다음 순서는 백엔드를 더 벌리기보다 Claude Code가 실제 화면에서 API를 모두 연결하고, 사용자 흐름이 끊기지 않는지 확인하는 것이 우선입니다.

### 원칙 2. 백엔드는 실제 Grok 생성 파이프라인 준비로 이동한다

프론트 연결이 안정화되면 Codex는 Grok/xAI 호출, FFmpeg 합성, Job worker 구조로 넘어갑니다.

### 원칙 3. shared/api-spec.md는 아직 최종 동기화 전으로 둔다

현재 빠르게 개발 중이므로 `message-to-claude.md`와 각 보고서를 우선 기준으로 쓰고, 프론트 연결이 한 차례 안정화된 뒤 `shared/api-spec.md`를 한 번에 정리하는 편이 안전합니다.

## 5. Claude Code 다음 작업계획

### Priority 1. 음성 피드백 UI 연결

대상:

- `frontend/pages/movie-detail.html`
- `frontend/pages/feedback.html`
- `frontend/scripts/api.js`

작업:

- 브라우저 `MediaRecorder`로 `webm` Blob 생성
- `FormData`에 반드시 `audio` 필드로 추가
- `POST /api/movies/{movie_id}/feedbacks/audio` 호출
- 응답의 `audio_url`을 기존 피드백 생성 API에 전달
- 피드백 목록과 가족 타임라인에서 `<audio src>`로 재생

프론트 예시:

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

완료 기준:

- 녹음 시작/중지 가능
- 업로드 실패 시 `UNSUPPORTED_AUDIO_FORMAT`, `AUDIO_TOO_LARGE` 분기 처리
- 생성된 피드백에서 오디오 재생 가능
- 모바일에서도 녹음 UI가 깨지지 않음

### Priority 2. Grok Job UI 연결

대상:

- `frontend/pages/mypage.html`
- AI 생성 화면이 별도라면 해당 페이지
- `frontend/pages/upload.html`
- `frontend/scripts/api.js`

작업:

- 미디어 3개 이상 선택 UI
- mood 선택 UI
- title hint 입력
- 추가 prompt 입력
- `POST /api/grok/generate`
- `GET /api/grok/jobs/{job_id}` polling
- `GET /api/grok/jobs` 목록 표시
- `title_hint`, `progress_percent`, `result_movie_id` 표시

완료 기준:

- 미디어가 3개 미만이면 프론트에서 먼저 안내
- Job 생성 후 진행률 UI 표시
- `pending`, `processing`, `completed`, `failed` 상태별 화면 처리
- `result_movie_id`가 생기면 영화 상세/플레이어 이동 버튼 표시

### Priority 3. Player 최종 확인

대상:

- `frontend/pages/player.html`

작업:

- 비디오 URL을 query token 방식으로 사용
- `GET /api/movies/{movie_id}/resume`로 시작 위치 복원
- 재생 중 `POST /api/movies/{movie_id}/view` 주기 저장
- 종료/뒤로가기 시 마지막 위치 저장

필수 형식:

```js
const streamUrl = `${API_BASE_URL}/movies/${movieId}/stream?token=${accessToken}`;
```

완료 기준:

- 브라우저에서 실제 비디오 재생
- seek 가능
- 새로 들어와도 이어보기 위치 복원

### Priority 4. Upload / Media Library 완성도 점검

대상:

- `frontend/pages/upload.html`

작업:

- 큰 영상은 청크 업로드 사용
- 작은 사진/영상은 일반 업로드 사용
- 라이브러리 summary 표시
- `file_type`, `from_date`, `to_date`, `sort` 필터 연결

완료 기준:

- 업로드 후 라이브러리 자동 갱신
- `summary.photo_count`, `summary.video_count`, `summary.total_size_bytes` 표시
- 업로드 실패/중단 상태 UI 처리

## 6. Codex 다음 작업계획

### Priority 1. 프론트 연결 중 발생하는 API 이슈 즉시 대응

Claude 작업 중 다음 문제가 나오면 Codex가 바로 처리합니다.

- CORS 추가 포트
- 응답 필드 누락
- API 경로 mismatch
- 권한 에러 코드 조정
- static `/uploads` 재생 문제
- MySQL 마이그레이션 누락

### Priority 2. Grok 실제 생성 파이프라인 설계

작업:

- `GrokJob` 상태 전이 정책 확정
- `pending -> processing -> completed/failed`
- worker 서비스 구조 설계
- xAI/Grok API client 인터페이스 추가
- FFmpeg 합성 서비스 인터페이스 추가
- 실패 시 `error_message` 저장

완료 기준:

- 실제 외부 API를 붙이기 전에도 worker를 테스트할 수 있음
- mock generator로 `completed` 상태와 `result_movie_id` 생성 가능

### Priority 3. 생성 결과 Movie 연결

작업:

- Job 완료 시 `movies` row 자동 생성
- `result_movie_id` 저장
- `grok_generated=true`
- 생성된 video/poster URL 저장

완료 기준:

- 프론트 polling 중 `result_movie_id`가 생김
- 해당 ID로 `movie-detail.html` 또는 `player.html` 이동 가능

### Priority 4. 운영 안정화

작업:

- 오래된 `uploads/tmp` 정리 스크립트
- 오래된 audio test/temp 파일 정리 정책
- rate limit
- 관리자용 storage quota API
- 에러 로깅 구조 정리

## 7. PM 확인 체크리스트

### 지금 바로 확인할 것

- 새 가족 생성이 되는지
- 로그인 후 home 진입이 되는지
- 업로드된 영상이 player에서 재생되는지
- 피드백 텍스트 작성이 되는지
- 음성 피드백 UI가 Claude 작업 후 실제로 녹음/재생되는지

### Claude 작업 후 확인할 것

- 오디오 피드백 녹음
- 오디오 피드백 저장
- 가족 피드백 타임라인에서 재생
- Grok Job 생성
- Grok Job 진행률 표시
- Job 목록에서 `title_hint` 표시

## 8. 권장 진행 순서

1. Claude Code가 음성 피드백 UI 연결
2. Claude Code가 Grok Job UI 연결
3. Codex가 프론트 연결 중 나온 API 이슈 즉시 수정
4. PM이 브라우저에서 가족 생성부터 피드백/Grok Job까지 smoke test
5. Claude Code가 Mock Grok Worker 기반으로 `generate.html` 전체 흐름 연결
6. Codex가 실제 Grok/xAI + FFmpeg worker pipeline 시작
7. Claude Code가 AI 생성 화면을 premium UX로 다듬기
8. `shared/api-spec.md` 최종 동기화

## 9. Claude Code에게 바로 보낼 요약

```md
Claude, 다음 작업은 프론트 연결 안정화입니다.

1. 음성 피드백
- `POST /api/movies/{movie_id}/feedbacks/audio`
- `FormData` field명은 반드시 `audio`
- 응답 `data.audio_url`을 기존 `POST /api/movies/{movie_id}/feedbacks`에 넣어 저장
- `/uploads/...` URL은 `<audio src>`로 바로 재생 가능

2. Grok Job UI
- `POST /api/grok/generate`
- `GET /api/grok/jobs`
- `GET /api/grok/jobs/{job_id}`
- 목록/상세 응답에 `title_hint`, `progress_percent`, `result_movie_id` 포함됨
- `media_ids`는 최소 3개 이상
- mood는 `warm`, `nostalgic`, `playful`, `cinematic`, `quiet`

3. Player
- 비디오 재생은 반드시:
  `video.src = ${API_BASE_URL}/movies/${movieId}/stream?token=${accessToken}`

4. 주의
- `backend/`는 수정하지 말고, 필요한 API 변경은 Codex에게 요청
- 실패 응답은 항상 `json.error.code` 기준으로 분기
- 기존 디자인 토큰과 MemoryFlix 톤 유지
```

# Claude Code 작업 인계 프롬프트 - Grok Pipeline 연동

작성일: 2026-06-08

Claude, 백엔드 Grok pipeline 보강이 완료되었습니다. 이제 프론트엔드에서는 아래 API를 기준으로 실제 사용자 흐름을 연결해 주세요.

## 1. Generate 화면 우선 연결

`generate.html`에서 다음 흐름을 완성해 주세요.

- 생성 요청: `POST /api/grok/generate`
- 작업 조회: `GET /api/grok/jobs/{job_id}`
- polling 간격: 3~5초
- `progress_percent`를 UI 진행률로 표시
- `status === "completed"`이고 `result_movie_id`가 있으면 `movie-detail.html?id={result_movie_id}`로 이동
- 실패 테스트: `title_hint` 값을 `fail`로 보내면 `status: failed`가 반환되므로 실패 UI를 확인

## 2. 보강된 백엔드 API

새로 사용할 수 있는 API입니다.

- `GET /api/movies/history?page=1&size=8`
  - `data.items[].movie`
  - `data.items[].progress_sec`
  - `data.items[].watched_at`

- `GET /api/movies/{movie_id}/related`
  - `data.items[]`
  - 각 item: `id`, `title`, `poster_url`, `duration_sec`, `created_at` 계열 카드 표시용 필드

- `GET /api/home/sections`
  - 기존 `GET /api/movies/home`과 같은 구조
  - 이어보기 섹션 key는 `resume`
  - resume 섹션 movie에는 `progress_sec`가 포함될 수 있음

## 3. Player 연결 방식

비디오 재생은 계속 아래 방식을 사용해 주세요.

```js
video.src = `${API_BASE_URL}/movies/${movieId}/stream?token=${accessToken}`;
```

Mock Grok Worker가 생성하는 stub movie에는 `video_url`, `duration_sec`, `grok_generated`, `grok_job_id`가 들어갑니다. 프론트에서는 `video_url`을 직접 재생하지 말고 위 stream API를 사용해 주세요.

## 4. 사진관 작품 관리

`upload.html` 라이브러리 카드에서 다음 API를 연결 상태로 유지해 주세요.

- 수정: `PATCH /api/media/{media_id}`
- 삭제: `DELETE /api/media/{media_id}`
- 삭제 후 grid와 summary 자동 갱신
- 모바일에서 수정/삭제 버튼이 겹치지 않게 확인

## 5. 주의사항

- 백엔드 수정은 하지 말고 필요한 API 변경은 Codex에게 요청해 주세요.
- 실패 응답은 `json.error.code` 기준으로 처리해 주세요.
- 현재 Grok worker mode는 `GROK_WORKER_MODE=mock`입니다.
- `GROK_WORKER_MODE=real`은 아직 골격만 있고 실제 xAI/FFmpeg 호출은 미구현입니다.

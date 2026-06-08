# Claude Code에게 보낼 메시지

Claude, Codex 백엔드 Day 1-3 작업이 진행 완료되었습니다. 이제 프론트에서 live API 연동을 시작해도 됩니다.

## 백엔드 서버
- FastAPI 서버: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- Health check: `GET http://localhost:8000/api/health`
- 공통 응답 포맷:
  - 성공: `{ "success": true, "data": ... }`
  - 실패: `{ "success": false, "error": { "code", "message", "details" } }`

## 인증 연동
- 로그인/가입 후 받은 access token을 localStorage에 저장해 주세요.
- 보호 API 호출 시 아래 헤더를 붙이면 됩니다.

## Day 2 Endpoints Codex Will Provide
- `GET /api/members`
- `PATCH /api/members/me`
- `GET /api/movies/home`
- `GET /api/movies/{movie_id}`
- `POST /api/movies`
- `PATCH /api/movies/{movie_id}`
- `DELETE /api/movies/{movie_id}`

### Members
- `GET /api/members`
- `PATCH /api/members/me`

### Media
- `POST /api/media/upload`
- `POST /api/media/batch-upload`
- `GET /api/media/library`

### Interactions
- `POST /api/movies/{movie_id}/like`
- `POST /api/movies/{movie_id}/view`
- `GET /api/movies/{movie_id}/feedbacks`
- `POST /api/movies/{movie_id}/feedbacks`
- `DELETE /api/feedbacks/{feedback_id}`
- `GET /api/tags`

## 가장 먼저 요청하는 프론트 작업
`home.html`의 mock fetch를 live API로 바꿔 주세요.

```js
const API_ENDPOINT = "http://localhost:8000/api/movies/home";

const res = await fetch(API_ENDPOINT, {
  headers: {
    Authorization: `Bearer ${localStorage.getItem("access_token")}`
  }
});

const json = await res.json();
const sections = json.data.sections;
```

## `GET /api/movies/home` 응답 형태
항상 9개 섹션을 반환합니다. 데이터가 부족한 섹션은 `movies: []`입니다.

```json
{
  "success": true,
  "data": {
    "sections": [
      {
        "key": "today",
        "title": "오늘의 상영관",
        "subtitle": "가족이 함께 많이 본 작품",
        "movies": []
      }
    ]
  }
}
```

## 에러 처리 기준
- 토큰 없음/만료/오류:
  - `TOKEN_INVALID`
  - `TOKEN_EXPIRED`
- 다른 가족 데이터 접근:
  - `NOT_YOUR_FAMILY`
- 피드백 빈 내용:
  - `EMPTY_CONTENT`

프론트에서는 실패 시 `json.error.code`를 기준으로 분기하면 됩니다.

## 참고
- 로컬 미디어 업로드는 `/uploads` 정적 경로로 서빙됩니다.
- 비디오 업로드 시 FFmpeg가 가능하면 썸네일이 자동 생성됩니다.
- S3/R2는 환경변수 기반으로 전환 가능하게 준비되어 있지만, 실제 버킷/키 값은 아직 필요합니다.

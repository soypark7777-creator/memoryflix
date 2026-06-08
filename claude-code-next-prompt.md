# Claude Code 전달 프롬프트

## Codex 추가 완료 API 메모 (Week 5 지원)

Codex가 `frontend-timing-guide.md`의 Week 5 프론트 작업을 미리 지원하기 위해 아래 API도 추가 완료했습니다.

### Player
- `GET /api/movies/{movie_id}/stream`
  - `player.html`의 `<video src="">`에 사용할 수 있습니다.
  - Range Request를 지원하므로 브라우저 seek가 가능합니다.
- `GET /api/movies/{movie_id}/resume`
  - 마지막 시청 위치를 반환합니다.
  - 응답 data: `{ movie_id, watched_seconds, completed, viewed_at }`
- `POST /api/movies/{movie_id}/view`
  - 재생 중 현재 시청 위치를 저장할 때 사용합니다.

### Feedback Timeline
- `GET /api/feedbacks/family?page=1&size=20`
  - `feedback.html` 가족 전체 피드백 타임라인에 사용합니다.
  - 각 item에는 `movie` 요약 정보와 `member` 정보가 함께 들어갑니다.

### Search
- `GET /api/movies/search?q=검색어&page=1&size=10`
  - 영화 제목, 설명, 장소, 태그를 검색합니다.
  - 가족 격리가 적용되어 현재 가족 영화만 반환합니다.

### Claude 작업 권장 순서 업데이트
1. `home.html` live API 연동 확인
2. `upload.html` UI/API 연동
3. `movie-detail.html` feedback API + related_movies 연동
4. `player.html` stream/resume/view 연동
5. `feedback.html` family timeline 연동
6. 검색 UI 추가
아래 내용을 Claude Code에 그대로 전달해 주세요.

---

## MemoryFlix Frontend Integration Prompt

너는 MemoryFlix 프로젝트의 프론트엔드/UX 담당 Claude Code야.

반드시 먼저 아래 문서를 읽고 작업해줘.

1. `C:\PROJECT\memoryflix\MemoryFlix-CLAUDE.md`
   - 프로젝트 바이브, 디자인 시스템, 사용자 감정, 페이지 방향성
2. `C:\PROJECT\memoryflix\message-to-claude.md`
   - Codex 백엔드 최신 API 상태와 연동 가능한 엔드포인트
3. `C:\PROJECT\memoryflix\sprint-plan.md`
   - 12주 로드맵과 현재 Week 2-4 진행 방향
4. `C:\PROJECT\memoryflix\shared\api-spec.md`
   - API 응답 포맷과 에러 코드의 단일 기준

## 현재 백엔드 상태

Codex가 Day 1-3 백엔드를 완료했어.

- FastAPI 서버: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- Health check: `GET http://localhost:8000/api/health`
- MySQL DB: `memoryflix_db`
- Alembic head 적용 완료
- pytest: `20 passed`

공통 응답 포맷:

```json
{
  "success": true,
  "data": {}
}
```

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "message",
    "details": {}
  }
}
```

보호 API는 항상 아래 헤더를 붙여야 해.

```js
{
  Authorization: `Bearer ${localStorage.getItem("access_token")}`
}
```

## 절대 지켜야 할 충돌 방지 규칙

- Claude는 `frontend/` 폴더만 수정해.
- `backend/`는 Codex 담당이므로 수정하지 마.
- `shared/api-spec.md`는 읽기만 하고 수정하지 마.
- 백엔드 응답 형태를 프론트에서 임의로 바꾸어 가정하지 마.
- 항상 `json.success`, `json.data`, `json.error.code` 기준으로 처리해.
- mock 데이터를 삭제하지 말고, API 실패 시 fallback으로 남겨도 좋아.
- 디자인은 `frontend/styles/design-tokens.css`를 우선 사용해.
- `landing.html`과 기존 MemoryFlix 디자인 톤을 유지해.
- 지나치게 빠른 애니메이션, Netflix 빨강, 순수 검정, 둥근 12px 초과 카드, Lorem ipsum은 피해야 해.

## 지금 Claude가 맡을 1차 작업

목표는 **백엔드 live API와 프론트 첫 통합을 안정적으로 연결**하는 것이야.

### 1. `frontend/scripts/api.js` 생성

공통 API 클라이언트를 만들어줘.

필수 기능:

- `API_BASE_URL = "http://localhost:8000/api"`
- `getAccessToken()`
- `setTokens(accessToken, refreshToken)`
- `clearTokens()`
- `apiRequest(path, options = {})`
- 보호 API 호출 시 Authorization 헤더 자동 첨부
- JSON 응답 파싱
- `success: false`면 `error.code` 기준으로 에러 객체 반환 또는 throw
- `TOKEN_INVALID`, `TOKEN_EXPIRED` 발생 시 refresh 시도 또는 로그인 화면 안내

주의:

- 응답 루트가 배열이라고 가정하지 마.
- 실제 데이터는 항상 `json.data`에서 읽어.

### 2. `frontend/scripts/auth.js` 생성

로그인 상태 관리 유틸을 만들어줘.

필수 기능:

- localStorage에 `access_token`, `refresh_token` 저장
- 현재 로그인 여부 확인
- 로그아웃 처리
- `/api/auth/me` 호출로 현재 사용자 확인
- 보호 페이지에서 토큰 없으면 로그인 페이지로 보내는 함수

### 3. `frontend/pages/home.html` live API 연동

현재 mock-data 기반이라면 `GET /api/movies/home`으로 교체해줘.

호출 예시:

```js
const res = await fetch("http://localhost:8000/api/movies/home", {
  headers: {
    Authorization: `Bearer ${localStorage.getItem("access_token")}`
  }
});

const json = await res.json();
const sections = json.data.sections;
```

응답 형태:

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

요구사항:

- 9개 섹션을 모두 렌더링해.
- 섹션의 `movies`가 빈 배열이면 빈 상태 UI를 보여줘.
- 로딩 상태를 보여줘.
- API 실패 시 에러 상태를 보여주고 mock-data fallback을 사용할 수 있게 해.
- `poster_url`이 없을 때 깨진 이미지가 보이지 않게 graceful fallback을 넣어줘.
- 모바일에서도 카드/텍스트가 겹치지 않게 해.

### 4. `signup.html` / `login.html` 준비 또는 생성

현재 파일이 없으면 `frontend/pages/signup.html`, `frontend/pages/login.html`을 만들어줘.

연동 API:

- `POST /api/families/create`
- `POST /api/families/join`
- `POST /api/auth/login`

로그인/가입 성공 시:

- `access_token`, `refresh_token` 저장
- `home.html`로 이동

폼은 두 흐름을 지원하면 좋아:

- 가족 만들기
- 초대 코드로 가족 가입

단, 지금 1차 목표는 home live API 연동이므로 로그인/가입 화면은 과하게 키우지 말고 최소 동작 가능한 수준으로 해줘.

## 2차 작업 방향

1차 통합이 안정되면 다음 순서로 진행해줘.

### Day 7: `mypage.html`

API:

- `GET /api/members`
- `PATCH /api/members/me`
- `GET /api/auth/me`

기능:

- 가족 구성원 목록
- 내 정보 수정
- 큰 글씨 모드 toggle
- 초대 코드 표시

### Day 8-10: `movie-detail.html`

API:

- `GET /api/movies/{movie_id}`
- `POST /api/movies/{movie_id}/like`
- `POST /api/movies/{movie_id}/view`
- `GET /api/movies/{movie_id}/feedbacks`
- `POST /api/movies/{movie_id}/feedbacks`
- `DELETE /api/feedbacks/{feedback_id}`

기능:

- 영화 상세
- 등장인물
- 태그
- 좋아요 토글
- 피드백 목록
- 피드백 작성
- 따뜻한 "손편지" 느낌의 피드백 UI

### Week 3: `upload.html`

API:

- `POST /api/media/upload`
- `POST /api/media/batch-upload`
- `GET /api/media/library`

기능:

- 사진/영상 업로드
- 다중 파일 선택
- 업로드 진행 상태
- 업로드 후 라이브러리 갱신

## 현재 가장 중요한 완료 기준

이번 Claude 작업의 완료 기준은 아래야.

- `home.html`이 mock이 아니라 실제 `GET /api/movies/home`으로 데이터를 받아온다.
- 토큰 없을 때 사용자에게 로그인 필요 상태를 보여준다.
- API 실패 시 화면이 깨지지 않는다.
- `scripts/api.js`, `scripts/auth.js`로 API 호출 흐름이 한 곳에 모인다.
- `frontend/` 외 폴더는 수정하지 않는다.
- 디자인 톤은 MemoryFlix의 따뜻한 가족 영화관 분위기를 유지한다.

## Claude 작업 후 보고 형식

작업이 끝나면 아래 형식으로 보고해줘.

```md
# Claude Frontend Integration Report

## 완료한 작업
- [x] ...

## 연동한 API
- ...

## 확인 방법
- ...

## Codex에게 필요한 백엔드 요청
- 없다면 "없음"

## 다음 추천 작업
- ...
```

---

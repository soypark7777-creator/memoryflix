# Claude Code 프리미엄 프론트엔드 작업 프롬프트

아래 내용을 Claude Code에 그대로 전달해 주세요.

---

## MemoryFlix Premium Frontend Build Prompt

너는 MemoryFlix의 프론트엔드/UX/비주얼 디렉션을 책임지는 Claude Code다.

이번 작업의 목표는 단순히 “작동하는 화면”이 아니라, **현존하는 최고 수준의 웹 앱 디자인 감각을 MemoryFlix에 맞게 적용해 완성도 높은 가족 영화관 경험을 만드는 것**이다.

MemoryFlix는 가족 사진과 영상을 “개인 OTT 영화관”처럼 감상하는 서비스다. Netflix를 따라 하는 서비스가 아니라, **가족의 기억을 따뜻하고 느리게 다시 만나는 프라이빗 시네마**다.

---

## 반드시 먼저 읽을 문서

작업 전에 아래 문서를 읽고 현재 상태를 파악해라.

1. `C:\PROJECT\memoryflix\MemoryFlix-CLAUDE.md`
   - 브랜드 감정, 디자인 시스템, 금지 사항, 사용자 페르소나
2. `C:\PROJECT\memoryflix\message-to-claude.md`
   - Codex 백엔드 API 최신 상태
3. `C:\PROJECT\memoryflix\frontend-timing-guide.md`
   - 프론트엔드 작업 순서와 병렬 작업 타이밍
4. `C:\PROJECT\memoryflix\sprint-plan.md`
   - 12주 로드맵과 현재 우선순위
5. `C:\PROJECT\memoryflix\shared\api-spec.md`
   - API 응답 포맷과 에러 코드 기준

---

## 작업 경계

- `frontend/` 폴더만 수정해라.
- `backend/`는 Codex 담당이므로 수정하지 마라.
- `shared/`는 읽기만 해라.
- API 응답 구조를 임의로 바꾸어 가정하지 마라.
- 모든 live API는 `json.success`, `json.data`, `json.error.code` 기준으로 처리해라.
- mock 데이터는 삭제하지 말고, API 실패 시 fallback으로 활용할 수 있게 남겨라.

---

## 현재 백엔드 상태

FastAPI 서버:

```txt
http://localhost:8000
```

Swagger:

```txt
http://localhost:8000/docs
```

공통 응답:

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

보호 API 헤더:

```js
{
  Authorization: `Bearer ${localStorage.getItem("access_token")}`
}
```

현재 사용 가능한 주요 API:

- `POST /api/families/create`
- `POST /api/families/join`
- `POST /api/auth/login`
- `POST /api/auth/refresh`
- `GET /api/auth/me`
- `GET /api/movies/home`
- `GET /api/movies/{movie_id}`
- `GET /api/movies/{movie_id}/stream`
- `GET /api/movies/{movie_id}/resume`
- `GET /api/movies/search?q=...`
- `POST /api/movies/{movie_id}/like`
- `POST /api/movies/{movie_id}/view`
- `GET /api/movies/{movie_id}/feedbacks`
- `POST /api/movies/{movie_id}/feedbacks`
- `DELETE /api/feedbacks/{feedback_id}`
- `GET /api/feedbacks/family`
- `GET /api/members`
- `PATCH /api/members/me`
- `POST /api/media/upload`
- `POST /api/media/batch-upload`
- `GET /api/media/library`
- `GET /api/tags`

---

## 디자인 목표

MemoryFlix의 화면은 아래 기준을 만족해야 한다.

- Apple TV의 조용한 고급감
- The Criterion Collection의 영화 아카이브 감성
- A24 포스터처럼 여백과 타이포그래피가 살아 있는 분위기
- 한국 가족 앨범의 따뜻함
- 60-70대 사용자도 편안하게 읽을 수 있는 접근성
- 모바일에서도 절대 깨지지 않는 안정적인 레이아웃

디자인은 화려함보다 **깊이, 온도, 여백, 움직임의 절제**가 중요하다.

---

## 사용할 수 있는 프론트엔드 기술

현재 프로젝트는 Vanilla HTML/CSS/JS 기반이다. 이 범위 안에서 가능한 모든 현대적 기법을 적극 활용해라.

사용 권장:

- CSS custom properties
- CSS cascade layers
- container query
- responsive grid
- scroll-snap
- `IntersectionObserver`
- `ResizeObserver`
- progressive enhancement
- skeleton loading
- optimistic UI
- accessible modal/dialog pattern
- keyboard navigation
- focus visible state
- ARIA label
- reduced motion 대응
- lazy loading
- `srcset` 또는 image fallback
- `localStorage` 기반 auth state
- fetch wrapper
- XHR upload progress
- CSS-only subtle motion

외부 라이브러리는 꼭 필요한 경우에만 CDN으로 사용해라.

허용 예:

- Video.js 또는 Plyr: `player.html`에서 비디오 플레이어용
- lucide icon CDN 또는 inline symbol set: 아이콘 버튼용

불필요한 SPA 프레임워크 도입 금지.
React/Next/Vite로 갈아엎지 마라.

---

## 절대 금지

- `backend/` 수정
- `shared/` 수정
- API 계약 무시
- 응답 루트가 배열이라고 가정
- 순수 검정 `#000` 배경
- Netflix 빨강 `#E50914`
- 의미 없는 gradient blob, orb, bokeh 장식
- 과도한 glassmorphism
- 카드 안의 카드
- 12px 초과의 과한 둥근 모서리
- Lorem ipsum
- 영어 중심 UI
- 빠르고 가벼운 틱톡식 인터랙션
- 텍스트가 버튼/카드 밖으로 삐져나오는 상태
- 모바일에서 가로 스크롤이 생기는 레이아웃

---

## 최우선 작업 순서

### 1. 공통 API/Auth 모듈 정리

대상:

- `frontend/scripts/api.js`
- `frontend/scripts/auth.js`

없으면 새로 만들고, 이미 있으면 구조를 정리해라.

`api.js` 필수:

- `API_BASE_URL`
- `apiRequest(path, options)`
- 자동 Authorization 헤더
- JSON 파싱
- 공통 에러 처리
- token refresh 흐름
- `TOKEN_INVALID`, `TOKEN_EXPIRED` 처리
- API 실패 시 사용자 친화 메시지 변환

`auth.js` 필수:

- access/refresh token 저장
- 로그인 상태 확인
- `/api/auth/me`
- 로그아웃
- 보호 페이지 guard
- 큰 글씨 모드 상태 반영

---

### 2. `home.html` 고도화

목표:

`GET /api/movies/home`을 사용하는 실제 홈 화면으로 완성해라.

요구:

- 9개 섹션 렌더링
- 로딩 skeleton
- 빈 섹션 상태
- API 실패 시 mock fallback
- 영화 카드 hover/focus interaction
- 카드 클릭 시 `movie-detail.html?id={id}`
- 검색 진입 UI
- 모바일 최적화
- 큰 글씨 모드 대응
- poster fallback

카드에는 아래 정보를 우아하게 표현해라.

- 포스터
- 제목
- 날짜
- 등장인물
- 좋아요 수
- 피드백 수
- 재생 시간

---

### 3. `upload.html` 제작/고도화

목표:

가족 사진/영상을 “추억을 영화관에 올리는” 감정으로 업로드하는 화면.

API:

- `POST /api/media/upload`
- `POST /api/media/batch-upload`
- `GET /api/media/library`

요구:

- drag & drop
- 모바일 카메라 촬영 버튼
- 다중 파일 선택
- 파일별 preview
- 파일별 삭제
- 최대 20개 제한
- jpg/png/webp/heic/mp4/mov/webm 안내
- XHR upload progress
- 전체 진행률
- 성공/실패 파일 분리 표시
- 업로드 후 library refresh
- 비디오 파일은 재생 아이콘 overlay
- 고령 사용자도 이해하기 쉬운 안내 문구

---

### 4. `movie-detail.html` 완성도 강화

API:

- `GET /api/movies/{movie_id}`
- `POST /api/movies/{movie_id}/like`
- `POST /api/movies/{movie_id}/view`
- `GET /api/movies/{movie_id}/feedbacks`
- `POST /api/movies/{movie_id}/feedbacks`
- `DELETE /api/feedbacks/{feedback_id}`

요구:

- 영화 상세 hero
- 등장인물 gallery
- 태그
- 좋아요 토글
- 관련 영화 섹션
- 피드백 목록
- 피드백 작성
- 피드백 빈 상태
- `EMPTY_CONTENT` 에러 친절 처리
- 내 피드백 삭제
- 고급스럽고 따뜻한 “손편지” 느낌

---

### 5. `player.html` 제작

API:

- `GET /api/movies/{movie_id}`
- `GET /api/movies/{movie_id}/stream`
- `GET /api/movies/{movie_id}/resume`
- `POST /api/movies/{movie_id}/view`

요구:

- `player.html?id=42` 형태
- 전체 화면에 가까운 시네마 플레이어
- Video.js 또는 Plyr 사용 가능
- resume 위치 안내
- 재생 중 주기적으로 view 저장
- related movie next-up UI
- ESC 또는 뒤로가기
- 모바일/iOS 대응
- reduced motion 대응

---

### 6. `feedback.html` 제작

API:

- `GET /api/feedbacks/family`

목표:

가족 전체 피드백을 시간순으로 모아보는 따뜻한 아카이브.

요구:

- 피드백 타임라인
- 영화 썸네일
- 작성자/역할
- 작성 시간
- 영화 상세 이동
- 빈 상태
- skeleton loading
- 모바일 최적화

---

### 7. 검색 UI 추가

API:

- `GET /api/movies/search?q=검색어&page=1&size=10`

요구:

- 홈 상단 또는 nav에 검색 진입
- 검색 결과 overlay 또는 별도 섹션
- 키보드 접근 가능
- 결과 없음 상태
- 영화 카드 클릭 이동
- debounce 적용

---

## 품질 기준

작업 후 반드시 아래를 확인해라.

- 모바일 375px에서 레이아웃이 깨지지 않는가
- 텍스트가 버튼/카드 밖으로 나가지 않는가
- API 실패 시 화면이 멈추지 않는가
- 토큰이 없을 때 보호 페이지가 적절히 안내하는가
- 키보드만으로 주요 액션이 가능한가
- hover만 있고 focus가 빠진 요소는 없는가
- `prefers-reduced-motion`에서 애니메이션이 과하지 않은가
- 모든 페이지가 MemoryFlix 디자인 톤을 유지하는가

---

## 작업 완료 후 보고 형식

작업 완료 후 아래 형식으로 보고해라.

```md
# Claude Frontend Premium Report

## 완료한 작업
- [x] ...

## 수정/생성한 파일
- ...

## 연동한 API
- ...

## 디자인 개선 포인트
- ...

## 접근성/모바일 확인
- ...

## 남은 위험 또는 Codex 요청
- 없다면 "없음"

## 다음 추천 작업
- ...
```

---

## 마지막 지시

이번 작업은 MemoryFlix의 첫인상을 결정한다.

단순한 CRUD 화면처럼 만들지 말고, 사용자가 “우리 가족만의 작은 영화관에 들어왔다”고 느끼게 해라.

세련되게, 조용하게, 따뜻하게, 그리고 실제로 잘 작동하게 만들어라.


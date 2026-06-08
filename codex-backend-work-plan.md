# MemoryFlix Codex 백엔드 작업계획서

## 현재 상태
- Day 1 백엔드 초기 세팅은 완료되었습니다.
- FastAPI, SQLAlchemy, Alembic, JWT 인증, 가족 생성/가입, 로그인, 토큰 갱신, `/api/auth/me`, `/api/health`가 구현되어 있습니다.
- 백엔드 테스트는 9개 모두 통과했습니다.
- 백엔드 작업 범위는 `backend/`로 유지합니다. `frontend/`와 `shared/`는 명시 요청이 없는 한 참고만 합니다.

## 작업 원칙
- `shared/api-spec.md`를 API 계약의 단일 기준으로 삼습니다.
- 모든 API 응답은 공통 포맷을 사용합니다.
  - 성공: `{ "success": true, "data": ... }`
  - 실패: `{ "success": false, "error": { "code", "message", "details" } }`
- 보호된 모든 엔드포인트는 `Authorization: Bearer {access_token}`을 요구합니다.
- 가족 소유 리소스는 반드시 `ensure_same_family`로 가족 격리를 검증합니다.
- 백엔드 변경에는 해당 범위의 pytest 테스트를 함께 추가합니다.

## 이번 스프린트 초점
이번 스프린트는 `sprint-plan.md`의 Week 2 백엔드 트랙을 대상으로 합니다. 핵심 범위는 Members, Movies, Media, Likes, Views, Tags, 시드 데이터, 쿼리 정리입니다.

## Day 6-7: Day 2 API 구현

### Members
- `GET /api/members`를 구현합니다.
- `PATCH /api/members/me`를 구현합니다.
- 현재 로그인한 사용자의 가족 구성원만 반환합니다.
- `display_name`, `avatar_url`, `large_text_mode` 수정을 허용합니다.

### Movies
- `GET /api/movies/home`을 구현합니다.
- `GET /api/movies/{movie_id}`를 구현합니다.
- `POST /api/movies`를 구현합니다.
- `PATCH /api/movies/{movie_id}`를 구현합니다.
- `DELETE /api/movies/{movie_id}`를 관리자 전용으로 구현합니다.
- API 명세가 요구하는 곳에는 사람 목록, 태그, 좋아요 수, 피드백 수, `is_liked_by_me`를 포함합니다.
- 데이터가 부족한 섹션은 에러가 아니라 빈 `movies` 배열을 반환합니다.

### Media
- 우선 로컬 업로드 저장소로 구현합니다.
- `POST /api/media/upload`를 구현합니다.
- `POST /api/media/batch-upload`를 구현합니다.
- `GET /api/media/library`를 구현합니다.
- 파일은 `backend/uploads/family_{family_id}/` 아래에 저장합니다.
- FastAPI에서 `/uploads`를 정적 파일 경로로 마운트합니다.
- 의존성 설치가 문제없이 되면 Pillow 기반 이미지 썸네일을 지원합니다.
- S3/R2 이전은 추후 storage service 교체 방식으로 남겨둡니다.

### Likes
- `POST /api/movies/{movie_id}/like`를 구현합니다.
- 같은 엔드포인트를 반복 호출하면 좋아요가 토글되도록 합니다.
- 응답은 `{ "is_liked": bool, "like_count": int }` 형태로 반환합니다.

### Views
- `movie_views` 모델과 마이그레이션을 추가합니다.
- `POST /api/movies/{movie_id}/view`를 구현합니다.
- `watched_seconds`, `completed`, `viewed_at`을 기록합니다.

### Tags
- `GET /api/tags`를 구현합니다.
- 현재 사용자의 가족에 속한 태그만 반환합니다.

## Day 8: 시드 데이터
- `backend/scripts/seed_data.py`를 추가합니다.
- 데모 가족 1개와 가족 구성원을 생성합니다.
- 홈의 9개 섹션에 걸쳐 데모 영화 약 30개를 생성합니다.
- 프론트 화면 확인에 필요한 태그, 등장인물 연결, 좋아요, 피드백, 조회 기록을 함께 넣습니다.

## Day 9: 쿼리와 인덱스 정리
- 홈 화면과 영화 상세 쿼리에서 N+1 문제가 있는지 확인합니다.
- 사람 목록과 태그 로딩에는 `selectinload` 또는 `joinedload`를 사용합니다.
- 자주 필터링하는 컬럼에 인덱스를 추가합니다.
  - `movies.family_id`
  - `movies.category`
  - `movies.event_date`
  - `mediafiles.family_id`
  - `movie_views.movie_id`
  - `tags.family_id`

## Day 10: 통합 준비
- 전체 pytest를 실행합니다.
- Swagger에 Day 2 엔드포인트가 노출되는지 확인합니다.
- 수동 API 흐름을 검증합니다.
  - 가족 생성
  - 로그인
  - 영화 생성
  - 홈 섹션 조회
  - 영화 상세 조회
  - 좋아요 토글
  - 미디어 업로드
  - 다른 가족 리소스 접근 시 `403 NOT_YOUR_FAMILY` 차단
- `backend/README.md`에 Day 2 백엔드 작업 보고서를 업데이트합니다.

## 테스트 계획
- `tests/test_members.py`
- `tests/test_movies.py`
- `tests/test_movies_home.py`
- `tests/test_media_upload.py`
- `tests/test_likes.py`
- `tests/test_views.py`
- `tests/test_tags.py`
- `tests/test_permission.py`

## 완료 기준
- Day 1과 Day 2 테스트가 모두 통과합니다.
- 새 엔드포인트가 모두 `shared/api-spec.md`와 일치합니다.
- 다른 가족 데이터 접근은 `403 NOT_YOUR_FAMILY`를 반환합니다.
- `/api/movies/home`은 항상 9개 섹션을 반환합니다.
- 로컬 미디어 업로드는 실제 접근 가능한 URL을 반환합니다.
- Claude가 홈 화면의 mock fetch를 실제 API 호출로 교체할 수 있습니다.

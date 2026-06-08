# 🤖 Codex Day 2 프롬프트 — Members / Movies / Media 엔드포인트

> **전제 조건:** Day 1 완료 (인증 + 가족 가입 + 로그인 작동)
> **이번 작업:** 콘텐츠 관련 핵심 엔드포인트 13개 구현
> **소요 시간:** 약 60-90분
> **소연의 역할:** 작업 시작 → Claude와 home.html 점검하며 대기 → 검증

---

## ✅ Day 1 완료 체크 (먼저 확인)

Day 2 시작 전 반드시 확인:

```bash
cd memoryflix/backend

# 1. 서버 실행됨?
uvicorn app.main:app --reload
# → http://localhost:8000/docs 접속 가능

# 2. 테스트 통과?
pytest -v
# → 모두 PASS

# 3. DB 마이그레이션 적용됨?
alembic current
# → head 표시
```

3개 다 ✅ 이면 진행. 하나라도 ❌ 면 Day 1 마무리부터.

---

## 🎯 프롬프트 (그대로 복사)

```
=== PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix 백엔드 Day 2: Members / Movies / Media 엔드포인트를 구현해주세요.

## 📍 컨텍스트 (필수 정독)
1. ./CLAUDE.md — 프로젝트 바이블
   - #6: DB 스키마 (movies, mediafiles, likes, feedbacks, tags 등)
   - #8: 코드 컨벤션
2. ./shared/api-spec.md — API 명세서 (Single Source of Truth)
   - #2 Members
   - #3 Movies
   - #4 Media Upload
   - #5 Likes & Feedbacks (likes만, feedbacks는 Day 3)
   - #8 View Tracking
3. ./backend/ — Day 1에 만든 백엔드 (구조 그대로 유지)

## 🛠️ 추가 필요한 패키지 (requirements.txt에 추가)
- boto3==1.34.51                     # S3/R2 업로드
- aiofiles==23.2.1                   # 비동기 파일 처리
- Pillow==10.2.0                     # 이미지 썸네일
- python-magic==0.4.27                # 파일 타입 검증
- redis==5.0.1                       # 캐시 (선택)

## 📂 작업 디렉토리
./backend/ 폴더에만 작업. frontend/, shared/ 절대 건드리지 마세요.

## 🎯 오늘 할 일 — 13개 엔드포인트 구현

### Step 1. Members 엔드포인트 (api-spec.md #2)
- GET    /api/members             → 우리 가족 구성원 목록
- PATCH  /api/members/me           → 내 정보 수정 (large_text_mode 토글 포함)

### Step 2. Movies 엔드포인트 (api-spec.md #3) ⭐ 가장 중요
- GET    /api/movies/home          → 9개 섹션 데이터 (홈 페이지 전용)
- GET    /api/movies/{movie_id}    → 영화 상세
- POST   /api/movies                → 영화 수동 등록
- PATCH  /api/movies/{movie_id}    → 영화 수정
- DELETE /api/movies/{movie_id}    → 영화 삭제 (관리자만)

### Step 3. Media Upload 엔드포인트 (api-spec.md #4)
- POST   /api/media/upload          → 단일 파일
- POST   /api/media/batch-upload    → 다중 파일 (max 20)
- GET    /api/media/library         → 가족 미디어 라이브러리

### Step 4. Likes (api-spec.md #5)
- POST   /api/movies/{movie_id}/like → 좋아요 토글

### Step 5. View Tracking (api-spec.md #8)
- POST   /api/movies/{movie_id}/view → 시청 기록

### Step 6. Tags (api-spec.md #7)
- GET    /api/tags                  → 가족 태그 목록

## 🔥 핵심 구현 디테일

### A. 가족 격리 (Multi-tenancy) — 매우 중요
모든 엔드포인트에서 다음을 검증:
- 요청자(current_member.family_id)와 리소스(movie.family_id)가 일치하는지
- 다르면 즉시 403 NOT_YOUR_FAMILY 에러

app/services/permission_service.py에 헬퍼 함수:

```python
def ensure_same_family(member: Member, resource_family_id: int):
    if member.family_id != resource_family_id:
        raise NotYourFamilyError()
```

모든 라우터에서 이 함수를 호출.

### B. GET /api/movies/home — 9개 섹션 로직

api-spec.md #3 응답 형식 100% 일치. 각 섹션의 movies 채우는 로직:

```python
SECTIONS = [
    ("today", "오늘의 상영작", "가족이 가장 많이 본 작품",
     query_today),
    ("by_season", "시즌별 보기", "사계절의 우리집",
     query_by_season),
    ("memory_lane", "추억 영화관", "1년 전 오늘, 우리는...",
     query_memory_lane),
    ("siblings", "자매 이야기", None,
     query_siblings),
    ("documentary", "가족 다큐", "긴 호흡으로 담은 우리집 이야기",
     query_documentary),
    ("laughter", "웃음 폭발관", "보면 절로 미소 짓는 순간들",
     query_laughter),
    ("photo_gallery", "가족 사진관", "정지된 순간들의 갤러리",
     query_photo_gallery),
    ("travel", "여행 영화관", "함께 걸었던 길들",
     query_travel),
    ("school", "학교 이야기", "성장의 발자취",
     query_school),
]
```

각 section 쿼리 로직:
- today: 최근 7일 view_count 상위 8개
- by_season: 현재 계절 + 작년/재작년 같은 계절 8개
- memory_lane: 1년 전 오늘 ±7일 영화 6개
- siblings: people에 형제/자매가 2명 이상인 영화
- documentary: category='documentary'
- laughter: category='laughter'
- photo_gallery: duration_sec=0 (사진)
- travel: category='travel'
- school: category='school'

데이터 부족 시 빈 배열 반환 (에러 X).

성능 고려:
- N+1 쿼리 방지: SQLAlchemy `joinedload(Movie.people, Movie.tags)` 사용
- 한 번의 호출로 9개 섹션 다 응답
- 각 MovieSummary에 `is_liked_by_me` 포함 (현재 사용자 기준)

### C. 미디어 업로드 — 로컬 우선, S3 추후

Day 2에서는 **로컬 디스크 저장**으로 시작:
- 저장 경로: ./backend/uploads/family_{family_id}/{uuid}_{filename}
- 정적 파일 서빙: FastAPI StaticFiles 미들웨어
- URL 형식: http://localhost:8000/uploads/family_1/abc123_photo.jpg

S3 마이그레이션은 Day 5에서. 지금은 storage_service.py에 추상화만:

```python
class StorageService:
    async def upload(self, file: UploadFile, family_id: int) -> dict:
        # 로컬 저장 구현
        ...

    async def delete(self, url: str) -> bool:
        ...

# 추후 S3StorageService로 교체 가능
```

파일 검증:
- 이미지: jpg, jpeg, png, webp, heic (max 20MB)
- 영상: mp4, mov, webm (max 500MB)
- python-magic으로 실제 MIME 타입 확인 (확장자 위조 방지)

이미지 썸네일 (Pillow):
- 원본 + 썸네일(width=400) 둘 다 저장
- 영상: Day 2에선 placeholder 썸네일 사용 (FFmpeg 통합은 Day 3)

### D. 시청 기록

POST /api/movies/{movie_id}/view 호출 시:
- movie_views 테이블에 INSERT (없으면 모델 추가)
- 같은 유저+영화 7일 내 재호출 시 → UPDATE만 (중복 INSERT 방지)

새 모델 필요:
```python
class MovieView(Base):
    __tablename__ = "movie_views"
    id = Column(BigInteger, primary_key=True)
    movie_id = Column(BigInteger, ForeignKey("movies.id"))
    member_id = Column(BigInteger, ForeignKey("members.id"))
    watched_seconds = Column(Integer, default=0)
    completed = Column(Boolean, default=False)
    viewed_at = Column(DateTime, default=datetime.utcnow)
```

새 Alembic 마이그레이션 추가.

### E. 좋아요 토글 로직

POST /api/movies/{movie_id}/like:
- 이미 좋아요 있으면 → DELETE
- 없으면 → INSERT
- 응답에 `is_liked`, `like_count` 둘 다 반환

## 📋 새로 추가할 파일

### Models
- app/models/movie_view.py (NEW)
- app/models/movie.py (수정 - 관계 추가)
- app/models/like.py (확인)
- app/models/mediafile.py (확인)

### Schemas
- app/schemas/movie.py — MovieSummary, MovieDetail, MovieCreate, MovieUpdate
- app/schemas/member.py — MemberSummary, MemberUpdate
- app/schemas/mediafile.py — MediaFileOut, BatchUploadResult
- app/schemas/home.py — HomeSection, HomeResponse

### Routers
- app/routers/members.py (NEW)
- app/routers/movies.py (NEW)
- app/routers/media.py (NEW)
- app/routers/likes.py (NEW)
- app/routers/views.py (NEW)
- app/routers/tags.py (NEW)

### Services
- app/services/storage_service.py (NEW) — 파일 저장 추상화
- app/services/home_service.py (NEW) — 9개 섹션 쿼리 로직
- app/services/movie_service.py (NEW)
- app/services/permission_service.py (확장)

### Utils
- app/utils/file_validator.py (NEW) — MIME 타입 검증
- app/utils/thumbnail.py (NEW) — Pillow 썸네일 생성

### Tests
- tests/test_members.py
- tests/test_movies.py
- tests/test_movies_home.py — 9개 섹션 응답 검증
- tests/test_media_upload.py
- tests/test_likes.py
- tests/test_permission.py — 가족 격리 검증

## 🚨 절대 룰

1. **api-spec.md 100% 준수** — 응답 형식, 상태 코드, 에러 코드명
2. **가족 격리 모든 엔드포인트 적용** — permission_service.ensure_same_family() 호출
3. **N+1 쿼리 방지** — joinedload, selectinload 적극 활용
4. **타입 힌트 + Pydantic 검증** 필수
5. **frontend/, shared/ 절대 수정 금지**
6. **Day 1에 만든 구조 유지** — 폴더 구조, 응답 형식 등

## 📊 완료 기준

다음이 모두 성공해야 완료:

# 1. 테스트 통과
cd backend && pytest -v
# → 모든 테스트 PASS (Day 1 + Day 2)

# 2. 9개 섹션 응답 확인
# Swagger UI에서:
# - POST /api/families/create로 가족 + JWT 생성
# - POST /api/movies로 영화 5개 정도 등록 (각기 다른 category)
# - GET /api/movies/home 호출
# → 9개 섹션 모두 응답 (movies는 비어있어도 OK)

# 3. 파일 업로드 확인
curl -X POST http://localhost:8000/api/media/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test.jpg"
# → 201, url + thumbnail_url 반환
# → backend/uploads/ 폴더에 실제 파일 생성

# 4. 가족 격리 확인
# - 가족 A로 영화 생성
# - 가족 B 토큰으로 그 영화 조회
# → 403 NOT_YOUR_FAMILY

# 5. 좋아요 토글
# - POST /api/movies/1/like → is_liked: true, like_count: 1
# - POST /api/movies/1/like → is_liked: false, like_count: 0

# 6. 시드 데이터 스크립트 (보너스)
# scripts/seed_data.py 만들기 — 김씨네 가족 + 30개 영화 더미 생성

## 📝 작업 보고서

작업 완료 후 backend/README.md 업데이트:

# Backend Day 2 Report

## 완료된 항목
- [x] Members 2개 엔드포인트
- [x] Movies 5개 엔드포인트
- [x] Media Upload 3개 엔드포인트
- [x] Likes 토글
- [x] View Tracking
- [x] Tags 조회
- [x] 가족 격리 모든 엔드포인트 적용
- [x] 시드 스크립트 (선택)
- [x] pytest N개 (모두 PASS)

## 알려진 이슈
- (있으면)

## 다음 단계 (Day 3)
- [ ] Feedbacks 엔드포인트
- [ ] FFmpeg 영상 썸네일
- [ ] 추후: S3/R2 마이그레이션

=== PROMPT END ===
```

---

## 🔍 Codex 작업 후 검증 가이드

### 1. 시드 데이터 만들기 (5분)

Codex가 `scripts/seed_data.py`를 만들어줬다면:
```bash
cd memoryflix/backend
python scripts/seed_data.py
```

없으면 Swagger UI로 직접:
1. `POST /api/families/create` — 가족 생성
2. `POST /api/movies` — 영화 5-10개 등록 (각기 다른 category)
3. `POST /api/media/upload` — 사진 몇 개 업로드

### 2. 핵심 검증 — Frontend home.html과 연결 (10분)

이게 진짜 중요해! 백엔드와 프론트를 연결해보는 거야.

**a. CORS 확인**
```bash
# backend/app/main.py에서 CORS_ORIGINS에 추가되어 있는지
# "http://localhost:5500" (Live Server)
# "http://localhost:3000" (Next.js 추후)
```

**b. home.html의 fetch URL 변경**
```javascript
// 변경 전
const API_ENDPOINT = '../mock-data/movies.json';

// 변경 후
const API_ENDPOINT = 'http://localhost:8000/api/movies/home';

// 인증 헤더 추가
const res = await fetch(API_ENDPOINT, {
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`
  }
});
```

**c. 실제 작동 확인**
- 백엔드 서버 실행: `uvicorn app.main:app --reload`
- 프론트 서버 실행: 다른 터미널에서 `python -m http.server 5500`
- 브라우저: http://localhost:5500/pages/home.html
- ✅ 9개 섹션이 실제 백엔드 데이터로 채워지면 통합 성공!

### 3. 가족 격리 테스트 (5분)

가장 중요한 보안 검증:
1. 가족 A 만들고 영화 1개 등록 (movie_id=1)
2. 가족 B 만들고 토큰 받기
3. 가족 B 토큰으로 `GET /api/movies/1` 호출
4. → **반드시 403 NOT_YOUR_FAMILY 응답**

이게 200 응답으로 오면 보안 구멍! Codex에게 수정 요청.

---

## 🚨 자주 발생하는 문제 + 해결

### 문제 1. CORS 에러
브라우저 콘솔에 `Access-Control-Allow-Origin` 에러:
```python
# backend/app/main.py 확인
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 문제 2. 파일 업로드 시 413 에러
nginx/uvicorn 제한:
```bash
uvicorn app.main:app --reload --limit-max-requests 1000 --timeout-keep-alive 60
```

### 문제 3. home.html에 데이터 안 보임
1. 백엔드 로그 확인 — 요청이 들어왔나?
2. 브라우저 Network 탭 — 응답 형식이 api-spec.md와 일치하나?
3. JWT 토큰이 만료되지 않았나? (`/api/auth/me` 호출해서 확인)

### 문제 4. N+1 쿼리로 느림
home.html 응답이 5초 넘으면 N+1 쿼리:
```python
# 잘못된 예
movies = db.query(Movie).all()
for m in movies:
    print(m.people)  # 매번 추가 쿼리!

# 올바른 예
movies = db.query(Movie).options(
    joinedload(Movie.people),
    joinedload(Movie.tags)
).all()
```

---

다음 페이지를 위해 — **이제 진짜 작업 계획서 만들러 가자!** 🚀

# 🤖 Codex 첫날 프롬프트 — MemoryFlix 백엔드 초기 셋업

> **사용법:** 아래 `=== PROMPT START ===` 부터 `=== PROMPT END ===` 까지 통째로 복사해서 Codex에게 붙여넣어.
> Codex가 자동으로 폴더 만들고, 코드 작성하고, 테스트까지 돌려.
>
> **소요 시간:** 약 30-45분 (Codex가 작업하는 시간)
> **소연의 역할:** Codex가 중간에 질문하면 답하기, 끝나면 검증

---

## 📋 시작 전 체크리스트

소연이 먼저 준비할 것:

- [ ] MySQL 8.0+ 로컬에 설치되어 있음 (`mysql --version` 확인)
- [ ] Python 3.11+ 설치 (`python --version` 확인)
- [ ] `memoryflix/` 폴더가 이미 생성되어 있음
- [ ] `memoryflix/CLAUDE.md` 파일이 있음
- [ ] `memoryflix/shared/api-spec.md` 파일이 있음
- [ ] VS Code에서 Codex 확장 활성화

---

## 🎯 프롬프트 (그대로 복사)

```
=== PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix 프로젝트의 백엔드를 처음부터 셋업해주세요.

## 📍 컨텍스트 파일 (반드시 먼저 읽기)
1. ./CLAUDE.md — 프로젝트 바이블
   - #3: 기술 스택
   - #6: DB 스키마 (이대로 SQL 만들기)
   - #7: API Contract (참고용)
   - #8: 코드 컨벤션
   - #9: 자주 빠지는 함정
2. ./shared/api-spec.md — API 명세서 (Single Source of Truth)
   - 모든 엔드포인트는 이 명세를 100% 따라야 함
   - 응답 형식 (success/data/error 구조) 엄수
   - HTTP 상태 코드 정확히 일치
   - 에러 코드명 정확히 일치

## 🛠️ 기술 스택 (변경 금지)
- Python 3.11+
- FastAPI 0.110+
- SQLAlchemy 2.0+ (ORM)
- Pydantic v2 (스키마)
- MySQL 8.0+ (DB명: memoryflix_db)
- Alembic (마이그레이션)
- python-jose (JWT)
- passlib + bcrypt (비밀번호 해싱)
- python-multipart (파일 업로드)
- pytest + httpx (테스트)

## 📂 작업 디렉토리
./backend/ 폴더에 작업하세요. 다른 폴더 (frontend/, shared/) 절대 건드리지 마세요.

## ✅ 오늘 할 일 (Day 1) — 4단계로 나눔

### Step 1. 프로젝트 구조 생성
다음 구조 그대로 만드세요:

backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 진입점
│   ├── config.py            # 환경변수 (Pydantic Settings)
│   ├── database.py          # SQLAlchemy 엔진/세션
│   ├── dependencies.py      # 공통 의존성 (get_db, get_current_user)
│   ├── exceptions.py        # 커스텀 예외 + 에러 핸들러
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py          # SQLAlchemy Base
│   │   ├── family.py
│   │   ├── member.py
│   │   ├── movie.py
│   │   ├── mediafile.py
│   │   ├── feedback.py
│   │   ├── like.py
│   │   ├── tag.py
│   │   └── grok_job.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py         # 공통 응답 스키마 (SuccessResponse, ErrorResponse)
│   │   ├── auth.py
│   │   ├── family.py
│   │   ├── member.py
│   │   ├── movie.py
│   │   ├── mediafile.py
│   │   └── feedback.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py           # /api/auth/*
│   │   ├── families.py       # /api/families/*
│   │   ├── members.py        # /api/members/*
│   │   ├── movies.py         # /api/movies/*
│   │   ├── media.py          # /api/media/*
│   │   ├── feedbacks.py      # /api/movies/{id}/feedbacks/*
│   │   └── likes.py          # /api/movies/{id}/like
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py   # JWT 생성/검증, 비밀번호 해싱
│   │   ├── family_service.py # 초대 코드 생성
│   │   └── permission_service.py  # 가족 격리 검증
│   └── utils/
│       └── invite_code.py    # 초대 코드 생성기 (예: KIM-2026-A7B3)
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # pytest fixtures
│   ├── test_auth.py
│   ├── test_families.py
│   └── test_health.py
├── .env.example
├── alembic.ini
├── requirements.txt
├── pytest.ini
└── README.md

### Step 2. 핵심 파일 작성

#### 2-1. requirements.txt
다음 패키지를 정확한 버전으로 명시:
- fastapi==0.110.0
- uvicorn[standard]==0.27.1
- sqlalchemy==2.0.27
- alembic==1.13.1
- pymysql==1.1.0
- cryptography==42.0.5
- pydantic==2.6.3
- pydantic-settings==2.2.1
- python-jose[cryptography]==3.3.0
- passlib[bcrypt]==1.7.4
- python-multipart==0.0.9
- pytest==8.0.2
- pytest-asyncio==0.23.5
- httpx==0.27.0

#### 2-2. .env.example
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/memoryflix_db
JWT_SECRET=change-me-to-random-32-char-string
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=30
CORS_ORIGINS=http://localhost:3000,http://localhost:5500
ENVIRONMENT=development

#### 2-3. app/config.py
Pydantic Settings로 환경변수 로드. 모든 설정 타입 힌트 필수.

#### 2-4. app/database.py
SQLAlchemy 엔진 + SessionLocal + Base + get_db() 의존성.

#### 2-5. app/exceptions.py
api-spec.md #9의 모든 에러 코드를 커스텀 예외 클래스로 정의.
FastAPI exception handler로 통일된 응답 형식 반환.

예시:
class MovieNotFoundError(HTTPException):
    def __init__(self, movie_id: int):
        super().__init__(
            status_code=404,
            detail={
                "code": "MOVIE_NOT_FOUND",
                "message": "영화를 찾을 수 없습니다",
                "details": {"movie_id": movie_id}
            }
        )

#### 2-6. app/schemas/common.py
모든 응답이 따라야 하는 공통 형식:

class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict | None = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail

#### 2-7. app/models/* 전부
CLAUDE.md #6의 SQL 스키마 그대로 SQLAlchemy 모델로 변환.
모든 모델은 created_at 자동 갱신.
관계(relationship) 명시 (예: Member.family, Movie.people).

#### 2-8. app/main.py
FastAPI 앱 + CORS 미들웨어 + 모든 라우터 등록 + 헬스체크 엔드포인트.

GET /api/health → {"status": "ok", "version": "1.0"}

### Step 3. 인증 + 가족 가입 엔드포인트 구현 (Day 1 핵심)

api-spec.md의 다음 엔드포인트만 먼저 구현:
- POST /api/families/create
- POST /api/families/join
- POST /api/auth/login
- POST /api/auth/refresh
- GET  /api/auth/me

요구사항:
- JWT 토큰 발급/검증
- bcrypt 비밀번호 해싱
- 초대 코드 생성 (예: KIM-2026-A7B3 — 가족이름-년도-랜덤4자)
- birth_year < 1960 시 large_text_mode=True 자동 설정
- 응답 형식 api-spec.md와 100% 일치

### Step 4. Alembic 마이그레이션 + 테스트

#### 4-1. Alembic 초기화 + 첫 마이그레이션
- alembic init alembic
- env.py에서 settings.DATABASE_URL 사용하도록 설정
- 모든 모델 import
- alembic revision --autogenerate -m "initial schema"
- alembic upgrade head

#### 4-2. tests/conftest.py
pytest fixtures:
- test_db (인메모리 SQLite 또는 별도 테스트 DB)
- client (TestClient)
- auth_headers (테스트용 JWT)

#### 4-3. tests/test_auth.py 최소 케이스
- test_create_family_success
- test_create_family_email_duplicate
- test_login_success
- test_login_invalid_credentials
- test_get_me_with_token
- test_get_me_without_token

#### 4-4. tests/test_health.py
- test_health_endpoint

## 🚨 절대 룰

1. **api-spec.md 100% 준수** — 응답 형식, 상태 코드, 에러 코드명 정확히
2. **타입 힌트 필수** — 모든 함수 매개변수와 반환값
3. **Pydantic 스키마로 검증** — 직접 dict 반환 금지
4. **frontend/, shared/ 절대 수정 금지**
5. **에러 처리** — try/except로 다 감싸지 말고, 커스텀 예외 던지고 핸들러로 처리
6. **가족 격리** — 한 가족이 다른 가족 데이터 못 보게 (permission_service 활용)
7. **테스트 통과** — pytest 실행 시 모두 녹색

## 📊 완료 기준 (Day 1 끝났는지 체크)

다음 명령어가 모두 성공해야 함:

# 1. 의존성 설치
pip install -r backend/requirements.txt

# 2. DB 마이그레이션
cd backend && alembic upgrade head

# 3. 서버 실행
uvicorn app.main:app --reload

# 4. 헬스체크
curl http://localhost:8000/api/health
# → {"status": "ok", "version": "1.0"}

# 5. Swagger UI 접속
http://localhost:8000/docs
# → /api/families/create, /api/families/join, /api/auth/* 표시됨

# 6. 테스트 실행
cd backend && pytest -v
# → 모든 테스트 PASS

# 7. 가족 생성 통합 테스트
curl -X POST http://localhost:8000/api/families/create \
  -H "Content-Type: application/json" \
  -d '{"family_name":"테스트가족","admin_email":"test@test.com","admin_password":"password123!","admin_display_name":"소연","admin_role":"딸"}'
# → 201, JWT 토큰 + 초대 코드 반환

## 📝 보고서

작업 완료 후 backend/README.md에 다음 작성:

# Backend Setup Report

## 완료된 항목
- [x] 프로젝트 구조 생성
- [x] FastAPI + SQLAlchemy + Alembic 셋업
- [x] DB 마이그레이션 v1
- [x] 인증/가족 엔드포인트 5개
- [x] pytest 테스트 N개 (모두 PASS)

## 다음 단계 (Day 2)
- [ ] /api/movies/home 구현
- [ ] /api/members 구현
- [ ] 미디어 업로드 셋업

## 알려진 이슈
- (있으면 적기)

=== PROMPT END ===
```

---

## 🔍 Codex 작업 후 소연이 검증할 것

### 1. 폴더 구조 확인 (1분)
```bash
cd memoryflix/backend
tree -L 2  # macOS는 'brew install tree'
```

위 프롬프트의 구조와 일치하는지 확인.

### 2. 서버 실행 테스트 (3분)
```bash
cd memoryflix/backend
pip install -r requirements.txt
cp .env.example .env
# .env 파일에서 DATABASE_URL의 password 부분 너의 MySQL 비번으로 수정

# DB 생성 (MySQL에 접속해서)
mysql -u root -p
CREATE DATABASE memoryflix_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;

# 마이그레이션
alembic upgrade head

# 서버 실행
uvicorn app.main:app --reload
```

브라우저에서 http://localhost:8000/docs 열어서 Swagger UI 보이면 성공!

### 3. 인증 흐름 테스트 (5분)

Swagger UI에서:

**a. 가족 생성 테스트**
- `POST /api/families/create` → "Try it out"
- 다음 JSON 입력:
```json
{
  "family_name": "김씨네 가족",
  "admin_email": "soyeon@test.com",
  "admin_password": "test1234!",
  "admin_display_name": "소연",
  "admin_role": "딸"
}
```
- "Execute" 클릭
- ✅ 201 응답 + `access_token` + `invite_code` 반환되면 성공

**b. 로그인 테스트**
- `POST /api/auth/login`
- 같은 이메일/비번으로 → 200 응답

**c. 인증 필요한 엔드포인트 테스트**
- 우측 상단 "Authorize" 클릭 → access_token 입력
- `GET /api/auth/me` → 200 응답 + 내 정보 반환

### 4. 테스트 코드 통과 확인 (2분)
```bash
cd memoryflix/backend
pytest -v
```

모두 녹색 ✅ 이면 Day 1 완료!

---

## 🚨 Codex가 막혔을 때 대처법

### 증상 1. "MySQL 연결 실패"
```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (1045, "Access denied")
```
**해결:** `.env`의 DATABASE_URL 비밀번호 확인. 또는:
```bash
mysql -u root -p
ALTER USER 'root'@'localhost' IDENTIFIED BY '새비번';
```

### 증상 2. "Alembic이 모델을 못 찾음"
**해결:** `alembic/env.py`에서 모든 모델 import 추가했는지 확인.
```python
from app.models import family, member, movie, mediafile, feedback, like, tag, grok_job
```

### 증상 3. "JWT 토큰 검증 실패"
**해결:** `.env`의 `JWT_SECRET`이 32자 이상 랜덤 문자열인지 확인.
```bash
# 랜덤 시크릿 생성
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 증상 4. "테스트가 한국어 인코딩 깨짐"
**해결:** `pytest.ini`에 추가:
```ini
[pytest]
addopts = -v --tb=short
```
그리고 MySQL DB가 utf8mb4로 생성되었는지 확인.

---

## 📈 Day 2 미리보기

Day 1이 성공하면 Day 2에 다음 프롬프트를 줄 거야:

> "api-spec.md의 #2 Members + #3 Movies #4 Media 엔드포인트 구현해줘.
> Day 1의 구조 그대로 유지. 가족 격리 로직(permission_service) 모든 엔드포인트에 적용."

이런 식으로 점진적으로 확장.

---

## 💡 소연을 위한 마지막 팁

### 1. Codex 작업 중에는 다른 거 해도 돼
Codex가 30-45분 걸리니까 그동안 너는 Claude(나)랑 프론트엔드(home.html) 만들면 효율적.

### 2. Codex가 질문하면 답해줘
"DATABASE_URL의 비밀번호는 무엇인가요?" 같은 질문이 올 수 있어. 솔직하게 답해.

### 3. 막히면 에러 메시지를 Claude에게
Codex가 오류 메시지 뱉으면, 그걸 그대로 나에게 보여줘. 내가 분석해서 해결 방법 알려줄게.

### 4. Day 1이 가장 어려워
처음 셋업이 제일 험난해. 한 번 끝나면 Day 2부터는 훨씬 빨라.

---

준비됐으면 위 프롬프트 복사해서 Codex에게 던져줘!
완료되면 결과 알려줘, 다음 단계로 넘어갈 수 있게. 🚀

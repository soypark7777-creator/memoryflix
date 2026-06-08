# 🎬 MemoryFlix — 프로젝트 바이블 (CLAUDE.md)

> 이 문서는 Claude(나)가 MemoryFlix 프로젝트를 도울 때 매번 자동으로 읽는 "프로젝트 헌법"이야.
> 새 페이지/기능을 만들 때 이 문서의 규칙을 무조건 따른다.

---

## 📌 0. PROJECT IDENTITY

**프로젝트명:** MemoryFlix (메모리플릭스)
**한 줄 정의:** 가족의 사진과 영상이 한 편의 영화가 되는 프라이빗 OTT 시네마
**개발자:** 소연 (Solo dev)
**상태:** Active Development — 디자인 단계
**Repository:** (GitHub URL 입력)
**현재 마일스톤:** 7개 페이지 디자인 + 백엔드 MVP

---

## 🎯 1. WHO — 사용자 페르소나

### 메인 타겟
**한국 다세대 가족** (3대가 함께 쓰는 가족)
- **30-50대 부모** (운영자, 콘텐츠 업로더)
- **60-70대 조부모** (시청자, 따뜻한 피드백 작성자)
- **10-20대 자녀** (열심히 영상 찍어 올리는 사람)

### 디지털 능숙도
- **할머니/할아버지도 쓸 수 있어야 함** (큰 글씨 모드 필수)
- 부모는 일반 OTT 수준 사용 가능
- 자녀는 인스타/유튜브 네이티브

### 사용자가 느껴야 할 감정
1. **첫 진입:** "와 우리 가족이 영화 같다" (자부심)
2. **시청:** "이 순간을 다시 보네" (그리움 + 따뜻함)
3. **피드백 남길 때:** "할머니가 보실 거니까 진심으로" (정성)
4. **추천 받을 때:** "맞아 작년 이맘때..." (회상)

### 차별점 (Netflix와의 결정적 차이)
- Netflix: 낯선 콘텐츠 발견 → 차가운 효율
- **MemoryFlix: 사랑하는 사람을 다시 만남 → 따뜻한 정서**

---

## 💎 2. WHY — 핵심 가치 (이거 어기면 안 됨)

> **"기억은 흩어지는 사진이 아니라, 함께 본 한 편의 영화로 마음에 남는다."**

### 3가지 절대 원칙
1. **따뜻함 > 화려함** — 시네마틱하되 차갑지 않게
2. **가족 > 알고리즘** — AI 추천보다 가족이 직접 큐레이션
3. **느림 > 빠름** — Netflix는 다음 콘텐츠로 빨리 넘기지만, MemoryFlix는 머무르게 함

---

## 🛠️ 3. 기술 스택

### Frontend
- **Vanilla HTML/CSS/JS** (현재 단계)
- **추후 마이그레이션:** Next.js 14 + TypeScript (movie-detail의 인터랙션이 복잡해지면)
- **비디오 플레이어:** Video.js 또는 Plyr
- **애니메이션:** CSS-only (모션 라이브러리 미사용)

### Backend
- **Python 3.11+**
- **FastAPI** (REST API)
- **MySQL** (DB명: `memoryflix_db`)
- **SQLAlchemy** (ORM)
- **Pydantic v2**
- **Celery + Redis** (Grok 영상 생성 비동기 큐)

### 미디어 처리
- **FFmpeg** (영상 트랜스코딩)
- **Pillow** (이미지 썸네일)
- **AWS S3 또는 Cloudflare R2** (미디어 스토리지)

### AI
- **Grok API** (가족 영상 자동 편집/스토리텔링)
- **추후:** 얼굴 인식 (가족 자동 태깅)

### 인증
- **이메일 + 가족 초대 코드** (소셜 로그인 미사용 — 프라이버시)
- **JWT 토큰**

---

## 🎨 4. DESIGN SYSTEM — MemoryFlix 시각 헌법

### 컨셉 한 줄
**"노을빛이 새어드는 작은 영화관"**

### Color Tokens
```css
:root {
  /* 배경 — 따뜻한 검정 (영화관 어둠) */
  --bg-deep: #0A0705;        /* Netflix #141414보다 갈색 톤 */
  --bg-elevated: #14100C;
  --bg-mist: #1F1813;

  /* 액센트 — 노을빛 팔레트 */
  --accent-wine: #B91C3C;        /* 와인레드 (메인) */
  --accent-wine-glow: #E63960;
  --accent-violet: #6B46C1;      /* 바이올렛 (추억) */
  --accent-gold: #D4A574;        /* 노을빛 골드 */
  --accent-gold-bright: #F2C879;

  /* 텍스트 */
  --text-primary: #F5E9D8;       /* 따뜻한 화이트 */
  --text-secondary: #BFAE9A;
  --text-muted: #6B5D4F;
  --text-whisper: #3D342B;
}
```

### Typography
```css
/* 한글 — 시네마틱 차별화 무기 */
--font-display-kr: 'Noto Serif KR', serif;     /* 200/300 weight */
--font-batang: 'Gowun Batang', serif;          /* 본문 감성 */
--font-body: 'Pretendard', sans-serif;          /* 일반 본문 */

/* 영문 — 시네마틱 세리프 */
--font-display-en: 'Cormorant Garamond', serif; /* 300/400 italic */

/* 사이즈 */
--text-hero-en: clamp(64px, 11vw, 156px);
--text-hero-kr: clamp(20px, 2.4vw, 34px);  /* 글자 간격 0.5em으로 호흡 */
--text-h1: clamp(36px, 5vw, 64px);
--text-h2: clamp(24px, 3vw, 40px);
--text-body: 16px;
--text-small: 13px;
```

### Motion
```css
--ease-cinema: cubic-bezier(0.16, 1, 0.3, 1);   /* 영화 같은 부드러움 */
--ease-velvet: cubic-bezier(0.65, 0, 0.35, 1);  /* 벨벳 커튼 */

/* 페이드 인 시간: 1.2-2초 (느리게) */
/* 호버 전환: 400-600ms */
```

### 비주얼 룰 (절대 룰)

**✅ 해야 할 것**
- 한글 타이포그래피를 영문보다 더 크고 아름답게 (핵심 차별화)
- 글자 간격(letter-spacing) 적극 사용 — 한글은 0.3-0.5em
- 필름 그레인 오버레이 (전역)
- Vignette (가장자리 어둠)
- 16mm 필름 가장자리 그림자
- 세로 한글 타이포그래피 (포스터 액센트)
- 느린 애니메이션 (1.2-2초)
- 카드는 약간의 둥근 모서리 (4-8px)

**❌ 하지 말 것**
- 차가운 검정(#000) 사용 금지 — 무조건 따뜻한 검정 #0A0705
- Netflix 빨강 (#E50914) 사용 금지 — 와인레드만
- 둥근 모서리 12px 초과 금지 (시네마는 직선적)
- Inter, Roboto 등 흔한 폰트 금지
- 이모지 금지 (커스텀 SVG 또는 ◈ ◇ 같은 활자 기호)
- 빠른 애니메이션 금지 (300ms 미만 금지)
- 강렬한 그림자 금지 (부드러운 글로우만)
- "Lorem ipsum" 금지 — 진짜 한국어 가족 이름/지명

### 레퍼런스
- **Apple TV** (시네마틱 메뉴, 절제된 럭셔리)
- **A24 영화 포스터** (감성 + 타이포그래피)
- **The Criterion Collection** (영화 큐레이션 미학)
- **Studio Ghibli 컬러 팔레트** (따뜻한 감성)
- **한국 영화 포스터** (한글 세리프 + 세로 타이포)

---

## 🗂️ 5. 페이지 구조 & 진행 상황

| 페이지 | 파일 | 상태 | 핵심 기능 |
|---|---|---|---|
| 랜딩 | `landing.html` | ✅ 완료 (2026-04-30) | 풀스크린 비디오, 한글 시네마 타이포 |
| 홈 | `home.html` | ⬜ 미작업 | 9개 섹션 가로 캐러셀 |
| 업로드 | `upload.html` | ⬜ 미작업 | 사진/영상 업로드, Grok 영상 생성 트리거 |
| 영화 상세 | `movie-detail.html` | ⬜ 미작업 | 히어로 + 피드백 (핵심 차별화) |
| 플레이어 | `player.html` | ⬜ 미작업 | 풀스크린 비디오 재생 |
| 피드백 | `feedback.html` | ⬜ 미작업 | 가족 피드백 모아보기 |
| 마이페이지 | `mypage.html` | ⬜ 미작업 | 가족 관리, 업로드 이력 |

### Home 페이지 9개 섹션 (필수)
1. 오늘의 상영작
2. 시즌별 보기 (봄/여름/가을/겨울)
3. 추억 영화관 (오스트리아 비엔나 2021-2025년,  오늘)
4. 자매 이야기 / 형제 이야기
5. 가족 다큐 (긴 영상)
6. 웃음 폭발관 (재미있는 클립)
7. 가족 사진관 (정적 사진 갤러리)
8. 여행 영화관
9. 즐거운 추억 (자녀 성장 기록)

---

## 🗄️ 6. Database Schema (MySQL — `memoryflix_db`)

```sql
-- 가족 (Tenant)
CREATE TABLE families (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  family_name VARCHAR(100) NOT NULL,
  invite_code VARCHAR(20) UNIQUE NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 가족 구성원
CREATE TABLE members (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  family_id BIGINT NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  display_name VARCHAR(50) NOT NULL,    -- "엄마", "할머니", "소연"
  role VARCHAR(30),                       -- 어머니/할머니/딸/아들...
  birth_year INT,
  avatar_url VARCHAR(500),
  is_admin BOOLEAN DEFAULT FALSE,
  large_text_mode BOOLEAN DEFAULT FALSE, -- 할머니 모드
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (family_id) REFERENCES families(id)
);

-- 영화 (Grok이 만든 가족 영화)
CREATE TABLE movies (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  family_id BIGINT NOT NULL,
  title VARCHAR(200) NOT NULL,
  description TEXT,
  video_url VARCHAR(500),
  poster_url VARCHAR(500),
  duration_sec INT,
  event_date DATE,                       -- 영화 속 이벤트 날짜
  location VARCHAR(200),
  category VARCHAR(50),                   -- 9개 섹션 중 하나
  grok_generated BOOLEAN DEFAULT FALSE,
  created_by BIGINT,                      -- member_id
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (family_id) REFERENCES families(id),
  FOREIGN KEY (created_by) REFERENCES members(id)
);

-- 등장인물 태그
CREATE TABLE movie_people (
  movie_id BIGINT,
  member_id BIGINT,
  PRIMARY KEY (movie_id, member_id),
  FOREIGN KEY (movie_id) REFERENCES movies(id),
  FOREIGN KEY (member_id) REFERENCES members(id)
);

-- 미디어 파일 (원본 사진/영상)
CREATE TABLE mediafiles (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  family_id BIGINT NOT NULL,
  uploaded_by BIGINT NOT NULL,
  file_type ENUM('photo', 'video') NOT NULL,
  url VARCHAR(500) NOT NULL,
  thumbnail_url VARCHAR(500),
  taken_at DATETIME,
  uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (family_id) REFERENCES families(id),
  FOREIGN KEY (uploaded_by) REFERENCES members(id)
);

-- 좋아요 (별 모양)
CREATE TABLE likes (
  movie_id BIGINT,
  member_id BIGINT,
  liked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (movie_id, member_id),
  FOREIGN KEY (movie_id) REFERENCES movies(id),
  FOREIGN KEY (member_id) REFERENCES members(id)
);

-- 피드백 (텍스트 + 추후 음성)
CREATE TABLE feedbacks (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  movie_id BIGINT NOT NULL,
  member_id BIGINT NOT NULL,
  content TEXT,
  audio_url VARCHAR(500),                 -- 음성 코멘터리 (추후)
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (movie_id) REFERENCES movies(id),
  FOREIGN KEY (member_id) REFERENCES members(id)
);

-- Grok 영상 생성 작업 큐
CREATE TABLE grok_jobs (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  family_id BIGINT NOT NULL,
  status ENUM('pending', 'processing', 'completed', 'failed') DEFAULT 'pending',
  source_files JSON,                      -- mediafile id 배열
  prompt TEXT,
  result_movie_id BIGINT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  completed_at DATETIME,
  FOREIGN KEY (family_id) REFERENCES families(id),
  FOREIGN KEY (result_movie_id) REFERENCES movies(id)
);

-- 태그
CREATE TABLE tags (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  family_id BIGINT NOT NULL,
  name VARCHAR(50) NOT NULL,
  FOREIGN KEY (family_id) REFERENCES families(id)
);

CREATE TABLE movie_tags (
  movie_id BIGINT,
  tag_id BIGINT,
  PRIMARY KEY (movie_id, tag_id),
  FOREIGN KEY (movie_id) REFERENCES movies(id),
  FOREIGN KEY (tag_id) REFERENCES tags(id)
);
```

---

## 🔌 7. API Contract (FastAPI)

```
# 가족 / 인증
POST   /api/families/create        → 가족 만들기 + 초대코드 생성
POST   /api/families/join          → 초대코드로 가입
POST   /api/auth/login
GET    /api/auth/me

# 미디어 업로드
POST   /api/media/upload           → 단일 파일 (multipart)
POST   /api/media/batch-upload     → 다중 파일
GET    /api/media/library          → 가족 미디어 라이브러리

# 영화
GET    /api/movies                 → 홈 9개 섹션 데이터
GET    /api/movies/{id}            → 상세
POST   /api/movies/create          → 수동 생성
DELETE /api/movies/{id}

# Grok 영상 생성
POST   /api/grok/generate          → 영상 생성 작업 큐 등록
GET    /api/grok/jobs/{id}         → 진행 상태

# 인터랙션
POST   /api/likes/{movie_id}       → 좋아요 토글
POST   /api/feedbacks              → 피드백 작성
GET    /api/feedbacks/{movie_id}   → 영화 피드백 목록

# 가족 구성원
GET    /api/members
PATCH  /api/members/me             → 큰 글씨 모드 등 설정
```

---

## ✍️ 8. 코드 컨벤션

### Python (Backend)
- **타입 힌트 필수**
- **Pydantic 모델 검증**
- **함수명:** snake_case
- **DB 쿼리:** SQLAlchemy ORM
- **에러:** FastAPI HTTPException
- **비동기:** Grok 작업은 Celery로

### JavaScript (Frontend)
- **CSS 변수 100% 활용** (디자인 토큰)
- **이벤트 핸들러:** `handle` 접두사
- **CSS 클래스:** kebab-case + BEM
- **한국어 우선, 영문은 액센트**

### 네이밍 (특히 한국어)
- 한국어 카피는 **존댓말**
- 가족 호칭: "엄마, 아빠, 할머니, 할아버지, 누나, 형, 언니, 오빠, 동생"
- "User" 대신 "가족 구성원" 또는 "Member"
- "Movie"는 영상 콘텐츠 (사진 콘텐츠는 "Photo Story")

### Git Commit
```
feat(landing): 풀스크린 히어로 비디오 추가
fix(player): iOS Safari 자동재생 버그
style(home): 와인레드 톤 미세 조정
refactor(api): 영화 생성 로직 분리
docs: CLAUDE.md 디자인 시스템 v1.1
```

---

## 🚫 9. 자주 빠지는 함정 (Claude가 피해야 할 것)

1. **❌ Netflix를 그대로 따라하지 마라** — 따뜻한 영화관 vs 차가운 효율
2. **❌ 알고리즘 추천 강요 금지** — 가족이 직접 만든 큐레이션 우선
3. **❌ 빠른 인터랙션 금지** — 머무르게 하는 디자인
4. **❌ 영문 메인 UI 금지** — 한국어가 메인, 한글 타이포가 차별화
5. **❌ 차가운 검정 사용 금지** — 무조건 따뜻한 검정 #0A0705
6. **❌ 할머니 무시 금지** — 모든 페이지 큰 글씨 모드 고려
7. **❌ 소셜 로그인 금지** — 프라이버시 우선, 이메일 + 초대코드만
8. **❌ Lorem ipsum 금지** — 진짜 한국 가족 이름/지명/일상 사용

---

## 💬 10. 소연이 작업 요청할 때 쓸 프롬프트 템플릿

### 새 페이지 만들 때
```
[MemoryFlix - {페이지명}]

CLAUDE.md 디자인 시스템 100% 그대로 사용.
landing.html과 톤 통일.

WHAT: {파일명}.html — {한 줄 목적}
WHY: 사용자가 이 페이지에서 느껴야 할 감정 = {감정}
HOW (섹션 순서):
  1. ...
  2. ...
  3. ...

Bold 포인트: {한 가지 극단까지 밀 요소}

CONSTRAINT:
  - 단일 HTML 파일
  - landing.html의 CSS 변수 그대로 재사용
  - 할머니 모드 토글 고려
```

### Grok 영상 생성 작업
```
[MemoryFlix - Grok 영상 생성 기능]

CLAUDE.md의 #6 grok_jobs 스키마 참고.
Celery 비동기 작업으로 구현.

흐름:
  1. 사용자가 미디어 선택
  2. 프롬프트 입력 (제목, 분위기)
  3. 작업 큐 등록 → 상태 polling
  4. 완료 시 movies 테이블에 등록

진행 상태 UI도 같이 디자인해줘 (필름 릴 회전 같은 느낌).
```

### 디자인 개선할 때
```
[MemoryFlix - {페이지명} 개선]

현재 코드: (붙여넣기)

솔직 진단 후, 가장 임팩트 큰 1번부터 고쳐줘.
디자인 토큰은 절대 벗어나지 마.
한글 타이포가 더 빛날 방법 우선 고민.
```

---

## 📝 11. 작업 일지

### 2026-04-30
- ✅ landing.html 완료
  - 풀스크린 무드 히어로 (비디오 추가 예정)
  - 한글 시네마 타이포그래피 차별화 확립
  - Color Token, Typography Token v1.0 확정
  - 필름 그레인 + Vignette 효과
- ✅ CLAUDE.md 작성

### 다음 할 일
- [ ] home.html — 9개 섹션 가로 캐러셀
- [ ] design-tokens.css 추출 (모든 페이지 공유)
- [ ] FastAPI 프로젝트 초기 세팅
- [ ] MySQL `memoryflix_db` 스키마 생성
- [ ] Grok API 연동 테스트

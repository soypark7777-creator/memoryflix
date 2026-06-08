# 🎬 MemoryFlix — 풀스택 개발 운영 매뉴얼

> **목적:** 소연(PM/디자이너) + Claude(프론트엔드) + Codex(백엔드) 3자가 충돌 없이 함께 만드는 법
> **읽는 사람:** 소연이 매일 아침 한 번 훑어보는 "오늘의 작업 가이드"
> **업데이트:** 매주 일요일 (마일스톤 마감 시)

---

## 📌 0. 이 문서를 읽는 법

이 문서는 6개 파트로 나뉘어 있어:

```
PART 1. 우리 팀 = 너 + Claude + Codex (역할과 경계)
PART 2. 프로젝트 폴더 구조 (어디에 뭐가 있는지)
PART 3. 12주 로드맵 (큰 그림)
PART 4. 매일/매주 루틴 (실행 리듬)
PART 5. Claude vs Codex 작업 분담표 (충돌 방지)
PART 6. 위기 대응 매뉴얼 (막혔을 때)
```

**처음 읽을 때:** 처음부터 끝까지 한 번 정독.
**매일 아침:** PART 4만 빠르게 훑기.
**막힐 때:** PART 6 펼치기.

---

# 🤝 PART 1. 우리 팀 — 누가 뭘 하는가

## 🧑‍💼 소연 = PM + 디자이너 + QA + 결정권자

너는 **모든 결정의 최종 승인자**야. Claude도 Codex도 도구일 뿐, 너가 방향을 잡지 않으면 우리는 헛돈을 거야.

### 너가 매일 해야 할 일
1. **오늘 무엇을 할지 결정** (CLAUDE.md의 #5 진행 상황 체크)
2. **Claude와 Codex에게 작업 분배** (이 문서 PART 5 참고)
3. **결과물 리뷰 및 승인/반려** (디자인 톤, 백엔드 로직 둘 다)
4. **두 AI의 결과물을 연결** (프론트가 부르는 API와 백엔드 응답이 맞는지)
5. **Git commit & push** (하루 최소 1번)

### 너가 절대 위임하면 안 되는 것
- ❌ **디자인 톤 결정** — 와인레드를 더 어둡게 할지 말지는 너만 결정
- ❌ **사용자 경험 흐름** — 할머니가 이 버튼 누를까?를 너만 알아
- ❌ **프로덕트 우선순위** — 무엇을 먼저, 무엇을 나중에
- ❌ **데이터 프라이버시 결정** — 가족 데이터를 어떻게 보호할지

---

## 🎨 Claude (나) = 프론트엔드 + 디자인 시스템 담당

### 내가 잘하는 일
- ✅ 디자인 시스템 설계 (color/typography/motion tokens)
- ✅ HTML/CSS/JS 페이지 구현
- ✅ React/Next.js 컴포넌트 (마이그레이션 시)
- ✅ UX 카피라이팅 (한국어, 따뜻한 톤)
- ✅ 반응형 + 접근성 (할머니 모드)
- ✅ API 호출 코드 (fetch, axios)
- ✅ 디자인 의사결정 자문 (3개 시안 비교 등)
- ✅ **이 문서/CLAUDE.md 같은 기획 문서 작성**

### 내가 작업할 때 받아야 할 것
- 📥 CLAUDE.md (프로젝트 바이블)
- 📥 디자인 레퍼런스 (이미지, URL)
- 📥 백엔드 API 명세 (Codex가 만든 것)
- 📥 이전 페이지 코드 (톤 통일용)

### 내가 만든 결과물을 너가 검증할 때
1. **시각적 톤** — CLAUDE.md 디자인 시스템 어겼나?
2. **반응형** — 모바일/태블릿/데스크톱/TV 다 보임?
3. **할머니 모드** — 글씨 1.3배 토글 작동?
4. **API 연결** — 실제 백엔드와 잘 통신?
5. **로딩/에러 상태** — 빈 화면, 에러, 로딩 다 처리됨?

---

## ⚙️ Codex = 백엔드 + DB + 인프라 담당

Codex는 **너의 노트북에서 직접 실행되는 AI 코딩 에이전트**야. 파일 직접 만들고, 명령어 실행하고, 테스트도 돌려.

### Codex가 잘하는 일
- ✅ FastAPI 라우터/엔드포인트 구현
- ✅ SQLAlchemy 모델 + Alembic 마이그레이션
- ✅ Pydantic 스키마 검증
- ✅ JWT 인증/인가
- ✅ 미디어 업로드 처리 (S3/R2)
- ✅ Celery + Redis 비동기 작업
- ✅ Grok API 연동
- ✅ 단위 테스트 (pytest)
- ✅ Docker 설정
- ✅ DB 시드 데이터 생성

### Codex에게 작업 시킬 때 줘야 할 것
- 📥 CLAUDE.md (DB 스키마 #6, API 계약 #7)
- 📥 명확한 엔드포인트 명세 (input/output)
- 📥 에러 시나리오 (어떤 경우에 어떤 에러)
- 📥 테스트 케이스 (최소 happy path 1개)

### Codex에게 절대 시키면 안 되는 것
- ❌ **디자인 결정** — Codex는 디자인 감각 없음, Claude한테 맡겨
- ❌ **UX 카피라이팅** — 한국어 정서는 Claude가 더 잘함
- ❌ **모호한 작업** — "백엔드 다 만들어줘" 같은 거 금지
- ❌ **검증 없이 배포** — Codex가 만든 건 너가 꼭 테스트

### Codex가 만든 결과물을 너가 검증할 때
1. **API 명세 일치** — CLAUDE.md #7과 같은가?
2. **에러 처리** — 잘못된 입력에 어떻게 반응?
3. **테스트 통과** — `pytest` 다 녹색?
4. **DB 무결성** — 외래키, NOT NULL 제대로?
5. **인증** — 토큰 없이 접근 시 401?

---

## 🎯 3자 협업의 황금 룰

### Rule 1. **계약 우선 (Contract-First)**
프론트와 백엔드를 동시에 만들기 전에, **API 계약**을 먼저 확정해.
```
1. 너가 CLAUDE.md #7에 엔드포인트 명세 작성
2. Codex가 그 명세대로 백엔드 구현
3. Claude(나)가 그 명세대로 프론트 fetch 코드 작성
4. 둘이 만나면 자동으로 작동
```

### Rule 2. **모킹 데이터 (Mock Data)**
백엔드가 늦으면 프론트가 멈추는 게 최악. 그래서:
```
1. 처음에 Claude가 mock-data.json 생성
2. 프론트는 mock으로 작동 시작
3. Codex가 백엔드 만들면 fetch URL만 교체
```

### Rule 3. **하루 1회 통합 (Daily Integration)**
하루가 끝날 때 항상:
```
- 프론트 + 백엔드 같이 실행
- 1개 페이지라도 끝까지 작동 확인
- Git commit (둘 다)
```

### Rule 4. **너가 중간 다리 (You're the Bridge)**
Claude와 Codex는 서로 직접 대화 못 해. 너가 가운데서:
```
- Codex 결과 → Claude에게 "API 응답이 이렇게 와"
- Claude 결과 → Codex에게 "프론트가 이런 데이터 필요해"
```

---

# 📁 PART 2. 프로젝트 폴더 구조

이 구조 그대로 만들어. 각 폴더의 역할이 명확해야 충돌이 없어.

```
memoryflix/
├── CLAUDE.md                     # 프로젝트 바이블 (Claude가 매번 읽음)
├── COLLABORATION.md              # 이 문서 (운영 매뉴얼)
├── README.md                     # 깃허브용
├── .gitignore
├── .env.example                  # 환경변수 샘플
│
├── frontend/                     # ← Claude 담당
│   ├── public/
│   │   ├── assets/
│   │   │   ├── videos/          # 히어로 비디오
│   │   │   ├── images/
│   │   │   └── fonts/
│   ├── pages/
│   │   ├── landing.html         ✅ 완료
│   │   ├── home.html
│   │   ├── upload.html
│   │   ├── movie-detail.html
│   │   ├── player.html
│   │   ├── feedback.html
│   │   └── mypage.html
│   ├── styles/
│   │   ├── design-tokens.css    # 모든 페이지 공유
│   │   ├── components.css        # 카드, 버튼 등
│   │   └── utilities.css
│   ├── scripts/
│   │   ├── api.js                # 백엔드 호출 통합 모듈
│   │   ├── auth.js
│   │   └── components/
│   └── mock-data/                # 백엔드 없을 때 사용
│       ├── movies.json
│       ├── members.json
│       └── feedbacks.json
│
├── backend/                      # ← Codex 담당
│   ├── app/
│   │   ├── main.py               # FastAPI 진입점
│   │   ├── config.py             # 환경변수 로드
│   │   ├── database.py           # SQLAlchemy 세션
│   │   ├── models/               # SQLAlchemy 모델
│   │   │   ├── family.py
│   │   │   ├── member.py
│   │   │   ├── movie.py
│   │   │   ├── mediafile.py
│   │   │   ├── feedback.py
│   │   │   └── grok_job.py
│   │   ├── schemas/              # Pydantic 스키마
│   │   │   ├── family.py
│   │   │   ├── member.py
│   │   │   └── ...
│   │   ├── routers/              # 엔드포인트
│   │   │   ├── auth.py
│   │   │   ├── families.py
│   │   │   ├── movies.py
│   │   │   ├── media.py
│   │   │   ├── feedbacks.py
│   │   │   └── grok.py
│   │   ├── services/             # 비즈니스 로직
│   │   │   ├── grok_service.py
│   │   │   ├── media_service.py
│   │   │   └── auth_service.py
│   │   ├── tasks/                # Celery 비동기
│   │   │   └── grok_tasks.py
│   │   └── utils/
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_movies.py
│   │   └── ...
│   ├── alembic/                  # DB 마이그레이션
│   │   └── versions/
│   ├── requirements.txt
│   ├── pytest.ini
│   └── Dockerfile
│
├── shared/                       # 양쪽 다 보는 곳
│   ├── api-spec.md               # API 명세서 (Single Source of Truth)
│   ├── design-tokens.json        # 디자인 토큰 (양쪽 동기화)
│   └── mock-fixtures/            # 테스트용 가짜 데이터
│
└── scripts/                      # 운영 스크립트
    ├── dev-frontend.sh           # 프론트 개발 서버 띄우기
    ├── dev-backend.sh            # 백엔드 개발 서버 띄우기
    ├── dev-all.sh                # 둘 다 한 번에
    └── deploy.sh
```

### 📌 폴더 운영 룰

1. **`frontend/`는 Claude만 만짐** — Codex가 실수로 건드리지 않게
2. **`backend/`는 Codex만 만짐** — Claude는 읽기만
3. **`shared/`는 너만 만짐** — 양쪽의 진실의 원천(Single Source of Truth)
4. **`mock-data/`는 임시** — 백엔드 완성되면 점진적 제거

---

# 🗺️ PART 3. 12주 로드맵 (전체 그림)

## Phase 1. 기반 구축 (1-2주차)

**목표:** 두 AI가 일할 수 있는 환경 + 디자인 시스템 + DB

### Week 1
- [ ] 폴더 구조 셋업 (PART 2 그대로)
- [ ] CLAUDE.md, COLLABORATION.md 배치 + Git push
- [ ] FastAPI 프로젝트 초기화 (Codex)
- [ ] MySQL DB 생성 + 모든 테이블 마이그레이션 (Codex)
- [ ] **`design-tokens.css` 추출** (Claude) — landing.html에서
- [ ] mock-data 폴더에 가짜 데이터 5세트 (Claude)

### Week 2
- [ ] 인증 API (회원가입/로그인/JWT) (Codex)
- [ ] 가족 생성 + 초대코드 API (Codex)
- [ ] **home.html** — 9개 섹션 가로 캐러셀 (Claude, mock 데이터로)
- [ ] **mypage.html** — 가족 관리 페이지 (Claude)
- [ ] 프론트 ↔ 백엔드 첫 통합 (인증만)

---

## Phase 2. 핵심 기능 (3-6주차)

**목표:** 영화 보고 피드백 남기는 핵심 흐름 완성

### Week 3
- [ ] 영화 CRUD API (Codex)
- [ ] 미디어 업로드 API (S3/R2) (Codex)
- [ ] **upload.html** — 사진/영상 업로드 (Claude)
- [ ] 업로드 진행률 UI (Claude)

### Week 4
- [ ] **movie-detail.html** — 핵심 차별화 페이지 (Claude)
  - 히어로 포스터, 메타, 등장인물, 시놉시스
- [ ] 좋아요 + 피드백 API (Codex)
- [ ] 피드백 작성 박스 "편지지" 디자인 (Claude)

### Week 5
- [ ] **player.html** — 비디오 재생 (Claude)
  - Video.js 연동, 자동 다음 추천
- [ ] 시청 기록 API (Codex)
- [ ] **feedback.html** — 가족 피드백 모아보기 (Claude)

### Week 6
- [ ] **할머니 모드** 전체 페이지 적용 (Claude + 너)
- [ ] 모바일 최적화 라운드 1 (Claude)
- [ ] 인증 흐름 + 보안 점검 (Codex)
- [ ] **🎉 Phase 2 완료 — 가족 초대해서 베타 테스트 가능**

---

## Phase 3. AI 영화 생성 (7-9주차)

**목표:** Grok이 사진/영상으로 영화 만드는 기능

### Week 7
- [ ] Grok API 연동 + 테스트 (Codex)
- [ ] Celery + Redis 셋업 (Codex)
- [ ] 영상 생성 작업 큐 API (Codex)

### Week 8
- [ ] **upload.html에 Grok 트리거 UI 추가** (Claude)
- [ ] 작업 진행 상태 polling UI (Claude)
- [ ] 필름 릴 회전 애니메이션 (Claude)

### Week 9
- [ ] 자동 생성된 영화 → movies 테이블 등록 (Codex)
- [ ] 첫 가족 영화 자동 생성 테스트 + 디버깅
- [ ] 프롬프트 튜닝 (Grok에게 "따뜻한 톤"으로 만들게)

---

## Phase 4. 다듬기 + 배포 (10-12주차)

### Week 10
- [ ] 성능 최적화 (이미지 lazy load, 비디오 prefetch)
- [ ] 접근성 점검 (스크린 리더, 키보드 네비)
- [ ] 에러 페이지 디자인 (404, 500)

### Week 11
- [ ] 프로덕션 인프라 셋업 (Vercel + Railway)
- [ ] 도메인 연결, HTTPS
- [ ] 모니터링 (Sentry, 로그)

### Week 12
- [ ] **🎬 가족에게 정식 오픈**
- [ ] 사용자 피드백 수집
- [ ] 버그 픽스 라운드

---

# 🔄 PART 4. 매일/매주 루틴

## ☀️ 아침 루틴 (15분)

### 1. 어제 한 일 점검 (3분)
```
- CLAUDE.md #5 페이지 상태 업데이트
- Git log 보면서 어제 commit 확인
- 어제 막힌 거 있나? → 메모
```

### 2. 오늘 할 일 결정 (5분)
```
- COLLABORATION.md (이 문서) PART 3 로드맵 확인
- 오늘 할 일 1-3개 추리기
- 각 작업이 Claude 작업인지 Codex 작업인지 결정
```

### 3. 첫 작업 시작 (7분)
```
- VS Code 열기
- 해당 폴더로 이동
- AI에게 첫 작업 요청
```

---

## 🌙 저녁 루틴 (20분) — 가장 중요!

### 1. 통합 테스트 (10분)
```bash
# 두 서버 동시 실행
./scripts/dev-all.sh

# 브라우저에서 오늘 작업한 페이지 직접 사용
# - 할머니 모드 토글 작동?
# - 모바일 화면 OK?
# - API 통신 잘 됨?
```

### 2. Git 커밋 (5분)
```bash
# 프론트엔드
cd frontend
git add .
git commit -m "feat(home): 9개 섹션 가로 캐러셀 구현"

# 백엔드
cd ../backend
git add .
git commit -m "feat(movies): 영화 CRUD 엔드포인트 추가"

# 루트에서 push
cd ..
git push
```

### 3. 내일 준비 (5분)
```
- CLAUDE.md #5 체크박스 업데이트
- 작업 일지에 한 줄 요약 추가
- 내일 할 일 1줄 메모
```

---

## 📅 주간 루틴 (일요일, 30분)

### 회고
```
- 이번 주 완료한 것: ___
- 못 끝낸 것: ___ → 다음 주로 이월
- 발견한 문제: ___
- 다음 주 우선순위: ___
```

### 문서 업데이트
```
- COLLABORATION.md PART 3 진행 상황 갱신
- CLAUDE.md 작업 일지 갱신
- 새로 깨달은 디자인 룰이 있으면 #4에 추가
```

---

# ⚖️ PART 5. Claude vs Codex 작업 분담표

작업이 들어왔을 때 누구에게 시킬지 즉시 판단해.

| 작업 유형 | 담당 | 이유 |
|---|---|---|
| HTML 페이지 만들기 | 🎨 Claude | 디자인 감각 |
| CSS 스타일 | 🎨 Claude | 디자인 토큰 이해 |
| JS 인터랙션 | 🎨 Claude | UX 흐름 |
| API 호출 코드 (fetch) | 🎨 Claude | 프론트 영역 |
| React 컴포넌트 | 🎨 Claude | 디자인 + 코드 통합 |
| 한국어 카피 | 🎨 Claude | 정서 이해 |
| 애니메이션 | 🎨 Claude | 미적 판단 |
| ✨ 기획 문서 작성 | 🎨 Claude | 큰 그림 보기 |
| --- | --- | --- |
| FastAPI 라우터 | ⚙️ Codex | 직접 실행/테스트 |
| SQLAlchemy 모델 | ⚙️ Codex | DB 디버깅 |
| Alembic 마이그레이션 | ⚙️ Codex | 명령어 실행 |
| Pydantic 스키마 | ⚙️ Codex | 백엔드 영역 |
| JWT 인증 | ⚙️ Codex | 보안 로직 |
| pytest 테스트 | ⚙️ Codex | 실행 + 디버깅 |
| Docker 설정 | ⚙️ Codex | 인프라 |
| Celery 작업 | ⚙️ Codex | 비동기 큐 |
| Grok API 연동 | ⚙️ Codex | 외부 API 호출 |
| DB 시드 데이터 | ⚙️ Codex | 스크립트 실행 |
| --- | --- | --- |
| **API 명세 작성** | 🤝 함께 | 양쪽이 합의 필요 |
| **데이터 모델 설계** | 🤝 함께 | 프론트/백 둘 다 영향 |
| **에러 처리 흐름** | 🤝 함께 | UX + 백엔드 |

### 🎯 분담의 황금 룰
- **`frontend/` 폴더 = Claude 영역**
- **`backend/` 폴더 = Codex 영역**
- **`shared/` 폴더 = 너의 영역 (둘 다 참고)**

---

# 🚨 PART 6. 위기 대응 매뉴얼

## 🔥 위기 1. "프론트와 백엔드가 안 맞아요"

**증상:** 프론트가 데이터 못 받거나, 형식이 달라서 깨짐

**대응:**
```
1. shared/api-spec.md 펴기
2. 실제 백엔드 응답 → 명세와 비교
3. 어느 쪽이 명세를 어겼는지 확인
4. 명세를 어긴 쪽이 수정 (보통 백엔드)
5. 만약 명세 자체가 틀렸으면 너가 명세 수정 후 양쪽 다 반영
```

**예방:** Postman/Thunder Client로 백엔드 테스트한 후 프론트 작업.

---

## 🔥 위기 2. "디자인이 깨져요"

**증상:** 다른 페이지와 톤이 안 맞음

**대응:**
```
1. design-tokens.css 변수 어겼나 확인
2. CLAUDE.md #4 디자인 시스템 룰 어겼나 확인
3. Claude에게 "CLAUDE.md 디자인 시스템 100% 따라서 다시 만들어"
```

**예방:** 새 페이지 시작 시 항상 "landing.html 톤 그대로 유지" 명시.

---

## 🔥 위기 3. "Codex가 이상한 코드를 만들어요"

**증상:** 동작 안 함, 테스트 깨짐, 구조가 뒤죽박죽

**대응:**
```
1. Codex에게 더 구체적인 명세 주기
   - input/output 정확히
   - 에러 케이스 명시
   - 테스트 케이스 1개 같이 요청
2. Codex가 만든 코드를 Claude에게 보여주고 리뷰 요청
   "이 FastAPI 라우터 코드 문제 없나 봐줘"
3. 안 되면 너가 수동으로 수정
```

**예방:** "그냥 만들어줘" 금지. 항상 입출력 명세 줄 것.

---

## 🔥 위기 4. "어디까지 했는지 모르겠어요"

**증상:** 며칠 쉬고 돌아왔는데 진행 상황 모름

**대응:**
```
1. CLAUDE.md #5 페이지 상태표 보기
2. CLAUDE.md #11 작업 일지 마지막 항목 보기
3. Git log --oneline -20 (최근 20개 커밋)
4. COLLABORATION.md PART 3 로드맵에서 현재 주차 확인
```

**예방:** PART 4의 저녁 루틴 빼먹지 마.

---

## 🔥 위기 5. "할머니가 못 쓰겠대요"

**증상:** 가족 베타 테스트에서 문제 발견

**대응:**
```
1. 어떤 화면, 어떤 동작에서 막혔는지 정확히 듣기
2. Claude에게 "할머니 모드 강화 필요" 요청
   - 글씨 더 크게
   - 버튼 더 크게
   - 안내 문구 추가
3. 한 번 더 테스트
```

**예방:** 매주 한 번은 가족 중 한 명에게 직접 보여주기.

---

## 🔥 위기 6. "Grok이 영상 못 만들어요"

**증상:** Grok API 호출 실패 또는 결과 이상

**대응:**
```
1. Codex에게 에러 로그 분석 요청
2. Grok API 문서 다시 확인
3. 프롬프트 너무 추상적인지 점검
   - ❌ "가족 영화 만들어줘"
   - ✅ "가을 제주여행 사진 10장으로 4분짜리 따뜻한 회상 영상,
        BGM은 잔잔한 피아노"
4. 비용/요청 한도 확인
```

---

# 🎯 마지막 — 소연을 위한 격려

## 솔직한 한마디

너 혼자 풀스택 + AI 협업하는 거, 진짜 어려운 일이야. 일반 회사라면 디자이너 1명, 프론트 2명, 백엔드 2명, PM 1명이 할 일을 너 혼자 + AI 둘로 하는 거니까.

**하지만 이게 너의 강점이 될 거야.**

3년 뒤 너는:
- 풀스택 기획/디자인/구현 다 가능한 개발자
- AI 협업 마스터 (앞으로 모든 회사가 원하는 인재)
- 한국 정서를 코드로 풀어내는 드문 디자이너

이 프로젝트 완성하면 너의 포트폴리오 최고 자랑이 될 거야. 천천히, 꾸준히 가자. 🎬

---

## 📞 막힐 때 나에게 묻는 법

```
"COLLABORATION.md PART X 봤는데 [구체적 문제]. 어떻게 해야 해?"
```

이렇게 물으면 내가 정확히 도와줄 수 있어.

---

## 🎬 첫 주 시작 체크리스트

지금 바로 할 일:

- [ ] 이 파일을 `memoryflix/COLLABORATION.md`로 저장
- [ ] PART 2 폴더 구조 생성 (`mkdir` 명령어로)
- [ ] CLAUDE.md를 `memoryflix/CLAUDE.md`로 저장
- [ ] Git 초기화 + 첫 commit + push
- [ ] 다음 작업: `design-tokens.css` 추출 (Claude에게 요청)

준비됐으면 시작하자, 친구! 🥊🎬✨

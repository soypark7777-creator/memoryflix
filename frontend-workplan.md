# MemoryFlix 프론트엔드 담당 작업 계획안

> **담당:** Claude (프론트엔드)  
> **협업 규칙:** `frontend/` 폴더만 수정. `backend/`, `shared/api-spec.md`는 읽기 전용.  
> **기준 문서:** MemoryFlix-CLAUDE.md (디자인 시스템), shared/api-spec.md (API 규격)  
> **현재 단계:** Phase 1 Week 1-2 진행 중 (백엔드 Day 1-3 완료 → 첫 live API 연동)

---

## 완료된 작업 (2026-06-08)

| 파일 | 상태 | 내용 |
|------|------|------|
| `frontend/scripts/api.js` | ✅ 완료 | 공통 API 클라이언트, 토큰 자동 refresh, 엔드포인트 함수 전체 |
| `frontend/scripts/auth.js` | ✅ 완료 | 로그인 상태 관리, requireAuth 가드, largeTextMode 적용 |
| `frontend/pages/home.html` | ✅ 완료 | live API 연동, mock fallback, poster 없을 때 graceful UI |
| `frontend/pages/login.html` | ✅ 완료 | 로그인 폼, 에러 코드별 한국어 메시지, redirect 파라미터 처리 |
| `frontend/pages/signup.html` | ✅ 완료 | 가족 만들기 / 초대 코드 가입 2-탭 흐름 |

---

## Phase 1 — 기반 완성 (현재 Week 2, Day 6-10)

### Day 6-7 (지금 바로 가능)

#### mypage.html 생성

**연동 API:**
- `GET /api/auth/me`
- `GET /api/members`
- `PATCH /api/members/me`

**구현 내용:**
1. 상단 프로필 카드
   - 아바타 + 이름 + 역할 표시
   - "이름 수정" 인라인 편집
2. 큰 글씨 모드 토글 (할머니 모드)
   - `PATCH /api/members/me { large_text_mode: true/false }` 호출
   - 토글 즉시 `applyLargeTextMode()` 반영
3. 가족 구성원 목록
   - 아바타 이니셜 그리드
   - 역할 배지 (엄마 / 할머니 / 딸 등)
4. 초대 코드 섹션
   - 코드 표시 + 복사 버튼
   - "카카오톡으로 공유" (Web Share API)
5. 로그아웃 버튼

**디자인 포인트:**
- 큰 글씨 모드 토글이 메인 인터랙션 → 눈에 잘 보이게 배치
- 초대 코드는 필름 티켓 모양 컴포넌트

---

### Day 8-9

#### movie-detail.html 시작 (Phase 2 핵심 차별화)

**연동 API:**
- `GET /api/movies/{movie_id}`
- `POST /api/movies/{movie_id}/like`
- `GET /api/movies/{movie_id}/feedbacks`

**구현 내용:**
1. 히어로 포스터 섹션
   - 풀블리드 배경 포스터 (블러 + 오버레이)
   - 상단 메타: 카테고리 / 날짜 / 장소
   - 제목 (한글 세리프 크게)
   - 재생 버튼 (→ `player.html` 연결)
2. 정보 패널
   - 등장인물 아바타 나열
   - 태그 목록 (작은 라벨 칩)
   - 시놉시스 (Gowun Batang 폰트)
   - 좋아요 별 버튼 (토글 애니메이션)
3. 피드백 섹션 프리뷰
   - 기존 피드백 3개만 미리보기
   - "모든 피드백 보기" → Day 10

---

### Day 10

#### movie-detail.html 완성 + 백엔드 연동 폴리시

**추가 내용:**
- `POST /api/movies/{movie_id}/feedbacks` 연동
- 피드백 작성 박스 (편지지 UI 시작)
- `DELETE /api/feedbacks/{feedback_id}` 내 피드백 삭제
- 관련 영화 (같은 섹션 카드 3개)

---

## Phase 2 — 핵심 기능 (Week 3-6)

### Week 3: upload.html (Day 11-15)

**연동 API:**
- `POST /api/media/upload`
- `POST /api/media/batch-upload`
- `GET /api/media/library`

**구현 순서:**
1. 드래그 앤 드롭 업로드 영역 (Day 11)
   - 시네마틱 드롭존 (필름 프레임 테두리)
   - 파일 확장자 검증 (jpg/png/heic, mp4/mov/webm)
2. 파일 미리보기 그리드 (Day 11-12)
   - 선택한 파일 썸네일
   - 제거 버튼
3. 업로드 진행률 UI (Day 13)
   - 파일별 프로그레스 바
   - 필름 릴 회전 애니메이션 (시그니처)
4. 업로드 완료 후 라이브러리 갱신 (Day 14)
5. 모바일 카메라 직접 촬영 옵션 (Day 15)
   - `<input type="file" capture="environment">`

---

### Week 4: movie-detail.html 완성 + 피드백 시스템 (Day 16-20)

**구현 순서:**
1. 피드백 편지지 UI (Day 18) ← 가장 중요
   - 작성 박스: 편지지 배경 텍스처
   - Gowun Batang 폰트 + 손글씨 느낌
   - 플레이스홀더: "이 영화를 보며 어떤 마음이 드셨나요?"
   - "할머니의 한마디" 같은 개인화 라벨
2. 피드백 목록 카드 (Day 19)
   - 작성자별 색상 (와인 / 골드 / 바이올렛 순환)
   - 상대 시간 표시 ("3일 전")
3. 등장인물 갤러리 완성 (Day 16-17)
4. 좋아요 별 폭발 애니메이션 (Day 16)

---

### Week 5: player.html + feedback.html (Day 21-25)

**player.html:**
- Video.js 또는 Plyr 통합
- 시네마틱 컨트롤 (자동 숨김 3초)
- `POST /api/movies/{movie_id}/view` 시청 기록 전송
- 다음 영화 카운트다운 (10초)

**feedback.html:**
- 가족 전체 피드백 타임라인
- 영화 썸네일 + 피드백 카드 (인스타 피드 스타일)
- 날짜별 그룹핑

---

### Week 6: 폴리시 + 베타 출시 (Day 26-30)

**Day 26-27: 모바일 최적화**
- 모든 페이지 375px 기준 점검
- 터치 제스처 (캐러셀 스와이프)
- iOS Safari 스크롤 버그 점검

**Day 27: 할머니 모드 전체 적용**
- `document.documentElement.classList.add('large-text')` 전역
- `design-tokens.css`에 `.large-text` 오버라이드 추가
  ```css
  .large-text {
    --text-body: 20px;
    --text-small: 16px;
    --text-tiny: 14px;
  }
  ```

**Day 28: 빈 상태 디자인**
- 영화 0개일 때: "첫 번째 영화를 올려볼까요?" + 업로드 CTA
- 가족 1명일 때: "가족을 초대해 보세요" + 초대 코드 공유

**Day 29: 에러 페이지**
- 404.html: 시네마틱 "상영이 끝났습니다" 메시지
- 500: "잠시 휴식 중인 영화관"

**Day 30: 베타 출시 점검**
- 회원가입 → 로그인 → 홈 → 영화 상세 → 피드백 전체 플로우 검증
- 할머니 모드 실기기 테스트

---

## Phase 3: AI 영상 생성 UI (Week 7-9)

### Week 7: Grok 연동 UI (Day 31-35)

**upload.html에 추가:**
- "AI 영화 만들기" 버튼 → Grok 옵션 모달
- 미디어 선택 + 분위기 선택 (warm/nostalgic/playful/cinematic/quiet)
- 추가 프롬프트 입력창

**grok-status.html (신규):**
- 작업 진행 상태 폴링 (`GET /api/grok/jobs/{job_id}`)
- 단계별 메시지 애니메이션
  - "미디어 분석 중..."
  - "장면 편집 중..."
  - "음악 합성 중..."
- 필름 릴 회전 애니메이션 (시그니처)
- 완료 시 자동으로 생성된 영화 상세 페이지 이동

---

### Week 8-9: AI 큐레이션 UI (Day 36-45)

- Grok 분위기 옵션 UI 완성
- 생성된 영화 미리보기 + 재생성 옵션
- "이번 주의 추천" home 섹션 추가
- 알림 센터 UI 초안

---

## Phase 4: 다듬기 + 배포 (Week 10-12)

### Week 10: 성능 + 접근성

- 이미지 lazy loading + IntersectionObserver
- 비디오 poster 이미지 우선 로딩
- 접근성: aria-label, 키보드 네비게이션
- Lighthouse 점수 90+ 목표

### Week 11: PWA + 배포

- `manifest.json` 작성 (홈 화면 설치)
- Service Worker (오프라인 첫 화면)
- Vercel/Netlify 배포
- Open Graph 메타 태그

### Week 12: 온보딩 + 정식 출시

- 첫 방문 온보딩 투어 (tooltip 순서)
- 할머니용 그림 가이드 페이지
- UI 버그 픽스 라운드

---

## 파일 구조 (완성 목표)

```
frontend/
├── pages/
│   ├── landing.html      ✅ 완료
│   ├── login.html        ✅ 완료
│   ├── signup.html       ✅ 완료
│   ├── home.html         ✅ live API 연동 완료
│   ├── mypage.html       ⬜ Day 6-7
│   ├── movie-detail.html ⬜ Day 8-10
│   ├── upload.html       ⬜ Week 3
│   ├── player.html       ⬜ Week 5
│   ├── feedback.html     ⬜ Week 5
│   ├── 404.html          ⬜ Week 6
│   └── grok-status.html  ⬜ Week 7
├── scripts/
│   ├── api.js            ✅ 완료
│   └── auth.js           ✅ 완료
├── styles/
│   └── design-tokens.css ✅ 완료
└── mock-data/
    └── movies.json       ✅ (API 실패 시 fallback)
```

---

## 충돌 방지 체크리스트

- [ ] `frontend/` 외 폴더 수정 금지
- [ ] 백엔드 응답 형식 가정 금지 → 항상 `json.success`, `json.data`, `json.error.code` 기준
- [ ] `design-tokens.css` 변수 100% 사용 (직접 색상값 금지)
- [ ] 차가운 검정 `#000` 금지 → `--bg-deep: #0A0705`
- [ ] Netflix 빨강 금지 → `--accent-wine: #B91C3C`
- [ ] 12px 초과 border-radius 금지
- [ ] 300ms 미만 애니메이션 금지
- [ ] mock 데이터 삭제 금지 (API 실패 fallback으로 유지)

---

## Codex에게 필요한 백엔드 요청

현재 없음 (Day 1-3 완료 상태로 아래 엔드포인트 모두 사용 가능).  
다음 필요 시점:
- Day 8: `GET /api/movies/{movie_id}` 상세 응답에 `related_movies` 포함 여부 확인
- Week 5: `GET /api/feedbacks/family` (가족 전체 피드백 타임라인) 구현 요청
- Week 7: Grok API 통합 여부 확인

---

*최종 업데이트: 2026-06-08*

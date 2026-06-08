# MemoryFlix 프론트엔드 작업 타이밍 & 프롬프트 가이드

> **목적:** 소연이 Codex 백엔드 작업과 Claude 프론트엔드 작업을 언제 어떻게 요청해야 하는지 한눈에 보기
> **원칙:** Codex와 Claude는 항상 병렬 작업. 기다리지 않는다.

---

## 전체 타임라인 한눈에 보기

```
지금      ┌─ Codex: codex-day2-prompt.md 실행 (Day 6-10)
(Week 2)  └─ Claude: upload.html UI 초안 시작

Week 3    ┌─ Codex: codex-week3-prompt.md (FFmpeg, 청크 업로드, EXIF)
          └─ Claude: upload.html 완성 + 진행률 UI

Week 4    ┌─ Codex: codex-week4-prompt.md (Feedbacks, 관련 영화)
          └─ Claude: movie-detail 피드백 편지지 완성

Week 5    ┌─ Codex: 비디오 스트리밍 + 가족 피드백 타임라인 API
          └─ Claude: player.html + feedback.html

Week 6    ┌─ Codex: 에러 로깅, Rate limiting, DB 백업
          └─ Claude: 전체 모바일 최적화 + 할머니 모드

Week 7-9  ┌─ Codex: Grok API 통합
          └─ Claude: AI 영화 생성 UI
```

---

## Phase 1: 지금 바로 (Week 2 — Day 6-10)

### Codex 할 일 (지금 바로 실행)
**파일:** `codex-day2-prompt.md` (이미 있음)

```
👉 Codex에게 전달할 메시지:
"codex-day2-prompt.md 파일 읽고 Day 6-10 백엔드 작업 진행해줘.
Members, Movies/home, Media upload, Likes, Tags 13개 엔드포인트야."
```

### Claude 할 일 (Codex 작업하는 동안 병렬로)

**Day 6-7 동안 → upload.html 요청**

```
[MemoryFlix - upload.html]

CLAUDE.md 디자인 시스템 100% 사용.
api.js, auth.js 이미 있어. import해서 써줘.

WHAT: frontend/pages/upload.html — 사진/영상 업로드 페이지

WHY: 사용자 감정 = "우리 추억을 이 영화관에 담는 첫 순간"
     설레고 특별한 느낌. 흘려보내는 게 아니라 소중히 올리는 느낌.

HOW (섹션 순서):
  1. 드래그 앤 드롭 존
     - 필름 프레임 테두리 (16mm 스타일)
     - "사진과 영상을 여기에 놓아주세요" 한글 안내
     - 클릭해서 파일 선택도 가능
  2. 선택한 파일 미리보기 그리드
     - 사진: 썸네일 이미지
     - 영상: 재생 아이콘 오버레이
     - 각 파일에 X 버튼 (제거)
  3. 업로드 버튼
     - "추억 올리기" (업로드 중: 필름 릴 회전 애니메이션)
  4. 업로드 진행률 (파일별 프로그레스 바)

Bold 포인트: 드래그 앤 드롭 존을 시네마틱하게 — 영화 필름 테두리 장식

CONSTRAINT:
  - POST /api/media/batch-upload 연동
  - 실제 업로드는 백엔드 완성 후 연결. 지금은 UI만 + mock 진행률
  - jpg/png/heic, mp4/mov/webm만 허용 (클라이언트 검증)
  - 파일 최대 개수 20개 (초과 시 안내 메시지)
  - 모바일: <input capture="environment"> 카메라 버튼 추가
  - design-tokens.css 변수만 사용
  - 할머니 모드 고려 (큰 글씨 전환 시 텍스트 깨지지 않게)
```

---

**Day 8 (시드 데이터 완성 후) → 통합 테스트 요청**

```
[MemoryFlix - 통합 확인 요청]

백엔드 Day 2가 완료됐어.
시드 데이터도 넣었어 (김씨네 가족 + 30개 영화).

다음을 확인해줘:
1. home.html이 실제 API 데이터로 9개 섹션 보이는지
2. movie-detail.html에서 영화 카드 클릭 시 상세 페이지로 이동하는지
3. mypage.html에서 가족 구성원이 실제로 표시되는지
4. 큰 글씨 모드 토글이 PATCH /api/members/me로 저장되는지

각각 문제 있으면 수정해줘.
```

---

## Phase 2: Week 3 (Day 11-15)

### Codex 할 일
**파일:** `codex-week3-prompt.md`

```
👉 Codex에게 전달할 메시지:
"codex-week3-prompt.md 읽고 Week 3 미디어 처리 작업 시작해줘.
FFmpeg 썸네일, EXIF 파싱, 청크 업로드 순서로 진행해줘."
```

### Claude 할 일 (병렬)

**Day 11 시작 → upload.html 완성 + API 연동 요청**

```
[MemoryFlix - upload.html API 연동]

upload.html UI는 만들어져 있어.
백엔드 POST /api/media/batch-upload가 작동 중이야.

이제 실제 API 연동해줘:
1. 파일 선택 시 FormData로 묶어서 POST /api/media/batch-upload 호출
2. 파일별 진행률 표시 (XHR의 upload.onprogress 이벤트)
3. 업로드 성공 시 라이브러리 목록 갱신
4. 실패한 파일 개별 표시 (재시도 버튼)
5. 에러 코드별 한국어 안내:
   - FILE_TOO_LARGE: "파일이 너무 커요 (영상 500MB / 사진 20MB 이하)"
   - UNSUPPORTED_FORMAT: "지원하지 않는 형식이에요"

api.js의 media.batchUpload() 함수 사용.
XHR 대신 fetch는 progress 이벤트가 없으니 XHR 사용.
```

**Day 13 → 업로드 진행률 UI 완성 요청**

```
[MemoryFlix - 업로드 진행률 UI]

upload.html에 업로드 진행률 UI를 추가해줘.

구현:
1. 전체 진행률 바 (상단, 와인레드 → 골드 색상)
2. 파일별 프로그레스 바 (각 카드 하단)
3. 필름 릴 회전 애니메이션 (업로드 중)
   - CSS animation, 순수 CSS로 구현
   - 필름 구멍이 있는 원형 릴 모양
4. 단계별 상태 텍스트:
   - "파일 확인 중..."
   - "서버에 전송 중... (45%)"
   - "처리 중..." (서버 FFmpeg 처리)
   - "완료!"
5. 완료 후 home.html로 자동 이동 (3초 후)

디자인: 속도감보다 차분한 느낌. 느린 애니메이션.
```

---

## Phase 3: Week 4 (Day 16-20)

### Codex 할 일
**파일:** `codex-week4-prompt.md`

```
👉 Codex에게 전달할 메시지:
"codex-week4-prompt.md 읽고 Week 4 Feedbacks 시스템 구현해줘.
피드백 CRUD, 음성 업로드, 관련 영화 추천 순서야.
이게 MemoryFlix 핵심 차별화 기능이야."
```

### Claude 할 일 (병렬)

**Day 16 시작 → movie-detail 피드백 완성 요청**

```
[MemoryFlix - movie-detail.html 피드백 완성]

movie-detail.html의 피드백 섹션을 완성해줘.

백엔드 API가 이제 작동 중이야:
- GET /api/movies/{id}/feedbacks
- POST /api/movies/{id}/feedbacks
- DELETE /api/feedbacks/{id}

현재 편지지 UI는 있어. 이걸 실제로 연동해줘:

1. 페이지 진입 시 GET 피드백 목록 로드
2. 피드백 보내기 버튼 → POST 호출 → 목록 즉시 갱신
3. 내 피드백에만 삭제 버튼 (confirm 다이얼로그)
4. 빈 상태 UI: "아직 편지가 없어요. 첫 번째로 마음을 전해보세요."
5. 에러: EMPTY_CONTENT → "내용을 입력해 주세요" 인라인 메시지

추가 개선:
- 피드백 제출 후 편지지가 살짝 접혔다 펼쳐지는 애니메이션
- 새 피드백이 목록 맨 아래 부드럽게 추가되는 효과
```

**Day 19 → 관련 영화 섹션 요청**

```
[MemoryFlix - movie-detail.html 관련 영화 섹션]

movie-detail.html 하단에 "이런 영화도" 섹션 추가해줘.

백엔드가 이제 GET /api/movies/{id} 응답에
related_movies 배열 (최대 5개 MovieSummary)을 포함해.

구현:
1. 영화 상세 하단에 "이런 영화도" 가로 스크롤 섹션
2. home.html의 poster-card 컴포넌트와 동일한 스타일
3. related_movies 비어있으면 섹션 숨기기
4. 카드 클릭 시 해당 영화 상세로 이동

레이아웃: 본문 하단 풀 위드, 패딩 맞추기
```

**Day 20 → 음성 녹음 UI 요청 (선택)**

```
[MemoryFlix - movie-detail.html 음성 녹음 UI (선택)]

할머니를 위한 음성 코멘터리 녹음 버튼 추가해줘.
편지지 하단에 "음성으로 전하기" 버튼.

구현 (최소한):
1. 마이크 버튼 클릭 → MediaRecorder API로 녹음 시작
2. 녹음 중 파형 애니메이션 (간단한 CSS 애니메이션)
3. 중지 버튼 → 녹음 완료
4. 완료 후 POST /api/media/upload/audio → audio_url 받기
5. 피드백 제출 시 audio_url 포함

주의:
- 브라우저가 마이크 권한 없으면 graceful fallback (텍스트만)
- iOS Safari 호환 (MediaRecorder 지원 확인)
- 너무 복잡하면 이번엔 UI만, 실제 API 연동은 Week 5로
```

---

## Phase 4: Week 5 (Day 21-25)

### Codex 할 일

```
👉 Codex에게 전달할 메시지:

"다음 작업 순서대로 진행해줘:

## Day 21: 비디오 스트리밍 Range Request
FastAPI에서 대용량 영상 파일 Range Request 지원.
브라우저가 seek(특정 시간으로 이동) 할 수 있어야 해.

구현:
GET /api/movies/{movie_id}/stream
- Accept-Range: bytes 지원
- 206 Partial Content 응답
- 로컬 파일 + S3 URL 둘 다 지원

## Day 23: 가족 전체 피드백 타임라인
GET /api/feedbacks/family (Week 4 프롬프트에 이미 정의됨)
Week 4에서 구현 못 했으면 이번에.

## Day 24: 이어보기 API
GET /api/movies/{movie_id}/resume
- 내가 마지막으로 본 watched_seconds 반환
- 없으면 0 반환

## Day 25: 검색 API
GET /api/movies/search?q=제주&page=1&size=10
- 영화 제목 + 설명 + 태그 + 장소 검색
- MySQL FULLTEXT 또는 LIKE '%q%'
- 가족 격리 필수"
```

### Claude 할 일 (병렬)

**Day 21 → player.html 요청**

```
[MemoryFlix - player.html]

CLAUDE.md 디자인 시스템 사용.
api.js, auth.js import해서 써줘.

WHAT: frontend/pages/player.html — 풀스크린 비디오 플레이어

WHY: 사용자 감정 = "작은 가족 극장에 혼자 앉아 있는 느낌"
     Netflix처럼 빠르게 다음으로 넘기는 게 아니라,
     지금 이 순간에 머무르는 느낌.

HOW:
  1. Plyr 또는 Video.js 라이브러리 사용 (CDN으로)
  2. 영화 ID를 URL 파라미터로 받아 GET /api/movies/{id} 호출
  3. 시네마틱 컨트롤 (3초 후 자동 숨김)
  4. 재생 시 POST /api/movies/{id}/view 호출
  5. 영화 끝나기 10초 전 다음 related 영화 카드 표시

URL 구조: player.html?id=42

CONSTRAINT:
  - 풀스크린 기본 진입
  - iOS Safari 호환 (autoplay 정책 주의)
  - ESC 또는 뒤로가기 → movie-detail.html?id=42 로 이동
  - 컨트롤 숨김 시 커서도 숨기기
```

**Day 23 → feedback.html 요청**

```
[MemoryFlix - feedback.html]

CLAUDE.md 디자인 시스템 사용.
api.js, auth.js import해서 써줘.

WHAT: frontend/pages/feedback.html — 가족 전체 피드백 타임라인

WHY: 사용자 감정 = "가족 다이어리를 한 장 한 장 넘기는 느낌"
     할머니가 손녀에게 쓴 편지를 다시 읽는 것처럼.

HOW:
  1. 시간순 피드백 카드 목록 (최신 → 오래된 순)
  2. 각 카드:
     - 영화 포스터 썸네일 (좌측)
     - 영화 제목 + 날짜
     - 피드백 내용 (Gowun Batang 폰트)
     - 작성자 이름 + 역할 (예: 할머니)
     - 상대 시간 ("3일 전")
  3. 무한 스크롤 또는 "더 보기" 버튼
  4. 영화 포스터 클릭 → movie-detail.html 이동

API: GET /api/feedbacks/family

CONSTRAINT:
  - 가족 피드백이 없을 때: "아직 편지가 없어요" 빈 상태
  - 로딩 스켈레톤 (카드 3개)
  - 모바일에서 포스터 썸네일 작게 (60px)
```

---

## Phase 5: Week 6 — 베타 출시 전 폴리시 (Day 26-30)

### Claude 작업 (Codex 작업과 무관하게 독립적으로)

**Day 26-27: 모바일 최적화 + 할머니 모드 전체 점검**

```
[MemoryFlix - 전체 모바일 최적화]

모든 페이지를 375px 화면에서 테스트하고 깨지는 부분 수정해줘.

점검 대상:
- home.html: 캐러셀 카드 크기, 섹션 타이틀 크기
- movie-detail.html: 히어로 타이틀, 사이드 컬럼 모바일
- mypage.html: 티켓 컴포넌트, 구성원 그리드
- upload.html: 드롭존, 파일 그리드
- login.html / signup.html: 폼 여백

추가:
- 모든 페이지에서 큰 글씨 모드 (large-text class) 토글 시
  레이아웃이 깨지지 않는지 확인
- design-tokens.css에 .large-text 오버라이드 추가:
  { --text-body: 20px; --text-small: 16px; --text-tiny: 14px; }
```

**Day 28: 빈 상태 디자인**

```
[MemoryFlix - 빈 상태 페이지들]

다음 빈 상태 UI를 시네마틱하게 만들어줘:

1. home.html — 영화 0개
   메시지: "아직 우리 가족 영화가 없어요"
   서브: "첫 번째 추억을 올려볼까요?"
   CTA: "사진/영상 올리기" → upload.html

2. feedback.html — 피드백 0개
   메시지: "아직 가족의 편지가 없어요"
   서브: "영화를 보고 가족에게 마음을 전해보세요"
   CTA: "영화 보러 가기" → home.html

3. mypage.html — 가족 구성원 1명 (나 혼자)
   메시지: "아직 혼자 계시네요"
   서브: "초대 코드로 가족을 불러보세요"
   → 초대 코드 섹션으로 자동 스크롤

디자인: 텍스트 + MemoryFlix 스타일 SVG 일러스트 (간단한 필름 아이콘 등)
이모지 사용 금지. 한국어 우선.
```

**Day 29: 에러 페이지**

```
[MemoryFlix - 404.html 에러 페이지]

WHAT: frontend/pages/404.html

메시지: "이 필름은 상영이 끝났습니다"
서브 (영어 이탤릭): "The reel has run out"
설명: "찾으시는 페이지가 없거나 이동됐어요"
CTA: "홈으로" 버튼

디자인 포인트:
- 빈 영화 스크린 느낌
- 필름 끝부분이 빠져나오는 애니메이션 (CSS only)
- 와인레드 글로우 텍스트

500 에러는 메시지만 바꿔서 같은 디자인:
"영화관이 잠시 쉬는 중입니다" / "Back in a moment"
```

---

## Phase 6: Week 7-9 — Grok AI 영상 생성

### Codex 할 일
별도 프롬프트 작성 예정 (Week 7 시작 전)

### Claude 할 일

**Week 7 시작 → AI 영화 만들기 UI 요청**

```
[MemoryFlix - Grok 영상 생성 UI]

upload.html에 "AI 영화 만들기" 섹션 추가해줘.

백엔드 API:
- POST /api/grok/generate — 작업 큐 등록
- GET /api/grok/jobs/{id} — 진행 상태 폴링

구현:
1. 업로드 완료된 미디어 선택 (체크박스 그리드)
   최소 3개 선택 필수
2. 분위기 선택 (5개 옵션 카드)
   - warm: 따뜻한 가족 영화 (기본)
   - nostalgic: 그리운 추억
   - playful: 신나고 재밌는
   - cinematic: 영화 같은
   - quiet: 잔잔한
3. 추가 프롬프트 입력 (선택)
   플레이스홀더: "할머니가 환하게 웃는 장면을 강조해줘"
4. "AI 영화 만들기" 버튼

grok-status.html (신규 페이지):
1. 작업 ID를 URL 파라미터로 받아 폴링
2. 필름 릴 회전 애니메이션
3. 단계별 메시지 (pending → processing → completed)
4. 완료 시 자동으로 movie-detail.html로 이동
```

---

## 전체 진행 상황 체크리스트

### 현재까지 완료 (2026-06-08)
- [x] `frontend/scripts/api.js` — 공통 API 클라이언트
- [x] `frontend/scripts/auth.js` — 로그인 상태 관리
- [x] `frontend/pages/landing.html` — 랜딩 페이지
- [x] `frontend/pages/home.html` — live API 연동
- [x] `frontend/pages/login.html` — 로그인
- [x] `frontend/pages/signup.html` — 가입 (2-탭)
- [x] `frontend/pages/mypage.html` — 프로필 + 초대코드 + 구성원
- [x] `frontend/pages/movie-detail.html` — 상세 + 피드백 편지지

### 다음 프론트엔드 작업 (우선순위 순)
- [ ] `upload.html` (Week 3 병렬)
- [ ] `movie-detail.html` 피드백 API 연동 (Week 4)
- [ ] `movie-detail.html` 관련 영화 섹션 (Week 4)
- [ ] `player.html` (Week 5)
- [ ] `feedback.html` (Week 5)
- [ ] 전체 모바일 최적화 (Week 6)
- [ ] 빈 상태 디자인 (Week 6)
- [ ] `404.html` (Week 6)
- [ ] Grok UI (Week 7)
- [ ] `grok-status.html` (Week 7)

---

## 요약: 언제 무엇을 Codex에게 요청하는가

| 시점 | Codex 프롬프트 파일 | 트리거 조건 |
|------|-------------------|-----------|
| **지금** | `codex-day2-prompt.md` | Day 1 백엔드 완료 확인 후 즉시 |
| **Week 3 시작** | `codex-week3-prompt.md` | Day 2 모든 테스트 PASS 후 |
| **Week 4 시작** | `codex-week4-prompt.md` | Week 3 업로드 실제 작동 확인 후 |
| **Week 5** | (직접 메시지) | Week 4 feedbacks CRUD 작동 확인 후 |
| **Week 7** | (별도 작성 예정) | 베타 가족 피드백 수렴 후 |

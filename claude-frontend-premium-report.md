# Claude Frontend Premium Report

## 완료한 작업

- [x] `api.js` — `movies.search()`, `movies.stream()`, `movies.resume()` 추가
- [x] `api.js` — `feedbacks.family()` 추가
- [x] `upload.html` 신규 제작 (drag & drop, XHR 진행률, 20개 제한, 결과 분리)
- [x] `player.html` 신규 제작 (Plyr 영상 플레이어, 이어보기 배너, view 주기 저장, 다음 영화 UI)
- [x] `feedback.html` 신규 제작 (가족 편지 타임라인, 날짜별 그룹, 멤버 필터, 페이지네이션)
- [x] `home.html` — 검색 오버레이 UI 추가 (단축키 Cmd+K, debounce 320ms, 키보드 접근)
- [x] `movie-detail.html` — 관련 영화 섹션 추가 (5개 그리드, poster fallback)

## 수정/생성한 파일

| 파일 | 상태 |
|------|------|
| `frontend/scripts/api.js` | 수정 (search, stream, resume, feedbacks.family 추가) |
| `frontend/pages/upload.html` | 신규 생성 |
| `frontend/pages/player.html` | 신규 생성 |
| `frontend/pages/feedback.html` | 신규 생성 |
| `frontend/pages/home.html` | 수정 (검색 버튼 + 오버레이 + CSS + JS) |
| `frontend/pages/movie-detail.html` | 수정 (관련 영화 섹션 CSS + HTML + JS) |

## 연동한 API

| 페이지 | API |
|--------|-----|
| `upload.html` | `POST /api/media/upload` (XHR) |
| `player.html` | `GET /api/movies/{id}`, `GET /api/movies/{id}/stream`, `GET /api/movies/{id}/resume`, `POST /api/movies/{id}/view` |
| `feedback.html` | `GET /api/feedbacks/family`, `GET /api/members` |
| `home.html` | `GET /api/movies/search?q=...` |
| `movie-detail.html` | `movie.related_movies[]` (detail 응답에 포함) |

## 디자인 포인트

### upload.html
- 필름 프레임 코너 장식 (CSS `::before/::after` + `.corner-br/.corner-bl`)
- 드래그 오버 시 gold border + 배경 미묘하게 변화
- 필름 릴 스피너 (업로드 중, `reelSpin` 애니메이션, 역방향 두 번째 릴)
- 고령 사용자 안내 문구: "할머니, 할아버지도 아래 버튼으로 쉽게 올릴 수 있어요"

### player.html
- 전체 화면 시네마 레이아웃 (100vw × 100vh), 순수 검정 배경
- UI 자동 숨김 3초 타이머 (mousemove/touchstart 시 재표시)
- 이어보기 배너: "3분 22초부터 이어볼 수 있어요" 형식
- Plyr 커스텀 색상: `--plyr-color-main: var(--accent-wine)`
- 다음 영화 오버레이: 영상 종료 시 하단 오른쪽 슬라이드인

### feedback.html
- 타임라인 세로선 (gradient fade 처리)
- 날짜별 구분선 + 원고지 배경 패턴
- 멤버별 컬러 dot (6색 순환)
- 영화 썸네일 + 제목 클릭 시 movie-detail로 이동

### home.html 검색
- `Cmd+K` / `Ctrl+K` 단축키 지원
- ESC 또는 오버레이 배경 클릭으로 닫기
- debounce 320ms (입력 중 불필요한 요청 방지)
- 결과 항목 키보드 탭 접근 가능

## 접근성/모바일 확인

- `upload.html`: `role="button"`, tabindex, keydown Enter/Space 드롭존 트리거
- `player.html`: `aria-label` 뒤로가기 버튼, ESC 키 뒤로가기
- `feedback.html`: `aria-live="polite"` 없음 (타임라인), 빈 상태 명확
- 검색 오버레이: `role="dialog"`, `aria-modal="true"`, `aria-label`
- 모든 페이지 `prefers-reduced-motion` 대응 (`animation-duration: .01ms`)
- `upload.html` 모바일: `grid-template-columns: repeat(3, 1fr)` — 375px 깨짐 없음
- `player.html` iOS: `playsinline` 속성 추가

## 남은 위험 또는 Codex 요청

### Codex 백엔드 필요 항목

| 기능 | 엔드포인트 | 현재 상태 | 필요 시점 |
|------|-----------|-----------|-----------|
| 검색 | `GET /api/movies/search?q=` | 미구현 추정 | home.html 검색 즉시 사용 |
| 스트리밍 | `GET /api/movies/{id}/stream` | 미구현 추정 | player.html 사용 |
| 이어보기 | `GET /api/movies/{id}/resume` | 미구현 추정 | player.html 사용 |
| 관련 영화 | `movie.related_movies[]` in detail | Codex Week 4 Day 19 예정 | movie-detail.html에서 사용 |
| 가족 피드백 타임라인 | `GET /api/feedbacks/family` | Codex Week 4 Day 23 예정 | feedback.html에서 사용 |

> `player.html`은 `stream` API 없이는 실제 재생 불가. Codex에게 Week 3 이내 구현 요청 권장.

## 다음 추천 작업

1. **Codex에게 전달**: `GET /api/movies/search`, `GET /api/movies/{id}/stream`, `GET /api/movies/{id}/resume` 구현 요청
2. **실기기 테스트**: 실제 가족에게 `upload.html`로 사진 업로드 테스트 (Day 15 플랜 참고)
3. **음성 피드백 UI** (Day 20): `movie-detail.html`에 마이크 버튼 추가 — Codex Week 4 `POST /api/media/upload/audio` 완료 후
4. **mypage.html 통계 섹션**: `GET /api/members/me/stats` 응답으로 시청 기록 시각화
5. **Grok AI 타이틀 생성 UI**: Grok 통합은 Week 7 — 지금은 `movie-detail.html`에 placeholder만 유지

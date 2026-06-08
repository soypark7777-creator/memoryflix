# Claude Code 프론트엔드 다음 작업계획

작성일: 2026-06-08  
최종 업데이트: 2026-06-08 (세션 2)

## 현재 완료 상태

| 페이지 | 상태 | 비고 |
|---|---|---|
| `home.html` | ✅ 완료 | 검색 오버레이, 호버 플레이 오버레이, 빈 상태 CTA, resume 섹션 player 연결 |
| `upload.html` | ✅ 완료 | 청크 업로드 버그 수정, 라이브러리 브라우저 추가 |
| `player.html` | ✅ 완료 | query-token 스트리밍, resume, 30초 view 저장 |
| `feedback.html` | ✅ 완료 | 음성 피드백 녹음/업로드/재생 |
| `movie-detail.html` | ✅ 완료 | 좋아요 토글, 태그 chips, 피드백 삭제, 관련 영화, 피드백 페이지네이션 |
| `mypage.html` | ✅ 완료 | Grok Job 목록, generate 연결, 시청 기록 블록 추가 |
| `generate.html` | ✅ 완료 | AI 영화 생성 폼, 진행률 polling, 완료 후 3초 카운트다운 자동 이동 |
| `landing.html` | ✅ 완료 | 로그인 유저 자동 홈 이동, nav "로그인" → login.html 수정 |
| `login.html` | ✅ 완료 | 이메일/비밀번호 검증, 에러 코드별 메시지, redirect 파라미터 |
| `signup.html` | ✅ 완료 | 새 가족 만들기 + 초대 코드 가입, 완전한 폼 검증 |
| `api.js` | ✅ 완료 | `feedbacks()` 페이지네이션, `movies.history()` 추가 |

---

## 남은 작업

### Priority 1. E2E 흐름 smoke test (브라우저 직접 확인 필요)

체크리스트 (PM이 브라우저에서 확인):
- [ ] `signup.html` → 가족 생성 → `home.html` 진입
- [ ] `upload.html` → 사진/영상 업로드 → 라이브러리에 표시
- [ ] `generate.html` → 폼 제출 → 진행률 0→100% → 3초 후 `movie-detail.html` 이동
- [ ] `movie-detail.html` → 재생 버튼 → `player.html` 재생
- [ ] `movie-detail.html` → 피드백 작성 + 음성 녹음 → 전송 → 목록 갱신
- [ ] `mypage.html` → 시청 기록 섹션 표시 (API 없으면 graceful fallback)
- [ ] `home.html` → 검색 → 결과 클릭 → movie-detail 이동
- [ ] `title_hint="fail"` → failed 상태 UI 확인

---

### Priority 2. Codex에 요청할 API (프론트 연결 중 발견)

| 항목 | 이유 | 우선순위 |
|---|---|---|
| `GET /movies/history` | mypage 시청 기록 블록 | 높음 |
| stub movie에 `video_url` 포함 여부 | player에서 재생 가능한지 확인 | 높음 |
| home API에 `resume`/`continue_watching` 섹션 키 | 이어보기 섹션 player 자동 연결 | 중간 |
| `GET /movies/{id}/related` | movie-detail 관련 영화 섹션 | 낮음 (현재 `movie.related_movies` 필드 있으면 자동 렌더링) |
| `DELETE /feedbacks/{id}` 권한 처리 확인 | 본인 피드백만 삭제 | 낮음 |

---

### Priority 3. 공통 UX 개선 (선택)

- **Toast 컴포넌트 추출**: 현재 각 페이지마다 다른 `.toast` CSS + `showToast()` 구현 → `shared/toast.js`로 추출
  - 영향 범위: movie-detail.html, mypage.html, upload.html, feedback.html
  - 작업량: 중간 (단순 추출이지만 모든 페이지 수정 필요)
  
- **로딩 스피너 일관성**: 일부 페이지만 `spinner` 구현 → 공통 처리 필요

- **접근성**: `aria-live="polite"` 영역 추가 (피드백 목록 업데이트 시 스크린 리더 알림)

---

## 작업 원칙 (재확인)

- `frontend/` 폴더만 수정
- `backend/`는 Codex 담당 — API 이슈 발견 시 위 Priority 2 테이블에 기록
- `shared/api-spec.md`는 읽기 전용
- 항상 `json.success`, `json.data`, `json.error.code` 기준으로 처리
- mock 데이터는 API 실패 시 fallback으로 유지
- MemoryFlix 디자인 토큰 (`--accent-wine`, `--accent-gold`, `--bg-deep` 등) 일관 적용

# MemoryFlix 다음 작업 해야 할 사항

작성일: 2026-06-08

기준 문서:

- `message-to-claude.md`
- `claude-grok-mock-worker-note.md`
- `sprint-plan.md`
- `next-work-plan.md`

## 1. 지금 가장 먼저 해야 할 일

### 1순위. Claude Code: `generate.html` 전체 흐름 연결

Mock Grok Worker가 준비되었으므로, 이제 프론트에서 AI 생성 흐름을 실제로 끝까지 확인해야 합니다.

작업:

- 미디어 3개 이상 선택
- `title_hint` 입력
- mood 선택
- additional prompt 입력
- `POST /api/grok/generate`
- 반환된 `job_id` 저장
- `GET /api/grok/jobs/{job_id}`를 3-5초 간격으로 polling
- `progress_percent`를 진행률 UI에 표시
- `status === "completed"`이고 `result_movie_id`가 있으면 영화 상세 페이지로 이동
- `title_hint === "fail"`로 실패 케이스 UI 확인

완료 기준:

- 진행률이 20%, 40%, 60%, 80%, 100%로 올라가는 것이 보임
- completed 상태에서 `movie-detail.html?id={result_movie_id}`로 이동 가능
- failed 상태에서 실패 메시지 표시
- 관리자 PATCH API 없이도 전체 흐름 테스트 가능

### 2순위. Claude Code: 음성 피드백 UI 최종 연결

작업:

- `MediaRecorder`로 녹음
- `FormData` field명을 반드시 `audio`로 사용
- `POST /api/movies/{movie_id}/feedbacks/audio`
- 응답 `data.audio_url`을 기존 피드백 생성 API에 연결
- 피드백 목록과 가족 타임라인에서 `<audio src>`로 재생

완료 기준:

- 녹음 가능
- 업로드 가능
- 저장 가능
- 다시 들어와도 오디오 재생 가능

### 3순위. Claude Code: 사진관/라이브러리 작품 관리 UI

작업:

- 업로드 화면의 라이브러리 작품 카드에서 수정/삭제가 쉽게 보이도록 정리
- 삭제 버튼은 실수 방지를 위해 confirm 사용
- 수정은 우선 촬영일 수정부터 제공
- 업로드 후 라이브러리 자동 갱신
- 삭제/수정 후 summary 자동 갱신

완료 기준:

- 작품 추가: 업로드로 가능
- 작품 수정: 촬영일 수정 가능
- 작품 삭제: 라이브러리에서 삭제 가능
- 모바일에서도 버튼이 겹치지 않음

## 2. Codex가 바로 해야 할 일

### 1순위. 사진관/미디어 관리 API 검증 마무리

현재 진행 중인 보강 사항:

- `PATCH /api/media/{media_id}`
- `DELETE /api/media/{media_id}`
- `frontend/scripts/api.js`의 `media.update`, `media.remove`
- `upload.html` 라이브러리 카드 수정/삭제 버튼

해야 할 일:

- 미디어 테스트 재실행
- 전체 테스트 재실행
- 백엔드 서버 재시작
- Claude에게 새 API 연결 포인트 전달

완료 기준:

- `python -m pytest tests/test_media_upload.py -v` 통과
- `python -m pytest` 통과
- 프론트 `upload.html`에서 라이브러리 카드 수정/삭제 가능

### 2순위. Mock Grok Worker 유지 및 실제 worker 준비

이미 완료:

- Mock worker startup task
- 5초마다 pending/processing Job 처리
- 20%씩 progress 증가
- 100%에서 stub movie 생성
- `title_hint === "fail"` 실패 처리

다음 작업:

- 실제 xAI/Grok API client 인터페이스 설계
- FFmpeg 합성 service 인터페이스 설계
- mock worker와 real worker를 설정으로 전환 가능하게 분리
- 생성 결과 poster/video URL 저장 구조 설계

### 3순위. 문서 동기화

프론트 연결이 안정화된 뒤 다음 문서를 정리합니다.

- `shared/api-spec.md`
- `message-to-claude.md`
- `next-work-plan.md`

지금은 개발 속도를 위해 `message-to-claude.md`, `claude-grok-mock-worker-note.md`, `next-work-plan.md`를 우선 기준으로 사용합니다.

## 3. PM 확인 순서

1. 새 가족 생성
2. 로그인
3. 사진/영상 업로드
4. 업로드 화면 라이브러리에서 작품 수정/삭제
5. 영화 상세에서 텍스트 피드백 작성
6. 영화 상세에서 음성 피드백 녹음/저장/재생
7. generate 화면에서 AI 영화 생성 요청
8. 진행률 100% 도달 확인
9. 생성된 stub movie 상세 페이지 이동 확인
10. `title_hint=fail` 실패 UI 확인

## 4. Claude Code에게 바로 줄 요약

```md
Claude, 다음 작업은 프론트 실제 흐름 완성입니다.

1. generate.html
- `POST /api/grok/generate`
- `GET /api/grok/jobs/{job_id}` polling
- progress_percent 표시
- completed + result_movie_id이면 `movie-detail.html?id=...` 이동
- title_hint를 "fail"로 넣으면 failed UI 테스트 가능

2. 음성 피드백
- `POST /api/movies/{movie_id}/feedbacks/audio`
- FormData field명은 반드시 `audio`
- 응답 `data.audio_url`을 기존 피드백 생성 API에 전달
- `<audio src>`로 재생

3. 사진관/라이브러리 작품 관리
- 업로드 화면 라이브러리에서 작품 수정/삭제 버튼 확인
- 수정은 촬영일 변경부터
- 삭제 후 summary와 grid 자동 갱신

4. 주의
- backend 수정 금지
- 필요한 API 변경은 Codex에게 요청
- 실패 응답은 `json.error.code` 기준으로 처리
```

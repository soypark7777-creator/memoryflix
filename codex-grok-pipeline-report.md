# Codex Grok Pipeline 작업 보고서

작성일: 2026-06-08

## 완료한 작업

### 1. 프론트 연동 차단 API 보강

- `GET /api/movies/history?page=1&size=8`
  - 최근 시청 기록을 영화별 최신 1건으로 중복 제거해 반환
  - 응답 필드: `items[].movie`, `items[].progress_sec`, `items[].watched_at`

- `GET /api/movies/{movie_id}/related`
  - 기존 추천 서비스를 재사용
  - 같은 가족의 관련 영화 최대 4개 반환
  - 카드 표시용 `created_at` 포함

- `GET /api/home/sections`
  - 기존 `GET /api/movies/home`과 같은 응답 구조
  - 이어보기 섹션 key: `resume`
  - `resume` 영화 항목에는 `progress_sec` 포함 가능

### 2. Mock Grok Worker 보강

- 완료된 Grok job이 생성하는 stub movie에 프론트 필요 필드를 추가
  - `description`
  - `video_url`
  - `duration_sec`
  - `grok_generated`
  - `grok_job_id`
  - `created_by`

- 실패 테스트는 기존대로 유지
  - `title_hint=fail`이면 `status=failed`

### 3. 실제 Grok pipeline 전환 기반 추가

- worker 전환 설정 추가
  - `.env`
  - `.env.example`
  - `GROK_WORKER_MODE=mock`

- 신규 골격 파일 추가
  - `backend/app/services/grok_worker_base.py`
  - `backend/app/services/grok_worker_mock.py`
  - `backend/app/services/grok_worker_real.py`
  - `backend/app/services/grok_worker_runtime.py`
  - `backend/app/services/grok_ai_client.py`
  - `backend/app/services/ffmpeg_service.py`

현재 `real` 모드는 골격만 있으며, 실제 xAI/FFmpeg 호출은 아직 연결하지 않았습니다.

### 4. DB 마이그레이션

- 신규 Alembic revision: `20260608_0005_grok_movie_link.py`
- `movies.grok_job_id` 컬럼 및 인덱스 추가
- 실제 MySQL에 `alembic upgrade head` 적용 완료
- 현재 head: `20260608_0005`

## 검증 결과

- Python compile check 통과
- `python -m pytest tests/test_media_upload.py -v` 통과
- `python -m pytest tests/test_grok.py -v` 통과
- `python -m pytest` 전체 통과
  - 결과: `42 passed`

## 서버 상태

- 백엔드 재시작 완료
- URL: `http://127.0.0.1:8000`
- Health check: `GET /api/health` 정상

## Claude Code 다음 작업

Claude에게는 `claude-grok-pipeline-handoff.md`를 전달하면 됩니다.

우선순위:

1. `generate.html`에서 Grok job 생성, polling, 완료 후 movie-detail 이동 연결
2. `mypage.html`에서 `GET /api/movies/history` 기반 시청 기록 표시
3. `movie-detail.html`에서 `GET /api/movies/{movie_id}/related` 관련 영화 표시
4. `home.html`에서 `resume` 섹션이 있으면 이어보기 카드가 player로 이동하는지 확인
5. `upload.html` 사진관 작품 수정/삭제 UI 최종 점검

## 2026-06-08 추가 점검 - 실제 영화 생성 준비

### 확인한 문제

기존 상태는 `mock` worker가 샘플 `video_url`을 넣어 프론트 흐름만 검증하는 구조였습니다. 그래서 사용자가 선택한 사진/영상을 실제 mp4로 합성하는 단계는 아직 구현되어 있지 않았습니다.

### 보강한 내용

- `backend/app/services/ffmpeg_service.py`
  - 선택된 로컬 사진/영상 파일을 1280x720 mp4로 합성
  - 사진은 지정 시간만큼 영상 segment로 변환
  - 영상은 같은 해상도/코덱으로 segment 변환
  - segment들을 concat하여 브라우저 재생 가능한 mp4 생성

- `backend/app/services/grok_worker_real.py`
  - `GROK_WORKER_MODE=real`에서 pending/processing job 처리
  - `grok_jobs.source_files`의 media id를 실제 파일 경로로 변환
  - `uploads/family_{family_id}/generated/grok_job_{job_id}.mp4` 생성
  - 생성된 mp4를 `movies.video_url`에 연결
  - `result_movie_id`, `completed_at`, `progress_percent=100` 저장

- `backend/app/services/grok_worker_runtime.py`
  - `mock` 모드와 `real` 모드 worker 실행 분기 정리

### 현재 가능한 실제 생성 흐름

1. `.env`에서 `GROK_WORKER_MODE=real`로 변경
2. 백엔드 서버 재시작
3. 프론트 `generate.html`에서 media 3개 이상 선택
4. `POST /api/grok/generate`
5. worker가 FFmpeg로 실제 mp4 생성
6. 완료 시 `result_movie_id`가 생김
7. `player.html`에서 `/api/movies/{movie_id}/stream?token=...`로 재생

### 아직 남은 한계

- xAI/Grok API로 장면 구성/나레이션/음악 스타일을 생성하는 부분은 아직 외부 API 미연결
- `include_music` 값은 저장되지만 실제 배경음악 합성은 아직 미구현
- poster는 첫 번째 media의 thumbnail을 우선 사용

### 추가 검증

- `where ffmpeg` 확인 완료
- `python -m pytest tests/test_grok.py -v` 통과
- `python -m pytest` 전체 통과
  - 결과: `45 passed`

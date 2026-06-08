# Codex Backend 작업 보고 및 다음 계획

작성일: 2026-06-08

## 이번 작업 완료

### 1. 비디오 스트리밍 인증 개선
- `GET /api/movies/{movie_id}/stream`에서 기존 `Authorization: Bearer ...` 인증을 유지했습니다.
- 브라우저 `<video src>`에서 바로 재생할 수 있도록 `?token={accessToken}` query 인증을 추가했습니다.
- Range 요청은 그대로 유지되어 `206 Partial Content` 재생/시킹을 지원합니다.

### 2. 미디어 업로드 강화
- `mediafiles` 테이블에 `size_bytes`, `gps_lat`, `gps_lon` 컬럼을 추가했습니다.
- Alembic 마이그레이션 `20260608_0003_media_upload_hardening.py`를 추가하고 MySQL에 적용했습니다.
- 사진 업로드 시 EXIF 촬영일과 GPS 좌표를 안전하게 추출하도록 `app/utils/exif_parser.py`를 추가했습니다.
- 단일 업로드와 청크 업로드 완료 파일이 같은 후처리 로직을 사용하도록 저장 서비스를 정리했습니다.
- 라이브러리 API에 날짜 필터, 정렬 옵션, 요약 정보를 추가했습니다.
  - `from_date`
  - `to_date`
  - `sort=uploaded_at_desc | taken_at_desc`
  - `summary.photo_count`
  - `summary.video_count`
  - `summary.total_size_bytes`

### 3. 청크 업로드 API 추가
- `POST /api/media/upload/init`
- `POST /api/media/upload/chunk`
- `GET /api/media/upload/status/{upload_id}`
- `POST /api/media/upload/complete`

대용량 영상 업로드를 `init -> chunk -> status -> complete` 흐름으로 처리할 수 있습니다.

### 4. 연관 영화 추천 개선
- 기존 같은 카테고리 최신순 추천을 점수 기반 추천으로 개선했습니다.
- 추천 점수 기준:
  - 같은 카테고리
  - 같은 등장 인물
  - 같은 태그
- 현재 영화는 제외하고 중복 없이 최대 5개를 반환합니다.

## 검증 결과

- `python -m py_compile` 통과
- `python -m pytest` 통과
  - 결과: `26 passed`
- `python -m alembic upgrade head` 적용 완료
  - `20260608_0002 -> 20260608_0003`
- 백엔드 서버 재기동 완료
  - URL: `http://127.0.0.1:8000`
  - 헬스체크: `/api/health` OK

## Claude Code로 넘길 수 있는 상태

지금 Claude Code로 넘어가도 됩니다.

프론트에서 우선 반영할 포인트:
- 비디오 재생은 `video.src = /api/movies/{movieId}/stream?token=${accessToken}` 형식으로 연결
- 업로드 화면은 일반 업로드와 청크 업로드를 상황에 따라 선택
- 미디어 라이브러리는 `summary` 값으로 저장공간/사진 수/영상 수 UI 표시
- 라이브러리 필터는 `file_type`, `from_date`, `to_date`, `sort` query를 사용
- 상세 페이지의 `related_movies`는 백엔드에서 이미 정렬된 결과이므로 프론트는 그대로 렌더링

## 다음 백엔드 작업 계획

### Priority 1. Audio Feedback 업로드
- `POST /api/movies/{movie_id}/feedbacks/audio`
- 음성 파일 저장 및 `audio_url` 연결
- 파일 크기/확장자 제한
- 프론트 녹음 UI와 연결 가능한 응답 형식 확정

### Priority 2. 업로드 정리 작업
- 청크 업로드 실패/중단 파일 정리 스크립트 추가
- 업로드 상태 만료 시간 정책 추가
- S3/R2 사용 시 청크 완료 파일 업로드 경로 검증

### Priority 3. 운영 안정화
- 요청 rate limit
- 관리자용 저장공간 사용량 API
- 에러 로깅 구조 정리
- 배포용 환경변수 체크 스크립트 추가

### Priority 4. Grok/AI 생성 플로우 준비
- 영화 생성 작업 큐 모델 구체화
- `GenerationJob` 상태 전이 API
- 최소 3개 미디어 선택 검증
- 생성 실패/재시도 정책 추가

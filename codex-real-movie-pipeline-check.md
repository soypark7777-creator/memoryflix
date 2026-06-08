# MemoryFlix 실제 영화 생성 파이프라인 점검

작성일: 2026-06-08

## 결론

현재 백엔드는 두 가지 모드를 지원합니다.

- `GROK_WORKER_MODE=mock`
  - 프론트 흐름 테스트용
  - 빠르게 progress가 올라가고 샘플 영상 URL을 가진 stub movie 생성

- `GROK_WORKER_MODE=real`
  - 선택한 업로드 media를 FFmpeg로 실제 mp4 파일로 합성
  - 생성 위치: `backend/uploads/family_{family_id}/generated/grok_job_{job_id}.mp4`
  - Movie의 `video_url`에 `/uploads/family_{family_id}/generated/grok_job_{job_id}.mp4` 저장

## 실제 생성 모드 사용법

`backend/.env`:

```env
GROK_WORKER_MODE=real
MOCK_GROK_WORKER_ENABLED=true
FFMPEG_PATH=ffmpeg
```

서버 재시작:

```powershell
cd C:\PROJECT\memoryflix\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

프론트에서는 기존처럼 `generate.html`에서 생성 요청을 보내면 됩니다.

## 재생 방식

프론트 player는 계속 이 방식이 맞습니다.

```js
video.src = `${API_BASE_URL}/movies/${movieId}/stream?token=${accessToken}`;
```

`video_url`을 직접 재생하지 않고 stream API를 사용해야 인증/Range 재생이 유지됩니다.

## 아직 진짜 Grok이 아닌 부분

FFmpeg mp4 생성은 실제 구현됐지만, xAI/Grok API로 가족 사진을 해석하고 장면 구성/나레이션을 만드는 부분은 아직 연결 전입니다.

다음 백엔드 작업은 다음 순서가 좋습니다.

1. `XAI_API_KEY` 설정 추가
2. `GrokAIClient.generate_movie_script()` 실제 API 연결
3. Grok 응답의 scenes/music_style/narration 저장용 컬럼 또는 JSON 필드 추가
4. FFmpegService가 scene plan 기반으로 이미지별 duration/transition/text overlay 적용
5. 배경음악 또는 나레이션 오디오 합성

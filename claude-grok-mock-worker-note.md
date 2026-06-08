# Claude 전달: Mock Grok Worker 추가

Claude, `generate.html` UI 전체 흐름을 테스트할 수 있도록 백엔드에 Mock Grok Worker가 추가되었습니다.

## 동작 방식

- `POST /api/grok/generate`로 Job 생성
- 서버가 5초마다 `pending` / `processing` Job 처리
- `progress_percent`가 20%씩 증가
- 100% 도달 시 `movies` 테이블에 stub movie 자동 생성
- 생성된 movie id는 `job.result_movie_id`로 연결
- `title_hint`가 `"fail"`이면 실패 테스트용으로 `status: "failed"` 처리

## 프론트 사용 흐름

```js
const created = await apiRequest('/grok/generate', {
  method: 'POST',
  body: JSON.stringify({
    title_hint,
    media_ids,
    mood,
    duration_target_sec: 240,
    include_music: true,
    additional_prompt,
  }),
});

const jobId = created.data.job_id;
```

3-5초 간격으로 polling:

```js
const status = await apiRequest(`/grok/jobs/${jobId}`);
const job = status.data;
```

완료 상태 처리:

```js
if (job.status === 'completed' && job.result_movie_id) {
  window.location.href = `movie-detail.html?id=${job.result_movie_id}`;
}
```

실패 케이스 테스트:

```js
title_hint = 'fail';
```

## generate.html 완료 기준

- Job 생성 가능
- 진행률이 20%, 40%, 60%, 80%, 100%로 증가하는 UI 표시
- completed 상태에서 `result_movie_id` 기반 상세 페이지 이동
- failed 상태에서 실패 메시지 표시
- 별도 관리자 PATCH API 없이 전체 흐름 테스트 가능

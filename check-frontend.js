#!/usr/bin/env node
/**
 * MemoryFlix 프론트엔드 통합 체크 스크립트
 * 실행: node check-frontend.js
 */

import { readFileSync, existsSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));

// ─── 색상 ────────────────────────────────────────
const G    = (s) => `\x1b[32m${s}\x1b[0m`;
const R    = (s) => `\x1b[31m${s}\x1b[0m`;
const Y    = (s) => `\x1b[33m${s}\x1b[0m`;
const DIM  = (s) => `\x1b[2m${s}\x1b[0m`;
const BOLD = (s) => `\x1b[1m${s}\x1b[0m`;

let passCount = 0, failCount = 0, warnCount = 0;

function pass(label, detail = '') {
  passCount++;
  console.log(`  ${G('✓')} ${label}${detail ? DIM('  ' + detail) : ''}`);
}
function fail(label, detail = '') {
  failCount++;
  console.log(`  ${R('✗')} ${label}${detail ? '  ' + R(detail) : ''}`);
}
function warn(label, detail = '') {
  warnCount++;
  console.log(`  ${Y('!')} ${label}${detail ? DIM('  ' + detail) : ''}`);
}
function section(title) {
  console.log(`\n${BOLD(title)}`);
  console.log('─'.repeat(52));
}

// ─── 헬퍼 ────────────────────────────────────────
function read(rel) {
  const abs = join(__dirname, rel);
  return existsSync(abs) ? readFileSync(abs, 'utf8') : null;
}
function has(src, pattern) {
  return src ? pattern.test(src) : false;
}
function chk(src, label, pattern, detail = '') {
  if (has(src, pattern)) pass(label, detail);
  else                    fail(label, `패턴 없음: ${pattern}`);
}
function chkW(src, label, pattern, detail = '') {
  if (has(src, pattern)) pass(label, detail);
  else                    warn(label, detail || '선택 항목');
}

// ─── 1. 파일 존재 ─────────────────────────────────
section('1. 파일 존재 여부');
const filePaths = [
  'frontend/scripts/api.js',
  'frontend/scripts/auth.js',
  'frontend/pages/home.html',
  'frontend/pages/upload.html',
  'frontend/pages/generate.html',
  'frontend/pages/movie-detail.html',
  'frontend/pages/mypage.html',
  'frontend/pages/player.html',
  'frontend/pages/feedback.html',
  'frontend/pages/landing.html',
  'frontend/pages/login.html',
  'frontend/pages/signup.html',
];
filePaths.forEach(p => {
  if (existsSync(join(__dirname, p))) pass(`파일 존재: ${p}`);
  else                                 fail(`파일 없음: ${p}`);
});

// ─── 2. api.js ───────────────────────────────────
section('2. api.js 메서드 및 엔드포인트');
const apiSrc = read('frontend/scripts/api.js');

// 메서드는 객체 내부에 `home: ()` 형식으로 선언됨
chk(apiSrc, 'movies.home()',            /^\s+home\s*:\s*\(\)/m);
chk(apiSrc, 'movies.detail()',          /^\s+detail\s*:/m);
chk(apiSrc, 'movies.like()',            /^\s+like\s*:/m);
chk(apiSrc, 'movies.view()',            /^\s+view\s*:/m);
chk(apiSrc, 'movies.feedbacks() 페이지네이션', /feedbacks.*page.*size/);
chk(apiSrc, 'movies.addFeedback()',     /addFeedback\s*:/);
chk(apiSrc, 'movies.search()',          /^\s+search\s*:/m);
chk(apiSrc, 'movies.stream()',          /^\s+stream\s*:/m);
chk(apiSrc, 'movies.resume()',          /^\s+resume\s*:/m);
chk(apiSrc, 'movies.history()',         /^\s+history\s*:/m);
chk(apiSrc, 'movies.related()',         /^\s+related\s*:/m);
chk(apiSrc, 'feedbacks.uploadAudio()', /uploadAudio\s*:/);
chk(apiSrc, 'grok.generate()',          /generate\s*:/);
chk(apiSrc, 'grok.jobStatus()',         /jobStatus\s*:|jobs.*job_id/);
chk(apiSrc, 'media.library()',          /^\s+library\s*:/m);
chk(apiSrc, 'media.update()',           /^\s+update\s*:/m);
chk(apiSrc, 'media.remove()',           /^\s+remove\s*:/m);
chk(apiSrc, 'API_BASE_URL 설정',        /API_BASE_URL.*localhost:8000/);

// ─── 3. generate.html ────────────────────────────
section('3. generate.html — AI 영화 생성 흐름');
const genSrc = read('frontend/pages/generate.html');
chk(genSrc, 'grok.generate() 호출',        /grokApi\.generate|\.generate\(/);
chk(genSrc, 'startPolling() 함수',          /function startPolling|startPolling\s*=/);
chk(genSrc, 'progress_percent 처리',        /progress_percent/);
chk(genSrc, 'completed 상태 분기',          /['"]completed['"]/);
chk(genSrc, 'failed 상태 분기',             /['"]failed['"]/);
chk(genSrc, 'result_movie_id 이동',         /result_movie_id/);
chk(genSrc, '3초 카운트다운 자동 이동',      /countdownTimer|countdown/);
chk(genSrc, 'mood 선택 필수 검증',          /selectedMood|showFormError/);
chk(genSrc, 'pollTimer beforeunload 정리',  /clearTimeout.*pollTimer|beforeunload/);

// ─── 4. upload.html ──────────────────────────────
section('4. upload.html — 사진관 라이브러리');
const uploadSrc = read('frontend/pages/upload.html');
chk(uploadSrc, '청크 업로드 함수',                  /function chunkUpload|chunkUpload\s*=/);
chk(uploadSrc, 'lib-items-grid 이벤트 위임',         /libItemsGrid\.addEventListener/);
chk(uploadSrc, 'editLibraryItem 함수 존재',          /function editLibraryItem/);
chk(uploadSrc, 'prompt() 제거 확인',                 /^(?!.*\bprompt\s*\()[\s\S]*$/m);
chk(uploadSrc, '날짜 편집 모달 overlay',             /dateModalOverlay/);
chk(uploadSrc, '날짜 편집 모달 input',               /dateModalInput/);
chk(uploadSrc, '날짜 저장 버튼',                     /dateModalSave/);
chk(uploadSrc, 'showUploadToast 함수',               /function showUploadToast/);
chk(uploadSrc, '수정 후 summary + 라이브러리 갱신',  /loadLibrarySummary[\s\S]{0,200}reloadLibrary/);
chk(uploadSrc, '라이브러리 더 보기 버튼',             /btnLibMore/);

// ─── 5. home.html ────────────────────────────────
section('5. home.html — 홈 화면');
const homeSrc = read('frontend/pages/home.html');
// isResume 사용 + player.html 링크 (동일 함수 내, 멀티라인 허용)
chk(homeSrc, 'resume 섹션 → player.html 연결',   /isResume[\s\S]{0,120}player\.html/);
chk(homeSrc, 'poster 호버 오버레이 CSS',           /poster-hover-overlay/);
chk(homeSrc, 'poster-play-btn CSS',                /poster-play-btn/);
chk(homeSrc, 'resume 진행 바 CSS',                 /poster-progress\b/);
chk(homeSrc, 'progress_sec 진행 바 렌더링',         /progress_sec.*duration_sec/);
chk(homeSrc, '이어보기 섹션 key 처리',              /section\.key.*['"](resume|continue_watching)['"]/);
chk(homeSrc, '빈 상태 CTA 버튼',                   /btn-empty-primary|btn-empty-secondary/);
chk(homeSrc, '검색 UI (doSearch 또는 moviesApi.search)', /doSearch|moviesApi\.search/);
chk(homeSrc, '어서 오세요 인사말',                  /어서 오세요/);
chk(homeSrc, '섹션 eyebrow 한글화',                /오늘의 상영|이어보기/);

// ─── 6. movie-detail.html ────────────────────────
section('6. movie-detail.html — 영화 상세');
const detailSrc = read('frontend/pages/movie-detail.html');
chk(detailSrc, '좋아요 토글 (likeBtn)',             /likeBtn|moviesApi\.like/);
chk(detailSrc, '피드백 페이지네이션',                /fbPage|loadFeedbacks.*page/);
chk(detailSrc, '관련 영화 전용 API 호출',            /moviesApi\.related|movies\.related/);
chk(detailSrc, '관련 영화 API fallback',             /related_movies|\.catch/);
chk(detailSrc, '피드백 더 보기 버튼',                /btnFbMore|더 보기/);
chk(detailSrc, '음성 녹음 MediaRecorder',            /MediaRecorder/);
chk(detailSrc, '음성 업로드 feedbacksApi.uploadAudio', /feedbacksApi\.uploadAudio|uploadAudio/);
chk(detailSrc, '음성 피드백 audio_url 저장',          /audio_url/);
chk(detailSrc, '피드백 audio 재생 <audio>',           /<audio|audioPreviewEl/);
chk(detailSrc, '관련 영화 eyebrow 한글화',             /같은 가족의 영화/);

// ─── 7. mypage.html ──────────────────────────────
section('7. mypage.html — 마이페이지');
const mypageSrc = read('frontend/pages/mypage.html');
chk(mypageSrc, 'Grok Job 목록 로드',       /loadGrokJobs|grokApi\.jobs/);
chk(mypageSrc, '시청 기록 블록 HTML',       /blockHistory/);
chk(mypageSrc, '시청 기록 API 호출',        /moviesApi\.history|movies\.history/);
chk(mypageSrc, '시청 기록 진행 바',         /history-progress|history-progress-fill/);
chk(mypageSrc, '이름 인라인 편집',          /nameInput|name-edit-row/);
chk(mypageSrc, '시청 기록 블록 레이블 한글', /시청 기록/);

// ─── 8. player.html ──────────────────────────────
section('8. player.html — 플레이어');
const playerSrc = read('frontend/pages/player.html');
chk(playerSrc, 'stream query token 방식', /stream.*token|token.*stream/);
chk(playerSrc, 'resume API 호출',         /movies\.resume|\.resume\(/);
chk(playerSrc, '30초 주기 view 저장',      /saveView|startViewSave/);
chk(playerSrc, '종료 시 view 저장',        /saveView.*ended|ended.*saveView|saveView\(true\)/);
chkW(playerSrc, 'beforeunload 저장 (선택)', /beforeunload/, 'Escape 키로 대체 가능');

// ─── 9. landing.html ─────────────────────────────
section('9. landing.html — 랜딩');
const landingSrc = read('frontend/pages/landing.html');
// access_token 확인 후 home.html 이동 (2줄에 걸쳐 있으므로 멀티라인 체크)
chk(landingSrc, '로그인 유저 자동 홈 이동',
  /access_token[\s\S]{0,80}home\.html|localStorage[\s\S]{0,80}home\.html/);
chk(landingSrc, 'nav 로그인 링크 → login.html', /href=["']login\.html["']/);

// ─── 10. 백엔드 API ──────────────────────────────
section('10. 백엔드 엔드포인트 확인');
console.log(DIM('  인증 없이 엔드포인트 존재 여부만 체크합니다. (401 = 존재, 404 = 없음)\n'));

const BASE = 'http://localhost:8000';
async function probe(method, path, label) {
  try {
    const res = await fetch(`${BASE}${path}`, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: method !== 'GET' ? '{}' : undefined,
    });
    if (res.status === 404) {
      fail(`${label}`, `404 — 엔드포인트 없음 (Codex 작업 필요)`);
    } else if (res.status === 405) {
      warn(`${label}`, `405 Method Not Allowed — 경로 확인 필요`);
    } else {
      pass(`${label}`, `${method} ${path} → ${res.status}`);
    }
  } catch {
    fail(`${label}`, `서버 연결 실패 (${BASE})`);
  }
}

await probe('POST', '/api/auth/login',          'POST /auth/login');
await probe('GET',  '/api/movies/home',          'GET  /movies/home');
await probe('GET',  '/api/movies/history',       'GET  /movies/history ★');
await probe('GET',  '/api/movies/1/related',     'GET  /movies/{id}/related ★');
await probe('GET',  '/api/grok/jobs',            'GET  /grok/jobs');
await probe('POST', '/api/grok/generate',        'POST /grok/generate');
await probe('GET',  '/api/media/library',        'GET  /media/library');
await probe('POST', '/api/movies/1/feedbacks/audio', 'POST /movies/{id}/feedbacks/audio');
await probe('GET',  '/api/members/me',           'GET  /members/me');

// ─── 요약 ────────────────────────────────────────
const total = passCount + failCount + warnCount;
console.log('\n' + '═'.repeat(52));
console.log(BOLD('결과 요약'));
console.log('═'.repeat(52));
console.log(`  ${G('통과')}: ${passCount}개 / ${total}개`);
if (warnCount > 0) console.log(`  ${Y('경고')}: ${warnCount}개`);
if (failCount > 0) console.log(`  ${R('실패')}: ${failCount}개`);
console.log('');
if      (failCount === 0 && warnCount === 0) console.log(G('  ✓ 모든 항목 통과!\n'));
else if (failCount === 0)                    console.log(Y('  ! 경고 항목 확인 권장\n'));
else                                         console.log(R(`  ✗ ${failCount}개 항목 실패 — 확인 필요\n`));

if (failCount > 0) process.exit(1);

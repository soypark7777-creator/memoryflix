/**
 * MemoryFlix API Client
 * 모든 백엔드 통신은 이 파일을 통해 이루어진다.
 * 응답 규칙: { success, data } / { success, error: { code, message, details } }
 */

export const API_BASE_URL = 'http://localhost:8000/api';

// ──────────────────────────────────────────────
// 토큰 관리
// ──────────────────────────────────────────────

export function getAccessToken() {
  return localStorage.getItem('access_token');
}

export function getRefreshToken() {
  return localStorage.getItem('refresh_token');
}

export function setTokens(accessToken, refreshToken) {
  localStorage.setItem('access_token', accessToken);
  if (refreshToken) {
    localStorage.setItem('refresh_token', refreshToken);
  }
}

export function clearTokens() {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  localStorage.removeItem('current_member');
  localStorage.removeItem('current_family');
}

// ──────────────────────────────────────────────
// 토큰 갱신 (자동 refresh)
// ──────────────────────────────────────────────

let _isRefreshing = false;
let _refreshWaiters = [];

async function _doRefresh() {
  const refreshToken = getRefreshToken();
  if (!refreshToken) throw new Error('NO_REFRESH_TOKEN');

  const res = await fetch(`${API_BASE_URL}/auth/refresh`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
  const json = await res.json();
  if (!json.success) throw new Error(json.error?.code || 'REFRESH_FAILED');

  setTokens(json.data.access_token, json.data.refresh_token);
  return json.data.access_token;
}

async function refreshAccessToken() {
  if (_isRefreshing) {
    return new Promise((resolve, reject) => {
      _refreshWaiters.push({ resolve, reject });
    });
  }

  _isRefreshing = true;
  try {
    const newToken = await _doRefresh();
    _refreshWaiters.forEach(w => w.resolve(newToken));
    return newToken;
  } catch (err) {
    _refreshWaiters.forEach(w => w.reject(err));
    throw err;
  } finally {
    _isRefreshing = false;
    _refreshWaiters = [];
  }
}

// ──────────────────────────────────────────────
// 공통 요청 함수
// ──────────────────────────────────────────────

/**
 * @param {string} path  — '/auth/me', '/movies/home' 등
 * @param {RequestInit} options — fetch options
 * @param {boolean} _isRetry — 토큰 갱신 후 재시도 여부 (내부 전용)
 * @returns {{ success, data } | { success, error }}
 */
export async function apiRequest(path, options = {}, _isRetry = false) {
  const token = getAccessToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  // multipart/form-data는 Content-Type을 직접 지정하지 않는다 (boundary 자동 설정)
  if (options.body instanceof FormData) {
    delete headers['Content-Type'];
  }

  let res;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers,
    });
  } catch (networkErr) {
    return {
      success: false,
      error: { code: 'NETWORK_ERROR', message: '서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.' },
    };
  }

  // 204 No Content
  if (res.status === 204) {
    return { success: true, data: null };
  }

  let json;
  try {
    json = await res.json();
  } catch {
    return {
      success: false,
      error: { code: 'PARSE_ERROR', message: '응답을 처리하는 중 오류가 발생했습니다.' },
    };
  }

  // 토큰 만료 → 자동 갱신 후 1회 재시도
  if (!json.success && !_isRetry) {
    const code = json.error?.code;
    if (code === 'TOKEN_EXPIRED' || code === 'TOKEN_INVALID' || res.status === 401) {
      try {
        await refreshAccessToken();
        return apiRequest(path, options, true);
      } catch {
        clearTokens();
        redirectToLogin();
        return {
          success: false,
          error: { code: 'SESSION_EXPIRED', message: '로그인이 필요합니다.' },
        };
      }
    }
  }

  return json;
}

// ──────────────────────────────────────────────
// 로그인 페이지 이동
// ──────────────────────────────────────────────

function redirectToLogin() {
  const current = window.location.pathname;
  if (!current.includes('login.html') && !current.includes('signup.html')) {
    window.location.href = `login.html?redirect=${encodeURIComponent(current)}`;
  }
}

// ──────────────────────────────────────────────
// 엔드포인트별 함수
// ──────────────────────────────────────────────

// --- Auth & Family ---

export const auth = {
  createFamily: (body) =>
    apiRequest('/families/create', { method: 'POST', body: JSON.stringify(body) }),

  joinFamily: (body) =>
    apiRequest('/families/join', { method: 'POST', body: JSON.stringify(body) }),

  login: (body) =>
    apiRequest('/auth/login', { method: 'POST', body: JSON.stringify(body) }),

  me: () =>
    apiRequest('/auth/me'),
};

// --- Members ---

export const members = {
  list: () =>
    apiRequest('/members'),

  updateMe: (body) =>
    apiRequest('/members/me', { method: 'PATCH', body: JSON.stringify(body) }),
};

// --- Movies ---

export const movies = {
  home: () =>
    apiRequest('/movies/home'),

  detail: (movieId) =>
    apiRequest(`/movies/${movieId}`),

  create: (body) =>
    apiRequest('/movies', { method: 'POST', body: JSON.stringify(body) }),

  update: (movieId, body) =>
    apiRequest(`/movies/${movieId}`, { method: 'PATCH', body: JSON.stringify(body) }),

  remove: (movieId) =>
    apiRequest(`/movies/${movieId}`, { method: 'DELETE' }),

  like: (movieId) =>
    apiRequest(`/movies/${movieId}/like`, { method: 'POST' }),

  view: (movieId, body) =>
    apiRequest(`/movies/${movieId}/view`, { method: 'POST', body: JSON.stringify(body) }),

  feedbacks: (movieId, page = 1, size = 10) =>
    apiRequest(`/movies/${movieId}/feedbacks?page=${page}&size=${size}`),

  addFeedback: (movieId, body) =>
    apiRequest(`/movies/${movieId}/feedbacks`, { method: 'POST', body: JSON.stringify(body) }),

  search: (q, page = 1, size = 10) =>
    apiRequest(`/movies/search?q=${encodeURIComponent(q)}&page=${page}&size=${size}`),

  stream: (movieId) =>
    apiRequest(`/movies/${movieId}/stream`),

  resume: (movieId) =>
    apiRequest(`/movies/${movieId}/resume`),

  history: (page = 1, size = 20) =>
    apiRequest(`/movies/history?page=${page}&size=${size}`),

  related: (movieId) =>
    apiRequest(`/movies/${movieId}/related`),
};

// --- Feedbacks ---

export const feedbacks = {
  remove: (feedbackId) =>
    apiRequest(`/feedbacks/${feedbackId}`, { method: 'DELETE' }),

  family: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return apiRequest(`/feedbacks/family${qs ? '?' + qs : ''}`);
  },

  // 음성 파일 업로드 → audio_url 반환 (Codex Priority 1 완료 후 활성화)
  uploadAudio: (movieId, audioFile) => {
    const form = new FormData();
    form.append('audio', audioFile);
    return apiRequest(`/movies/${movieId}/feedbacks/audio`, { method: 'POST', body: form });
  },
};

// --- Media ---

export const media = {
  upload: (formData) =>
    apiRequest('/media/upload', { method: 'POST', body: formData }),

  batchUpload: (formData) =>
    apiRequest('/media/batch-upload', { method: 'POST', body: formData }),

  library: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return apiRequest(`/media/library${qs ? '?' + qs : ''}`);
  },

  // 청크 업로드 (대용량 영상용)
  uploadInit: (body) =>
    apiRequest('/media/upload/init', { method: 'POST', body: JSON.stringify(body) }),

  uploadChunk: (formData) =>
    apiRequest('/media/upload/chunk', { method: 'POST', body: formData }),

  uploadStatus: (uploadId) =>
    apiRequest(`/media/upload/status/${uploadId}`),

  uploadComplete: (body) =>
    apiRequest('/media/upload/complete', { method: 'POST', body: JSON.stringify(body) }),

  update: (mediaId, body) =>
    apiRequest(`/media/${mediaId}`, { method: 'PATCH', body: JSON.stringify(body) }),

  remove: (mediaId) =>
    apiRequest(`/media/${mediaId}`, { method: 'DELETE' }),
};

// --- Tags ---

export const tags = {
  list: () =>
    apiRequest('/tags'),
};

// --- Grok ---

export const grok = {
  generate: (body) =>
    apiRequest('/grok/generate', { method: 'POST', body: JSON.stringify(body) }),

  jobStatus: (jobId) =>
    apiRequest(`/grok/jobs/${jobId}`),

  jobs: () =>
    apiRequest('/grok/jobs'),
};

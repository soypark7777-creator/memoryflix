/**
 * MemoryFlix Auth Utilities
 * 로그인 상태 확인, 세션 저장/삭제, 보호 페이지 가드
 */

import { auth as authApi, setTokens, clearTokens, getAccessToken } from './api.js';

const STORAGE_KEY = {
  MEMBER: 'current_member',
  FAMILY: 'current_family',
};

// ──────────────────────────────────────────────
// 세션 저장 (로그인 / 가입 성공 후 호출)
// ──────────────────────────────────────────────

/**
 * 로그인/가입 응답 data를 받아 로컬 스토리지에 저장
 */
export function saveSession({ access_token, refresh_token, member, family }) {
  setTokens(access_token, refresh_token);
  if (member) localStorage.setItem(STORAGE_KEY.MEMBER, JSON.stringify(member));
  if (family) localStorage.setItem(STORAGE_KEY.FAMILY, JSON.stringify(family));
}

// ──────────────────────────────────────────────
// 현재 사용자 / 가족 정보
// ──────────────────────────────────────────────

export function getCurrentMember() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY.MEMBER);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function getCurrentFamily() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY.FAMILY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

// ──────────────────────────────────────────────
// 로그인 여부 확인
// ──────────────────────────────────────────────

export function isLoggedIn() {
  return !!getAccessToken();
}

// ──────────────────────────────────────────────
// 서버에서 최신 사용자 정보 조회 (필요할 때)
// ──────────────────────────────────────────────

export async function fetchCurrentUser() {
  const result = await authApi.me();
  if (result.success) {
    const { member, family } = result.data;
    if (member) localStorage.setItem(STORAGE_KEY.MEMBER, JSON.stringify(member));
    if (family) localStorage.setItem(STORAGE_KEY.FAMILY, JSON.stringify(family));
    return result.data;
  }
  return null;
}

// ──────────────────────────────────────────────
// 로그아웃
// ──────────────────────────────────────────────

export function logout() {
  clearTokens();
  window.location.href = 'login.html';
}

// ──────────────────────────────────────────────
// 보호 페이지 가드 — 페이지 상단에서 호출
// ──────────────────────────────────────────────

/**
 * 토큰 없으면 로그인 페이지로 보냄.
 * 있으면 현재 사용자 객체를 반환하거나 null.
 *
 * @param {object} options
 * @param {boolean} options.fetchUser - true면 서버에서 최신 정보 조회 (기본 false)
 * @returns {Promise<object|null>} — member 또는 null(로그인 필요 → 리다이렉트 발생)
 */
export async function requireAuth({ fetchUser = false } = {}) {
  if (!isLoggedIn()) {
    const current = window.location.pathname;
    window.location.href = `login.html?redirect=${encodeURIComponent(current)}`;
    return null;
  }

  if (fetchUser) {
    const data = await fetchCurrentUser();
    return data?.member ?? null;
  }

  return getCurrentMember();
}

// ──────────────────────────────────────────────
// 큰 글씨 모드 적용
// ──────────────────────────────────────────────

export function applyLargeTextMode() {
  const member = getCurrentMember();
  if (member?.large_text_mode) {
    document.documentElement.classList.add('large-text');
  } else {
    document.documentElement.classList.remove('large-text');
  }
}

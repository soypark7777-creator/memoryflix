# 🔌 MemoryFlix API Specification v1.0

> **Single Source of Truth** — 프론트엔드(Claude)와 백엔드(Codex)가 모두 이 문서를 따른다.
> 어느 한쪽이 이 명세를 어기면 통합이 깨진다.
> **수정 권한:** 소연만. 변경 시 양쪽 AI에게 통보 필수.

---

## 📐 0. Conventions (전체 규칙)

### Base URL
```
Development: http://localhost:8000/api
Production:  https://api.memoryflix.app/api
```

### 인증
- 모든 보호된 엔드포인트는 `Authorization: Bearer {jwt_token}` 헤더 필요
- 토큰 만료: Access 1시간 / Refresh 30일
- 미인증 시: `401 Unauthorized`
- 권한 없음: `403 Forbidden` (다른 가족 데이터 접근 등)

### 응답 형식 (모든 응답 공통)

**성공:**
```json
{
  "success": true,
  "data": { ... }
}
```

**실패:**
```json
{
  "success": false,
  "error": {
    "code": "MOVIE_NOT_FOUND",
    "message": "영화를 찾을 수 없습니다",
    "details": { "movie_id": 123 }
  }
}
```

### HTTP 상태 코드
| 코드 | 의미 | 언제 |
|---|---|---|
| 200 | OK | 조회/수정 성공 |
| 201 | Created | 생성 성공 |
| 204 | No Content | 삭제 성공 |
| 400 | Bad Request | 잘못된 입력 |
| 401 | Unauthorized | 토큰 없음/만료 |
| 403 | Forbidden | 권한 없음 |
| 404 | Not Found | 리소스 없음 |
| 409 | Conflict | 중복 (이메일 등) |
| 422 | Unprocessable | 검증 실패 |
| 500 | Server Error | 서버 오류 |

### 페이지네이션 (목록 조회)
```
GET /api/movies?page=1&size=20
```
응답:
```json
{
  "success": true,
  "data": {
    "items": [ ... ],
    "page": 1,
    "size": 20,
    "total": 145,
    "has_next": true
  }
}
```

### 날짜 형식
- 모든 날짜: ISO 8601 (`2026-04-30T14:30:00+09:00`)
- 날짜만: `2026-04-30`

---

## 🔐 1. Authentication & Family

### POST `/api/families/create`
**가족 생성 + 첫 관리자 회원가입**

📥 Request:
```json
{
  "family_name": "김씨네 가족",
  "admin_email": "soyeon@example.com",
  "admin_password": "비밀번호123!",
  "admin_display_name": "소연",
  "admin_role": "딸"
}
```

📤 Response 201:
```json
{
  "success": true,
  "data": {
    "family": {
      "id": 1,
      "family_name": "김씨네 가족",
      "invite_code": "KIM-2026-A7B3",
      "created_at": "2026-04-30T14:30:00+09:00"
    },
    "member": {
      "id": 1,
      "email": "soyeon@example.com",
      "display_name": "소연",
      "role": "딸",
      "is_admin": true
    },
    "access_token": "eyJ...",
    "refresh_token": "eyJ..."
  }
}
```

❌ Errors:
- `409 EMAIL_ALREADY_EXISTS` — 이메일 중복
- `422 WEAK_PASSWORD` — 비밀번호 8자 미만 또는 단순

---

### POST `/api/families/join`
**초대 코드로 가족 가입**

📥 Request:
```json
{
  "invite_code": "KIM-2026-A7B3",
  "email": "halmoni@example.com",
  "password": "비밀번호123!",
  "display_name": "할머니",
  "role": "할머니",
  "birth_year": 1948
}
```

📤 Response 201:
```json
{
  "success": true,
  "data": {
    "family": { "id": 1, "family_name": "김씨네 가족" },
    "member": {
      "id": 5,
      "display_name": "할머니",
      "role": "할머니",
      "large_text_mode": true
    },
    "access_token": "eyJ...",
    "refresh_token": "eyJ..."
  }
}
```

❌ Errors:
- `404 INVALID_INVITE_CODE`
- `409 EMAIL_ALREADY_EXISTS`

> 💡 **노트:** `birth_year < 1960`인 경우 `large_text_mode`를 자동 `true`로 설정 (할머니 모드 기본값)

---

### POST `/api/auth/login`
📥 Request:
```json
{
  "email": "soyeon@example.com",
  "password": "비밀번호123!"
}
```

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "member": { "id": 1, "display_name": "소연", "role": "딸", "is_admin": true, "large_text_mode": false },
    "family": { "id": 1, "family_name": "김씨네 가족" },
    "access_token": "eyJ...",
    "refresh_token": "eyJ..."
  }
}
```

❌ Errors:
- `401 INVALID_CREDENTIALS`

---

### POST `/api/auth/refresh`
📥 Request:
```json
{ "refresh_token": "eyJ..." }
```

📤 Response 200:
```json
{
  "success": true,
  "data": { "access_token": "eyJ...", "refresh_token": "eyJ..." }
}
```

---

### GET `/api/auth/me` 🔒
**현재 로그인한 사용자 정보**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "member": {
      "id": 1,
      "email": "soyeon@example.com",
      "display_name": "소연",
      "role": "딸",
      "birth_year": 1998,
      "avatar_url": "https://...",
      "is_admin": true,
      "large_text_mode": false
    },
    "family": {
      "id": 1,
      "family_name": "김씨네 가족",
      "invite_code": "KIM-2026-A7B3"
    }
  }
}
```

---

## 👥 2. Members (가족 구성원)

### GET `/api/members` 🔒
**우리 가족 구성원 목록**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "items": [
      { "id": 1, "display_name": "소연", "role": "딸", "birth_year": 1998, "avatar_url": "..." },
      { "id": 2, "display_name": "엄마", "role": "어머니", "birth_year": 1968, "avatar_url": "..." },
      { "id": 5, "display_name": "할머니", "role": "할머니", "birth_year": 1948, "avatar_url": "..." }
    ]
  }
}
```

---

### PATCH `/api/members/me` 🔒
**내 정보 수정 (할머니 모드 토글 포함)**

📥 Request:
```json
{
  "display_name": "소연이",
  "avatar_url": "https://...",
  "large_text_mode": true
}
```

📤 Response 200: 업데이트된 member 객체

---

## 🎬 3. Movies

### GET `/api/movies/home` 🔒
**홈 페이지용 9개 섹션 데이터 (한 번 호출로 다 받기)**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "sections": [
      {
        "key": "today",
        "title": "오늘의 상영작",
        "movies": [ /* MovieSummary 객체 배열 */ ]
      },
      {
        "key": "by_season",
        "title": "시즌별 보기",
        "movies": [ ... ]
      },
      {
        "key": "memory_lane",
        "title": "추억 영화관",
        "subtitle": "1년 전 오늘",
        "movies": [ ... ]
      },
      { "key": "siblings", "title": "자매 이야기", "movies": [ ... ] },
      { "key": "documentary", "title": "가족 다큐", "movies": [ ... ] },
      { "key": "laughter", "title": "웃음 폭발관", "movies": [ ... ] },
      { "key": "photo_gallery", "title": "가족 사진관", "movies": [ ... ] },
      { "key": "travel", "title": "여행 영화관", "movies": [ ... ] },
      { "key": "school", "title": "학교 이야기", "movies": [ ... ] }
    ]
  }
}
```

**MovieSummary 객체 (모든 카드에서 사용):**
```json
{
  "id": 42,
  "title": "제주 단풍 여행",
  "poster_url": "https://cdn.../poster.jpg",
  "duration_sec": 272,
  "event_date": "2025-10-15",
  "category": "travel",
  "people": [
    { "id": 1, "display_name": "소연" },
    { "id": 2, "display_name": "엄마" }
  ],
  "like_count": 5,
  "feedback_count": 3,
  "is_liked_by_me": true
}
```

---

### GET `/api/movies/{movie_id}` 🔒
**영화 상세 — movie-detail.html 전용**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "id": 42,
    "title": "제주 단풍 여행",
    "description": "2025년 가을, 우리 가족이 처음으로 함께 떠난 제주여행. 성산일출봉부터 한라산 둘레길까지...",
    "poster_url": "https://...",
    "video_url": "https://...",
    "duration_sec": 272,
    "event_date": "2025-10-15",
    "location": "제주특별자치도",
    "category": "travel",
    "tags": ["가을", "여행", "단풍", "가족"],
    "people": [
      { "id": 1, "display_name": "소연", "avatar_url": "..." },
      { "id": 2, "display_name": "엄마", "avatar_url": "..." }
    ],
    "grok_generated": true,
    "created_by": { "id": 1, "display_name": "소연" },
    "created_at": "2025-10-20T10:00:00+09:00",
    "stats": {
      "like_count": 5,
      "feedback_count": 3,
      "view_count": 12,
      "is_liked_by_me": true
    },
    "related_movies": [
      /* MovieSummary 3-5개 (같은 시즌, 같은 인물) */
    ]
  }
}
```

❌ Errors:
- `404 MOVIE_NOT_FOUND`
- `403 NOT_YOUR_FAMILY` — 다른 가족의 영화 접근 시도

---

### POST `/api/movies` 🔒
**수동으로 영화 등록 (Grok 없이)**

📥 Request:
```json
{
  "title": "제주 단풍 여행",
  "description": "...",
  "video_url": "https://...",
  "poster_url": "https://...",
  "duration_sec": 272,
  "event_date": "2025-10-15",
  "location": "제주특별자치도",
  "category": "travel",
  "tags": ["가을", "여행"],
  "people_ids": [1, 2]
}
```

📤 Response 201: Movie 상세 객체

---

### PATCH `/api/movies/{movie_id}` 🔒
**영화 정보 수정**

📥 Request: 수정할 필드만 (partial update)

📤 Response 200: 업데이트된 Movie

---

### DELETE `/api/movies/{movie_id}` 🔒
**영화 삭제 (관리자만)**

📤 Response 204

❌ Errors:
- `403 ADMIN_ONLY`

---

## 📤 4. Media Upload

### POST `/api/media/upload` 🔒
**단일 파일 업로드 (사진 또는 영상)**

📥 Request: `multipart/form-data`
- `file`: 파일 (max 500MB for video, 20MB for image)
- `taken_at`: 촬영일 (옵션, ISO 8601)

📤 Response 201:
```json
{
  "success": true,
  "data": {
    "id": 101,
    "file_type": "video",
    "url": "https://cdn.../family/videos/abc123.mp4",
    "thumbnail_url": "https://cdn.../family/thumbs/abc123.jpg",
    "size_bytes": 24500000,
    "taken_at": "2025-10-15T13:24:00+09:00",
    "uploaded_at": "2026-04-30T14:30:00+09:00"
  }
}
```

❌ Errors:
- `413 FILE_TOO_LARGE`
- `415 UNSUPPORTED_FORMAT` — 허용: jpg/png/webp/heic, mp4/mov/webm

---

### POST `/api/media/batch-upload` 🔒
**다중 파일 업로드 (max 20개)**

📥 Request: `multipart/form-data` with `files[]`

📤 Response 201:
```json
{
  "success": true,
  "data": {
    "uploaded": [ /* MediaFile 객체 배열 */ ],
    "failed": [
      { "filename": "video.mov", "error": "FILE_TOO_LARGE" }
    ]
  }
}
```

---

### GET `/api/media/library` 🔒
**가족 미디어 라이브러리 (업로드 페이지용)**

쿼리 파라미터:
- `file_type`: `photo` | `video` | `all` (default: all)
- `page`, `size`: 페이지네이션
- `from_date`, `to_date`: 날짜 필터

📤 Response 200: 페이지네이션된 MediaFile 배열

---

## ❤️ 5. Likes & Feedbacks

### POST `/api/movies/{movie_id}/like` 🔒
**좋아요 토글 (이미 눌렀으면 취소)**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "is_liked": true,
    "like_count": 6
  }
}
```

---

### GET `/api/movies/{movie_id}/feedbacks` 🔒
**영화 피드백 목록**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": 17,
        "content": "할머니가 활짝 웃는 모습이 너무 예쁘다 ♡",
        "audio_url": null,
        "member": {
          "id": 1,
          "display_name": "소연",
          "role": "딸",
          "avatar_url": "..."
        },
        "created_at": "2026-04-30T14:30:00+09:00"
      },
      {
        "id": 18,
        "content": "그 날 정말 즐거웠지~ 또 가자",
        "audio_url": "https://cdn.../audio/...",
        "member": {
          "id": 5,
          "display_name": "할머니",
          "role": "할머니"
        },
        "created_at": "2026-04-30T15:00:00+09:00"
      }
    ]
  }
}
```

---

### POST `/api/movies/{movie_id}/feedbacks` 🔒
**피드백 작성**

📥 Request:
```json
{
  "content": "할머니가 활짝 웃는 모습이 너무 예쁘다 ♡",
  "audio_url": null
}
```

📤 Response 201: Feedback 객체

❌ Errors:
- `422 EMPTY_CONTENT` — 내용과 음성 둘 다 비어있음

---

### DELETE `/api/feedbacks/{feedback_id}` 🔒
**내 피드백 삭제**

📤 Response 204

❌ Errors:
- `403 NOT_YOUR_FEEDBACK`

---

## 🤖 6. Grok AI Movie Generation

### POST `/api/grok/generate` 🔒
**가족 영상 자동 생성 작업 큐 등록**

📥 Request:
```json
{
  "title_hint": "제주 가을 여행",
  "media_ids": [101, 102, 103, 104, 105],
  "mood": "warm",
  "duration_target_sec": 240,
  "include_music": true,
  "additional_prompt": "할머니가 환하게 웃는 장면을 강조해줘"
}
```

**`mood` 옵션:** `warm` | `nostalgic` | `playful` | `cinematic` | `quiet`

📤 Response 202:
```json
{
  "success": true,
  "data": {
    "job_id": 7,
    "status": "pending",
    "estimated_seconds": 180,
    "created_at": "2026-04-30T14:30:00+09:00"
  }
}
```

❌ Errors:
- `400 NOT_ENOUGH_MEDIA` — 최소 3개 미디어 필요
- `429 QUOTA_EXCEEDED` — 일일 생성 한도 초과

---

### GET `/api/grok/jobs/{job_id}` 🔒
**작업 진행 상태 (프론트가 polling)**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "job_id": 7,
    "status": "processing",
    "progress_percent": 45,
    "current_step": "음악 합성 중",
    "estimated_remaining_seconds": 90,
    "result_movie_id": null,
    "error_message": null
  }
}
```

**`status` 값:** `pending` | `processing` | `completed` | `failed`

**완료 시:**
```json
{
  "status": "completed",
  "progress_percent": 100,
  "result_movie_id": 42,
  "completed_at": "2026-04-30T14:33:00+09:00"
}
```

---

### GET `/api/grok/jobs` 🔒
**내 작업 큐 목록 (마이페이지용)**

📤 Response 200: 페이지네이션된 GrokJob 배열

---

## 🏷️ 7. Tags

### GET `/api/tags` 🔒
**우리 가족이 사용한 태그 목록**

📤 Response 200:
```json
{
  "success": true,
  "data": {
    "items": [
      { "id": 1, "name": "여행", "movie_count": 12 },
      { "id": 2, "name": "명절", "movie_count": 8 },
      { "id": 3, "name": "생일", "movie_count": 5 }
    ]
  }
}
```

---

## 📊 8. View Tracking (시청 기록)

### POST `/api/movies/{movie_id}/view` 🔒
**영화 재생 시 호출**

📥 Request:
```json
{
  "watched_seconds": 180,
  "completed": false
}
```

📤 Response 200: `{ "success": true }`

---

## 🚨 9. Error Codes (전체 목록)

### Auth
- `INVALID_CREDENTIALS` — 이메일/비밀번호 오류
- `EMAIL_ALREADY_EXISTS`
- `WEAK_PASSWORD`
- `INVALID_INVITE_CODE`
- `TOKEN_EXPIRED`
- `TOKEN_INVALID`

### Permission
- `NOT_YOUR_FAMILY` — 다른 가족 데이터 접근
- `NOT_YOUR_FEEDBACK`
- `ADMIN_ONLY`

### Resource
- `MOVIE_NOT_FOUND`
- `MEMBER_NOT_FOUND`
- `MEDIA_NOT_FOUND`
- `JOB_NOT_FOUND`

### Upload
- `FILE_TOO_LARGE`
- `UNSUPPORTED_FORMAT`
- `STORAGE_FULL`

### Grok
- `NOT_ENOUGH_MEDIA`
- `QUOTA_EXCEEDED`
- `GROK_API_ERROR`

### General
- `VALIDATION_ERROR`
- `INTERNAL_ERROR`

---

## 📝 10. Versioning & Changes

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.0 | 2026-04-30 | 초기 명세 |

### 변경 절차
1. 소연이 명세 수정
2. Git commit (`docs(api): v1.x 변경 내역`)
3. Claude와 Codex 양쪽에 통보:
   - "api-spec.md v1.x로 변경됨, [변경 부분] 반영 필요"
4. 양쪽 코드 업데이트 후 통합 테스트

---

## ✅ 11. Implementation Checklist

### Codex가 체크할 것 (백엔드)
- [ ] 모든 엔드포인트 구현 완료
- [ ] 에러 코드 정확히 일치
- [ ] HTTP 상태 코드 정확
- [ ] 응답 형식 정확 (success/data/error 구조)
- [ ] JWT 인증 미들웨어
- [ ] 가족 격리 (다른 가족 데이터 접근 차단)
- [ ] pytest 통합 테스트 작성

### Claude가 체크할 것 (프론트엔드)
- [ ] `scripts/api.js`에 모든 엔드포인트 함수
- [ ] 에러 코드별 사용자 친화적 메시지 (한국어)
- [ ] 토큰 자동 refresh 로직
- [ ] 로딩 / 에러 / 빈 상태 UI
- [ ] 401 시 자동 로그인 페이지로

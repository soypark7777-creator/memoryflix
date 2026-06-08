# Codex Week 4 프롬프트 — Feedbacks + 관련 영화 + 알림

> **실행 시점:** Week 4 시작 (Day 16, Week 3 완료 확인 후)
> **전제 조건:** Week 3 완료 — FFmpeg 썸네일, EXIF 파싱, 청크 업로드 작동
> **이번 목표:** MemoryFlix 핵심 차별화 기능 "가족 편지"를 백엔드에서 완성
> **소연의 역할:** Day 18 편지지 디자인 검토 + Day 20 할머니 모드 실기기 테스트

---

## Week 3 완료 체크 (Week 4 시작 전)

```bash
cd memoryflix/backend

# 전체 테스트 PASS
pytest -v
# → 모두 PASS

# 영상 썸네일 확인
curl -X POST http://localhost:8000/api/media/upload \
  -H "Authorization: Bearer $TOKEN" -F "file=@sample.mp4"
# → thumbnail_url 실제 URL

# 청크 업로드 흐름 확인
# POST /init → POST /chunk (반복) → POST /complete
```

---

## 프롬프트 (Codex에 그대로 붙여넣기)

```
=== CODEX WEEK 4 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix Week 4: Feedbacks 시스템 완성 + 관련 영화 추천을 구현해주세요.

이번 주는 MemoryFlix를 Netflix와 구별하는 핵심 기능입니다.
Netflix는 알고리즘이지만, MemoryFlix는 가족의 "진심 어린 편지"입니다.

## 필수 문서 읽기
1. ./shared/api-spec.md — #5 Likes & Feedbacks
2. ./MemoryFlix-CLAUDE.md — #1 사용자 페르소나, #2 핵심 가치
3. ./backend/ — 현재 코드 구조
4. ./sprint-plan.md — Week 4

## 작업 범위
./backend/ 폴더만 수정. frontend/, shared/ 절대 건드리지 마세요.

---

## Step 1. Feedbacks 엔드포인트 완성 (Day 16)

api-spec.md #5 기준으로 구현. Day 2에서 likes만 했다면 feedbacks도 완성.

### GET /api/movies/{movie_id}/feedbacks 🔒

응답 (api-spec.md #5 그대로):
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": 17,
        "content": "할머니가 활짝 웃는 모습이 너무 예쁘다",
        "audio_url": null,
        "member": {
          "id": 1,
          "display_name": "소연",
          "role": "딸",
          "avatar_url": "..."
        },
        "created_at": "2026-04-30T14:30:00+09:00"
      }
    ]
  }
}
```

정렬: created_at ASC (오래된 것부터 — 편지를 시간순으로 읽는 느낌)

### POST /api/movies/{movie_id}/feedbacks 🔒

Request:
```json
{ "content": "정말 좋은 추억이에요", "audio_url": null }
```

검증:
- content와 audio_url 둘 다 비어있으면 → 422 EMPTY_CONTENT
- content 최대 500자
- 같은 멤버가 같은 영화에 피드백 여러 개 가능 (제한 없음)

Response 201: Feedback 객체

### DELETE /api/feedbacks/{feedback_id} 🔒

검증:
- 내 피드백만 삭제 가능 → 아니면 403 NOT_YOUR_FEEDBACK
- 관리자는 모든 피드백 삭제 가능

Response 204

---

## Step 2. 음성 피드백 업로드 (Day 17)

할머니가 글 입력이 어려울 때를 위한 음성 코멘터리.

### POST /api/media/upload/audio 🔒

Request: multipart/form-data
- file: 오디오 파일 (mp3, m4a, ogg, webm)
- max size: 10MB

Response 201:
```json
{
  "success": true,
  "data": {
    "audio_url": "http://localhost:8000/uploads/family_1/audio/uuid.m4a",
    "duration_sec": 45
  }
}
```

오디오 duration 추출:
```bash
ffprobe -v quiet -show_entries format=duration -of csv=p=0 audio.m4a
```

피드백 작성 흐름:
1. POST /api/media/upload/audio → audio_url 받기
2. POST /api/movies/{id}/feedbacks 에 audio_url 포함해서 제출

---

## Step 3. 관련 영화 추천 (Day 19)

GET /api/movies/{movie_id} 응답의 related_movies 배열 구현.

현재 상태: related_movies가 빈 배열이거나 없을 수 있음.

### 추천 로직 (단순하게)

우선순위 순서:
1. 같은 category + 같은 season → 최대 3개
2. 같은 people (등장인물 겹침) → 최대 3개
3. 같은 태그 → 최대 2개
4. 중복 제거 후 총 5개

```python
def get_related_movies(
    db: Session,
    movie: Movie,
    current_member: Member,
    limit: int = 5
) -> list[Movie]:
    current_id = movie.id
    family_id  = movie.family_id
    
    candidates = set()
    
    # 1. 같은 카테고리 + 계절
    season = get_season(movie.event_date)
    same_category = db.query(Movie).filter(
        Movie.family_id == family_id,
        Movie.category == movie.category,
        Movie.id != current_id
    ).limit(5).all()
    candidates.update(m.id for m in same_category)
    
    # 2. 같은 등장인물
    people_ids = [p.id for p in movie.people]
    if people_ids:
        same_people_movies = (
            db.query(Movie)
            .join(movie_people)
            .filter(
                movie_people.c.member_id.in_(people_ids),
                Movie.family_id == family_id,
                Movie.id != current_id
            )
            .distinct()
            .limit(5)
            .all()
        )
        candidates.update(m.id for m in same_people_movies)
    
    # 최종 조회
    related = db.query(Movie).filter(
        Movie.id.in_(candidates)
    ).options(
        selectinload(Movie.people),
        selectinload(Movie.tags)
    ).limit(limit).all()
    
    return related
```

GET /api/movies/{movie_id} 응답에 추가:
```json
{
  "related_movies": [
    /* MovieSummary 5개 이하 */
  ]
}
```

---

## Step 4. 가족 전체 피드백 타임라인 (Day 23 — Week 5 시작 전 준비)

이번 주에 여유가 있으면 미리 구현.
feedback.html 페이지에서 사용할 엔드포인트.

### GET /api/feedbacks/family 🔒

쿼리 파라미터:
- page, size (default: page=1, size=20)
- movie_id (특정 영화 필터, 선택)

응답:
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": 17,
        "content": "할머니가 활짝 웃는 모습이 너무 예쁘다",
        "member": { "display_name": "소연", "role": "딸" },
        "movie": {
          "id": 42,
          "title": "제주 단풍 여행",
          "poster_url": "..."
        },
        "created_at": "2026-04-30T14:30:00+09:00"
      }
    ],
    "page": 1,
    "size": 20,
    "total": 87,
    "has_next": true
  }
}
```

정렬: created_at DESC (최신 피드백부터)

---

## Step 5. 시청 기록 분석 (Day 20)

홈 페이지에서 "엄마가 가장 좋아한 영화" 같은 개인화 섹션을 위한 기반.

### GET /api/members/me/stats 🔒

```json
{
  "success": true,
  "data": {
    "most_viewed_category": "travel",
    "total_views": 42,
    "total_likes_given": 15,
    "total_feedbacks_written": 7,
    "last_viewed_movie": {
      "id": 42,
      "title": "제주 단풍 여행",
      "poster_url": "..."
    }
  }
}
```

이 데이터를 기반으로 나중에 "맞춤 추천" 섹션을 홈에 추가 예정.

---

## 새로 추가할 파일

### Models
- app/models/feedback.py — 확인 및 audio_url 컬럼 있는지 체크
- (없으면) app/models/movie_view.py

### Schemas
- app/schemas/feedback.py — FeedbackCreate, FeedbackOut, FeedbackListOut
- app/schemas/stats.py — MemberStats

### Routers
- app/routers/feedbacks.py (NEW) — POST /create, DELETE /{id}
- app/routers/movies.py — GET /{id} 에 related_movies 추가
- app/routers/members.py — GET /me/stats 추가

### Services
- app/services/feedback_service.py (NEW)
- app/services/recommendation_service.py (NEW)

### Tests
- tests/test_feedbacks.py
- tests/test_related_movies.py
- tests/test_family_feedbacks.py
- tests/test_member_stats.py

---

## 완료 기준

```bash
# 1. 전체 테스트 PASS
pytest -v

# 2. 피드백 작성 → 조회 → 삭제
TOKEN="your_jwt"
MOVIE_ID=1

# 작성
curl -X POST http://localhost:8000/api/movies/$MOVIE_ID/feedbacks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content":"이 영화를 보며 눈물이 났어요"}'
# → 201

# 조회
curl http://localhost:8000/api/movies/$MOVIE_ID/feedbacks \
  -H "Authorization: Bearer $TOKEN"
# → items 배열에 방금 작성한 피드백

# 삭제
curl -X DELETE http://localhost:8000/api/feedbacks/17 \
  -H "Authorization: Bearer $TOKEN"
# → 204

# 3. 관련 영화
curl http://localhost:8000/api/movies/$MOVIE_ID \
  -H "Authorization: Bearer $TOKEN"
# → related_movies 배열에 최대 5개

# 4. 빈 내용 검증
curl -X POST http://localhost:8000/api/movies/$MOVIE_ID/feedbacks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content":""}'
# → 422 EMPTY_CONTENT

# 5. 남의 피드백 삭제 시도
curl -X DELETE http://localhost:8000/api/feedbacks/999 \
  -H "Authorization: Bearer $OTHER_TOKEN"
# → 403 NOT_YOUR_FEEDBACK
```

---

## 이번 주 핵심 메시지

> "피드백"은 댓글이 아닙니다.
> 할머니가 손녀 영상을 보고 남기는 한마디 — 그게 MemoryFlix의 심장입니다.
> 이 기능을 Netflix의 별점이나 댓글 시스템과 혼동하지 마세요.

이 철학을 API 응답 설계에 반영하세요:
- feedback.content — 단순 텍스트가 아니라 "사연"
- member.role — "딸", "할머니" 등 가족 역할이 항상 함께 표시
- created_at — 정확한 시각 (할머니가 언제 보셨는지)

=== CODEX WEEK 4 PROMPT END ===
```

---

## 소연이 해야 할 것 (Week 4)

### Day 18 — 편지지 디자인 검토
Claude가 만든 movie-detail.html의 피드백 편지지 UI 확인:
- "너무 귀여운가? 아니면 너무 시네마틱한가?"
- 할머니 눈높이에서 작성이 쉬운가?
- 보내기 버튼 위치가 명확한가?

→ 피드백을 Claude에게 전달하면 수정

### Day 20 — 할머니 모드 실기기 테스트
진짜 할머니 (또는 60대 이상)에게 직접 써보게 하기:
- mypage.html에서 큰 글씨 모드 켜는 것 테스트
- 영화 보고 피드백 남기는 것 테스트
- "이거 어디 누르면 돼요?" 가 나오면 UX 개선 필요

---

## Claude가 병렬로 할 일 (Week 4 동안)

| Codex 작업 | Claude 동시 작업 |
|-----------|----------------|
| Day 16: Feedbacks API | Day 16-17: movie-detail 피드백 편지지 완성 |
| Day 17: 음성 업로드 | Day 18: 피드백 목록 UI 완성 (가족별 색상) |
| Day 19: 관련 영화 추천 | Day 19: 영화 상세 하단 "이런 영화도" 섹션 |
| Day 20: 통합 | Day 20: 음성 녹음 UI 초안 |

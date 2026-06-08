# Codex 즉시 요청 프롬프트

> **작성일:** 2026-06-08
> **우선순위 순서대로 실행**: Priority 1 → Priority 2 → Priority 3
> **전제:** backend/ 폴더만 수정. frontend/, shared/ 절대 건드리지 마세요.

---

## ✅ 먼저 확인 — 이미 구현된 항목 (요청 불필요)

백엔드 코드를 직접 확인한 결과, 아래는 **이미 구현 완료**:

| 엔드포인트 | 파일 | 상태 |
|-----------|------|------|
| `GET /api/movies/search` | `routers/movies.py` | ✅ 완료 |
| `GET /api/movies/{id}/resume` | `routers/movies.py` | ✅ 완료 |
| `GET /api/feedbacks/family` | `routers/feedbacks.py` | ✅ 완료 |
| `related_movies[]` in detail | `services/movie_service.py` | ✅ 완료 |
| `DELETE /api/feedbacks/{id}` | `routers/feedbacks.py` | ✅ 완료 |

---

## 🔴 Priority 1 — 스트리밍 JWT 쿼리 파라미터 지원

> **왜 필요한가:** `GET /api/movies/{id}/stream`은 현재 `Authorization: Bearer` 헤더를 요구한다.
> 브라우저의 `<video src="...">` 태그는 커스텀 헤더를 보낼 수 없다.
> 로컬 서버에 저장된 영상을 재생하려면 JWT를 URL 쿼리 파라미터로도 받아야 한다.

```
=== CODEX PRIORITY 1 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix `GET /api/movies/{movie_id}/stream` 엔드포인트에 JWT 쿼리 파라미터 지원을 추가해주세요.

## 필수 문서 읽기
1. ./shared/api-spec.md — 인증 규칙 확인
2. ./backend/app/routers/movies.py — stream_movie 함수 현재 코드
3. ./backend/app/dependencies.py — get_current_user 의존성 구조

## 작업 내용

### app/routers/movies.py 수정

`stream_movie` 함수를 아래와 같이 변경:

```python
from fastapi import Query as QueryParam
from app.services.auth_service import decode_access_token  # 또는 기존 JWT 검증 함수

@router.get("/{movie_id}/stream")
def stream_movie(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    range_header: Annotated[str | None, Header(alias="Range")] = None,
    token: str | None = QueryParam(default=None),  # 추가
):
```

동작 규칙:
1. `Authorization: Bearer` 헤더가 있으면 → 기존 방식으로 인증
2. 헤더가 없고 `?token=` 쿼리 파라미터가 있으면 → JWT 검증 후 진행
3. 둘 다 없으면 → 401 반환

### app/dependencies.py 또는 별도 헬퍼 추가

```python
def get_current_user_from_query_or_header(
    token: str | None = QueryParam(default=None),
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> Member:
    raw_token = None
    if authorization and authorization.startswith("Bearer "):
        raw_token = authorization.split(" ", 1)[1]
    elif token:
        raw_token = token
    if not raw_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    # 기존 JWT 검증 로직 재사용
    ...
```

### 보안 주의사항
- 쿼리 파라미터 토큰은 stream 엔드포인트에만 허용 (다른 엔드포인트에는 적용 금지)
- URL 로그에 토큰이 남을 수 있으므로 access_token만 허용 (refresh_token 금지)
- 토큰 만료 시 → 401 반환 (브라우저가 재생 오류로 처리)

## 테스트

```python
# tests/test_stream_auth.py
def test_stream_with_query_token(client, auth_headers, sample_movie_with_video):
    token = auth_headers["Authorization"].replace("Bearer ", "")
    movie_id = sample_movie_with_video.id
    
    # 헤더 방식 (기존)
    res = client.get(f"/api/movies/{movie_id}/stream", headers=auth_headers)
    assert res.status_code in (200, 206, 302, 404)  # 파일 없으면 404 OK
    
    # 쿼리 파라미터 방식 (신규)
    res2 = client.get(f"/api/movies/{movie_id}/stream?token={token}")
    assert res2.status_code in (200, 206, 302, 404)
    
    # 토큰 없음
    res3 = client.get(f"/api/movies/{movie_id}/stream")
    assert res3.status_code == 401

def test_stream_invalid_query_token(client, sample_movie_with_video):
    movie_id = sample_movie_with_video.id
    res = client.get(f"/api/movies/{movie_id}/stream?token=invalid.jwt.token")
    assert res.status_code == 401
```

## 완료 기준
```bash
pytest tests/test_stream_auth.py -v
# → 모두 PASS
```

=== CODEX PRIORITY 1 PROMPT END ===
```

---

## 🟡 Priority 2 — 미디어 업로드 고도화 (Week 3)

> **왜 필요한가:** `upload.html`이 완성됐다. 현재 백엔드 미디어 업로드는 기본 구현만 있음.
> 실제 가족이 사용하려면 썸네일 자동 생성 + EXIF 파싱이 필요하다.

```
=== CODEX PRIORITY 2 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix 미디어 업로드 고도화 (Week 3)를 구현해주세요.

## 필수 문서 읽기
1. ./shared/api-spec.md — #4 Media Upload
2. ./backend/app/routers/media.py — 현재 업로드 구현
3. ./backend/app/models/mediafile.py — MediaFile 모델

## 작업 목록

### Step 1. FFmpeg 영상 썸네일 자동 추출

**app/utils/thumbnail.py 업데이트:**
```python
import subprocess, uuid
from pathlib import Path

UPLOADS_DIR = Path("uploads")

async def generate_video_thumbnail(video_path: str, family_id: int) -> str | None:
    """FFmpeg로 영상 1초 지점 썸네일 추출. 실패 시 None (graceful degradation)."""
    out_dir = UPLOADS_DIR / f"family_{family_id}" / "thumbs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"thumb_{uuid.uuid4().hex}.jpg"
    try:
        result = subprocess.run(
            ["ffmpeg", "-i", video_path, "-ss", "00:00:01",
             "-vframes", "1", "-q:v", "2", str(out_path)],
            capture_output=True, timeout=60
        )
        if result.returncode == 0 and out_path.exists():
            return str(out_path)
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None  # FFmpeg 없는 환경에서도 업로드는 성공해야 함

async def generate_image_thumbnail(image_path: str, family_id: int) -> str:
    """Pillow로 이미지 400px 썸네일."""
    from PIL import Image
    out_dir = UPLOADS_DIR / f"family_{family_id}" / "thumbs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"thumb_{uuid.uuid4().hex}.jpg"
    img = Image.open(image_path)
    img.thumbnail((400, 600), Image.LANCZOS)
    img.save(str(out_path), "JPEG", quality=85)
    return str(out_path)
```

### Step 2. EXIF 파싱

**app/utils/exif_parser.py (신규):**
```python
import piexif
from datetime import datetime

def parse_exif(file_path: str) -> dict:
    result = {"taken_at": None, "gps_lat": None, "gps_lon": None}
    try:
        exif = piexif.load(file_path)
        dt_raw = exif.get("Exif", {}).get(piexif.ExifIFD.DateTimeOriginal)
        if dt_raw:
            result["taken_at"] = datetime.strptime(dt_raw.decode(), "%Y:%m:%d %H:%M:%S")
        gps = exif.get("GPS", {})
        if gps:
            result["gps_lat"] = _dms_to_decimal(gps.get(piexif.GPSIFD.GPSLatitude))
            result["gps_lon"] = _dms_to_decimal(gps.get(piexif.GPSIFD.GPSLongitude))
    except Exception:
        pass
    return result

def _dms_to_decimal(dms) -> float | None:
    if not dms: return None
    d, m, s = [(n / d) for n, d in dms]
    return d + m / 60 + s / 3600
```

### Step 3. POST /api/media/upload 흐름 업데이트

업로드 핸들러:
1. 파일 저장
2. 이미지: EXIF 파싱 → taken_at, gps 저장 + Pillow 썸네일
3. 영상: FFmpeg 썸네일 (실패해도 업로드 성공, thumbnail_url=null)
4. DB 저장

**주의:** MediaFile 모델에 `gps_lat: Float | None`, `gps_lon: Float | None` 컬럼이 없으면 Alembic 마이그레이션 추가.

### Step 4. GET /api/media/library 필터 강화

쿼리 파라미터 추가:
- `file_type`: "photo" | "video" | "all"
- `from_date`, `to_date`: 촬영일 기준 필터
- `sort`: "taken_at_desc" | "uploaded_at_desc"

응답에 `summary` 추가:
```json
"summary": {
  "total_photos": 98,
  "total_videos": 47,
  "total_size_bytes": 2048000000
}
```

## 필요한 패키지 추가 (requirements.txt)
```
piexif
pillow-heif  # HEIC 지원
```

## 테스트
```python
# tests/test_media_thumbnail.py
# tests/test_exif_parser.py
```

## 완료 기준
```bash
# 영상 업로드 → thumbnail_url 값이 null이 아닌 URL
# 사진 업로드 → taken_at이 촬영일 값
pytest tests/test_media_thumbnail.py tests/test_exif_parser.py -v
```

=== CODEX PRIORITY 2 PROMPT END ===
```

---

## 🟢 Priority 3 — 관련 영화 알고리즘 강화 (Week 4)

> **현재 상태:** `related_movies`는 같은 카테고리 최신 5개를 단순 반환.
> **목표:** 같은 등장인물 겹침 우선순위 추가 (api-spec 의도대로).

```
=== CODEX PRIORITY 3 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix `GET /api/movies/{id}` 응답의 `related_movies` 추천 로직을 개선해주세요.

## 현재 상태
`app/services/movie_service.py` → `to_movie_detail()` 내부:
```python
related = (
    db.query(Movie)
    .filter(Movie.family_id == movie.family_id, Movie.id != movie.id)
    .filter(Movie.category == movie.category if movie.category else True)
    .order_by(Movie.created_at.desc())
    .limit(5)
    .all()
)
```

## 개선 목표
우선순위:
1. 같은 카테고리 (현재와 동일)
2. 등장인물 겹침 (people 배열에 같은 member_id 포함)
3. 중복 제거 후 최대 5개

## 구현

**app/services/recommendation_service.py (신규):**
```python
from sqlalchemy.orm import Session, selectinload
from app.models.movie import Movie, movie_people

def get_related_movies(db: Session, movie: Movie, limit: int = 5) -> list[Movie]:
    family_id  = movie.family_id
    current_id = movie.id
    seen: set[int] = set()
    result: list[Movie] = []

    def add_batch(movies):
        for m in movies:
            if m.id not in seen and len(result) < limit:
                seen.add(m.id)
                result.append(m)

    # 1. 같은 카테고리
    if movie.category:
        same_cat = (
            db.query(Movie)
            .options(selectinload(Movie.people))
            .filter(Movie.family_id == family_id, Movie.id != current_id,
                    Movie.category == movie.category)
            .order_by(Movie.created_at.desc())
            .limit(limit)
            .all()
        )
        add_batch(same_cat)

    if len(result) >= limit:
        return result[:limit]

    # 2. 같은 등장인물
    people_ids = [p.id for p in movie.people]
    if people_ids:
        same_people = (
            db.query(Movie)
            .options(selectinload(Movie.people))
            .join(movie_people, Movie.id == movie_people.c.movie_id)
            .filter(
                Movie.family_id == family_id,
                Movie.id != current_id,
                Movie.id.notin_(list(seen)),
                movie_people.c.member_id.in_(people_ids)
            )
            .distinct()
            .order_by(Movie.created_at.desc())
            .limit(limit)
            .all()
        )
        add_batch(same_people)

    return result[:limit]
```

**app/services/movie_service.py 수정:**
```python
from app.services.recommendation_service import get_related_movies

def to_movie_detail(db, movie, member_id):
    related = get_related_movies(db, movie, limit=5)
    return MovieDetail(
        ...
        related_movies=[to_movie_summary(db, item, member_id) for item in related],
    )
```

## 테스트
```python
# tests/test_related_movies.py
def test_related_movies_same_category(client, auth_headers, db, factory):
    # 같은 카테고리 영화 생성 후 related_movies에 포함되는지 확인

def test_related_movies_same_people(client, auth_headers, db, factory):
    # 같은 인물이 등장하는 영화가 related_movies에 우선 포함되는지 확인

def test_related_movies_no_duplicates(client, auth_headers, db, factory):
    # 현재 영화 자신은 related_movies에 포함되지 않는지 확인
```

## 완료 기준
```bash
pytest tests/test_related_movies.py -v
# → 모두 PASS

# 수동 확인
curl http://localhost:8000/api/movies/1 -H "Authorization: Bearer $TOKEN" \
  | python -m json.tool | grep -A20 '"related_movies"'
# → 같은 카테고리 영화 최대 5개, 등장인물 겹치면 우선 포함
```

=== CODEX PRIORITY 3 PROMPT END ===
```

---

## 요약 — 실행 순서

| 순서 | 프롬프트 | 예상 소요 | 완료 후 프론트 효과 |
|------|---------|----------|-------------------|
| 1 | Stream JWT 쿼리 파라미터 | 1-2시간 | `player.html` 로컬 영상 재생 가능 |
| 2 | 미디어 업로드 고도화 | 반나절 | `upload.html` 썸네일 자동 생성 |
| 3 | 관련 영화 알고리즘 강화 | 2-3시간 | `movie-detail.html` 관련 영화 품질 향상 |

> Priority 1이 완료되어야 실제 영상 재생이 가능합니다.
> Priority 2, 3은 병렬 진행 가능합니다.

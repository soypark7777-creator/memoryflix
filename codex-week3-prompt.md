# Codex Week 3 프롬프트 — FFmpeg + 미디어 처리 고도화

> **실행 시점:** Week 3 시작 전 (Day 11, codex-day2-prompt.md 완료 확인 후)
> **전제 조건:** Day 2 완료 — Members/Movies/Media/Likes/Tags 13개 엔드포인트 + pytest PASS
> **이번 목표:** 업로드를 "진짜 쓸 수 있는 것"으로 만들기
> **소연의 역할:** 실제 가족 사진/영상 업로드 테스트 (Day 12)

---

## Day 2 완료 체크 (Week 3 시작 전 필수)

```bash
cd memoryflix/backend

# 1. 전체 테스트 통과
pytest -v
# → Day 1 + Day 2 모두 PASS

# 2. Home API 9개 섹션 반환 확인
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/movies/home
# → sections 배열 9개

# 3. 파일 업로드 작동 확인
curl -X POST http://localhost:8000/api/media/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@test.jpg"
# → url, thumbnail_url 반환

# 4. 시드 데이터 실행 (없으면 건너뜀)
python scripts/seed_data.py
```

---

## 프롬프트 (Codex에 그대로 붙여넣기)

```
=== CODEX WEEK 3 PROMPT START ===

당신은 시니어 Python 백엔드 개발자입니다.
MemoryFlix 백엔드 Week 3: 미디어 처리 고도화를 구현해주세요.

## 필수 문서 읽기 (작업 전 반드시)
1. ./shared/api-spec.md — #4 Media Upload (Single Source of Truth)
2. ./MemoryFlix-CLAUDE.md — #6 DB 스키마 (mediafiles 테이블)
3. ./backend/ — 현재 백엔드 구조 파악
4. ./sprint-plan.md — Week 3 Codex 트랙

## 작업 범위
./backend/ 폴더만 수정. frontend/, shared/ 절대 건드리지 마세요.

---

## Step 1. FFmpeg 영상 썸네일 자동 추출 (Day 11)

### 목표
영상 업로드 시 FFmpeg로 1초 지점 썸네일 자동 생성.
Day 2에서 placeholder로 남긴 video thumbnail을 실제로 구현.

### 설치 확인
```bash
ffmpeg -version
# 없으면: sudo apt install ffmpeg (Linux) / brew install ffmpeg (Mac)
```

### 구현
app/utils/thumbnail.py 수정:

```python
import subprocess, uuid, os
from pathlib import Path

UPLOADS_DIR = Path("uploads")

async def generate_video_thumbnail(video_path: str, family_id: int) -> str | None:
    """FFmpeg로 영상 1초 지점 썸네일 추출. 실패 시 None 반환."""
    out_dir = UPLOADS_DIR / f"family_{family_id}" / "thumbs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"thumb_{uuid.uuid4().hex}.jpg"
    
    try:
        result = subprocess.run(
            ["ffmpeg", "-i", video_path,
             "-ss", "00:00:01", "-vframes", "1",
             "-q:v", "2", str(out_path)],
            capture_output=True, timeout=60
        )
        if result.returncode == 0 and out_path.exists():
            return str(out_path)
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None

async def generate_image_thumbnail(image_path: str, family_id: int) -> str:
    """Pillow로 이미지 400px 썸네일 생성."""
    from PIL import Image
    out_dir = UPLOADS_DIR / f"family_{family_id}" / "thumbs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"thumb_{uuid.uuid4().hex}.jpg"
    
    img = Image.open(image_path)
    img.thumbnail((400, 600), Image.LANCZOS)
    
    # HEIC 지원: pillow-heif 설치 시
    img.save(str(out_path), "JPEG", quality=85)
    return str(out_path)
```

POST /api/media/upload 흐름 업데이트:
1. 파일 저장
2. 이미지: Pillow 썸네일 생성
3. 영상: FFmpeg 썸네일 생성 (실패해도 업로드는 성공)
4. DB에 url + thumbnail_url 저장

---

## Step 2. 청크 업로드 (Day 12) — 큰 영상 파일 처리

### 왜 필요한가
모바일로 찍은 원본 영상은 500MB가 넘을 수 있음.
FastAPI 기본 설정으로는 대용량 업로드 시 타임아웃.

### 구현

app/routers/media.py에 청크 업로드 엔드포인트 추가:

#### a. 청크 업로드 시작
POST /api/media/upload/init

Request:
{
  "filename": "family_trip.mp4",
  "total_size": 524288000,
  "total_chunks": 50,
  "file_type": "video"
}

Response 201:
{
  "success": true,
  "data": {
    "upload_id": "uuid-string",
    "chunk_size": 10485760
  }
}

#### b. 청크 업로드
POST /api/media/upload/chunk
- multipart: upload_id, chunk_index (0-based), chunk (binary)
- 청크를 임시 폴더에 저장: uploads/tmp/{upload_id}/chunk_{index}

Response 200:
{
  "success": true,
  "data": { "received": 3, "total": 50 }
}

#### c. 청크 완료 (merge)
POST /api/media/upload/complete

Request: { "upload_id": "uuid-string" }

동작:
1. 모든 청크 순서대로 합치기
2. 파일 MIME 검증
3. FFmpeg 썸네일 생성
4. MediaFile DB 저장
5. 임시 청크 삭제

Response 201: 기존 업로드와 동일한 MediaFile 응답

#### d. 임시 파일 정리 (백그라운드 태스크)
- 24시간 이상 된 tmp 청크 폴더 자동 삭제
- FastAPI BackgroundTasks 사용

---

## Step 3. EXIF 데이터 파싱 (Day 13)

### 목표
사진 업로드 시 촬영일시/GPS 위치를 자동 추출해서 DB에 저장.

### 설치
pip install piexif

### 구현
app/utils/exif_parser.py (NEW):

```python
import piexif
from datetime import datetime
from pathlib import Path

def parse_exif(file_path: str) -> dict:
    """
    Returns:
      {
        "taken_at": datetime | None,
        "gps_lat": float | None,
        "gps_lon": float | None,
        "location_hint": str | None  # "서울특별시" 수준 (역지오코딩은 추후)
      }
    """
    result = {"taken_at": None, "gps_lat": None, "gps_lon": None, "location_hint": None}
    try:
        exif = piexif.load(file_path)
        
        # 촬영 일시
        dt_raw = exif.get("Exif", {}).get(piexif.ExifIFD.DateTimeOriginal)
        if dt_raw:
            result["taken_at"] = datetime.strptime(
                dt_raw.decode(), "%Y:%m:%d %H:%M:%S"
            )
        
        # GPS
        gps = exif.get("GPS", {})
        if gps:
            result["gps_lat"] = _dms_to_decimal(gps.get(piexif.GPSIFD.GPSLatitude))
            result["gps_lon"] = _dms_to_decimal(gps.get(piexif.GPSIFD.GPSLongitude))
    except Exception:
        pass  # EXIF 없는 사진이면 그냥 None
    return result

def _dms_to_decimal(dms) -> float | None:
    if not dms:
        return None
    d, m, s = [(n / d) for n, d in dms]
    return d + m / 60 + s / 3600
```

POST /api/media/upload 업데이트:
- 이미지 업로드 시 자동으로 EXIF 파싱
- taken_at이 있으면 mediafile.taken_at에 저장
- GPS 좌표는 mediafile 테이블에 gps_lat, gps_lon 컬럼 추가 (Alembic 마이그레이션)

---

## Step 4. 미디어 라이브러리 고도화 (Day 14)

### GET /api/media/library 개선

쿼리 파라미터:
- file_type: "photo" | "video" | "all" (default: "all")
- page, size: 페이지네이션 (default: page=1, size=20)
- from_date, to_date: 촬영일 기준 필터 (ISO 8601 date)
- sort: "taken_at_desc" | "uploaded_at_desc" (default: uploaded_at_desc)

응답에 추가:
```json
{
  "success": true,
  "data": {
    "items": [...],
    "page": 1,
    "size": 20,
    "total": 145,
    "has_next": true,
    "summary": {
      "total_photos": 98,
      "total_videos": 47,
      "total_size_bytes": 2048000000
    }
  }
}
```

---

## Step 5. 업로드 진행률 WebSocket (Day 15 — 선택)

### 간단한 폴링 방식으로 먼저 (WebSocket은 복잡)

#### GET /api/media/upload/status/{upload_id}

청크 업로드 진행 상황 폴링용:
```json
{
  "success": true,
  "data": {
    "upload_id": "uuid",
    "received_chunks": 12,
    "total_chunks": 50,
    "percent": 24,
    "status": "uploading"
  }
}
```

프론트에서 500ms마다 폴링해서 진행 바 업데이트.

WebSocket 버전은 Grok 통합(Week 7)과 함께 구현하는 것이 효율적.

---

## 추가 파일 목록

### 새 파일
- app/utils/thumbnail.py (업데이트)
- app/utils/exif_parser.py (NEW)
- app/schemas/upload.py (NEW) — 청크 업로드 스키마
- app/services/chunk_upload_service.py (NEW)

### 수정 파일
- app/routers/media.py — 청크 업로드 엔드포인트 추가
- app/models/mediafile.py — gps_lat, gps_lon 컬럼 추가
- requirements.txt — piexif 추가

### 마이그레이션
- alembic/versions/YYYYMMDD_add_gps_to_mediafile.py

### 테스트
- tests/test_media_thumbnail.py
- tests/test_exif_parser.py
- tests/test_chunk_upload.py
- tests/test_media_library_filter.py

---

## 완료 기준

```bash
# 1. 전체 테스트 PASS
pytest -v

# 2. 영상 썸네일 자동 생성
curl -X POST http://localhost:8000/api/media/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sample.mp4"
# → thumbnail_url이 null이 아닌 실제 URL

# 3. 이미지 EXIF 파싱
curl -X POST http://localhost:8000/api/media/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@photo_with_exif.jpg"
# → taken_at이 촬영일 값

# 4. 청크 업로드 흐름
# a. POST /api/media/upload/init → upload_id 받기
# b. 10MB씩 나눠서 /upload/chunk로 전송
# c. POST /api/media/upload/complete → 완성된 파일 URL 받기

# 5. 라이브러리 필터
curl "http://localhost:8000/api/media/library?file_type=video&page=1&size=5" \
  -H "Authorization: Bearer $TOKEN"
# → 영상만 필터링, 페이지네이션 작동
```

---

## 알려진 주의사항

1. **FFmpeg 없는 환경**: 없으면 thumbnail_url=null 반환하고 에러 미발생 (graceful degradation)
2. **HEIC 포맷**: iOS 사진은 .heic로 올 수 있음. pillow-heif 패키지 설치 후 처리
3. **청크 임시 파일**: 서버 재시작 시 진행 중인 청크는 정리 필요 (startup event에 cleanup 추가)
4. **동시 업로드**: upload_id를 UUID로 격리하므로 동시 업로드는 자동으로 처리됨

=== CODEX WEEK 3 PROMPT END ===
```

---

## 소연이 해야 할 것 (Week 3)

### Day 12 (Codex 작업 중)
실제 가족 사진 10-20장으로 테스트:
```bash
# Swagger UI: http://localhost:8000/docs
# POST /api/media/upload 에서 실제 사진 업로드 테스트
# → thumbnail_url이 잘 생성되는지 확인
# → 한국 여행 사진이면 GPS 좌표가 파싱되는지 확인
```

### Day 15 (주말)
업로드 흐름을 가족 1명에게 보여주고 피드백 받기:
- "이거 어떻게 쓰는지 직관적이에요?"
- "사진이 잘 올라가요?"
- 느린 부분, 헷갈리는 부분 메모

---

## Claude가 병렬로 할 일 (Week 3 동안)

Codex가 백엔드 작업 중인 동안 Claude(나)는:
- **Day 11-12**: `upload.html` — 드래그 앤 드롭 업로드 UI
- **Day 13**: 업로드 진행률 UI (프로그레스 바 + 필름 릴 애니메이션)
- **Day 14**: 업로드 완료 후 라이브러리 갱신 연동

Codex Week 3 완료 후 → Claude가 실제 API와 연결.

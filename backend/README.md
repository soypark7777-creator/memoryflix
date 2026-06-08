# Backend Setup Report

## Completed
- [x] Project structure created
- [x] FastAPI + SQLAlchemy + Alembic setup
- [x] DB migration v1
- [x] Auth/family endpoints 5개
- [x] pytest tests 7개

## Next Step (Day 2)
- [x] /api/movies/home implementation
- [x] /api/members implementation
- [x] Media upload setup

## Backend Day 2 Report
- [x] Members 2 endpoints
- [x] Movies 5 endpoints
- [x] Media Upload 3 endpoints
- [x] Likes toggle
- [x] View Tracking
- [x] Tags list
- [x] Family isolation on protected resource endpoints
- [x] Seed script: `scripts/seed_data.py`
- [x] pytest coverage for Day 1 + Day 2

## Next Step (Day 3)
- [x] Feedback endpoints
- [ ] FFmpeg video thumbnails
- [ ] Future S3/R2 storage migration

## Backend Day 3 Report
- [x] `GET /api/movies/{movie_id}/feedbacks`
- [x] `POST /api/movies/{movie_id}/feedbacks`
- [x] `DELETE /api/feedbacks/{feedback_id}`
- [x] Empty feedback validation with `EMPTY_CONTENT`
- [x] Family isolation for feedback list/create/delete
- [x] Owner/admin-only feedback deletion

## Next Recommended Backend Steps
- [x] FFmpeg video thumbnail extraction
- [x] Storage abstraction upgrade for S3/R2
- [x] Video streaming range request
- [x] Family feedback timeline
- [x] Movie resume API
- [x] Movie search API
- [ ] Audio feedback upload endpoint

## Backend Week 5 Support Report
- [x] `GET /api/movies/{movie_id}/stream`
- [x] `GET /api/movies/{movie_id}/resume`
- [x] `GET /api/movies/search?q=...`
- [x] `GET /api/feedbacks/family`
- [x] Range request response with `206 Partial Content`
- [x] Family isolation preserved on all added endpoints

## Storage Notes
- Default storage is local: `STORAGE_BACKEND=local`.
- Uploaded files are saved under `backend/uploads/family_{family_id}/`.
- Static files are served from `/uploads`.
- Video thumbnails are generated with FFmpeg when `FFMPEG_PATH` is available.
- S3/R2 can be enabled with:
  - `STORAGE_BACKEND=s3`
  - `S3_BUCKET_NAME`
  - `S3_ENDPOINT_URL` for R2-compatible storage
  - `S3_PUBLIC_BASE_URL` for CDN/public asset URLs

## Known Issues
- MySQL must have `memoryflix_db` created before running `alembic upgrade head`.
- Test suite uses in-memory SQLite so it can run without a local MySQL server.

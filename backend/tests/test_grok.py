import pytest

from app.models.grok_job import GrokJob, GrokJobStatus
from app.models.mediafile import MediaFile
from app.models.movie import Movie
from app.services.grok_mock_worker import process_mock_grok_jobs_once
from app.services.grok_worker_real import process_real_grok_job


def _create_media_files(
    db_session,
    family_id: int = 1,
    uploaded_by: int = 1,
    count: int = 3,
    file_type: str = "photo",
) -> list[MediaFile]:
    files = []
    for index in range(count):
        suffix = "mp4" if file_type == "video" else ("mp3" if file_type == "audio" else "jpg")
        media = MediaFile(
            family_id=family_id,
            uploaded_by=uploaded_by,
            file_type=file_type,
            url=f"http://localhost:8000/uploads/family_{family_id}/{file_type}-{index}.{suffix}",
        )
        db_session.add(media)
        files.append(media)
    db_session.commit()
    for media in files:
        db_session.refresh(media)
    return files


def test_generate_movie_success(client, auth_headers, db_session):
    media_files = _create_media_files(db_session)
    media_ids = [media.id for media in media_files]

    response = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": media_ids, "mood": "warm", "title_hint": "Spring Family Trip"},
    )

    body = response.json()
    assert response.status_code == 202
    assert body["data"]["status"] == "pending"
    assert body["data"]["job_id"] > 0

    detail = client.get(f"/api/grok/jobs/{body['data']['job_id']}", headers=auth_headers)
    assert detail.json()["data"]["title_hint"] == "Spring Family Trip"


def test_generate_movie_not_enough_media(client, auth_headers, db_session):
    media_files = _create_media_files(db_session, count=2)

    response = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": [media.id for media in media_files]},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "NOT_ENOUGH_MEDIA"


def test_generate_movie_accepts_one_video(client, auth_headers, db_session):
    media_files = _create_media_files(db_session, count=1, file_type="video")

    response = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": [media_files[0].id], "mood": "warm", "title_hint": "Uploaded Family Video"},
    )

    body = response.json()
    assert response.status_code == 202
    assert body["success"] is True
    job = db_session.get(GrokJob, body["data"]["job_id"])
    assert job.source_files == [media_files[0].id]


def test_generate_movie_ignores_audio_media(client, auth_headers, db_session):
    media_files = _create_media_files(db_session, count=3, file_type="audio")

    response = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": [media.id for media in media_files], "mood": "warm"},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "NOT_ENOUGH_MEDIA"


def test_get_job_status(client, auth_headers, db_session):
    job = GrokJob(family_id=1, member_id=1, status=GrokJobStatus.pending, source_files=[1, 2, 3])
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    response = client.get(f"/api/grok/jobs/{job.id}", headers=auth_headers)

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["status"] == "pending"
    assert body["data"]["progress_percent"] == 0


def test_list_my_jobs(client, auth_headers, db_session):
    job = GrokJob(
        family_id=1,
        member_id=1,
        status=GrokJobStatus.pending,
        source_files=[1, 2, 3],
        title_hint="Grandma Birthday",
    )
    db_session.add(job)
    db_session.commit()

    response = client.get("/api/grok/jobs", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["data"]["total"] >= 1
    assert response.json()["data"]["items"][0]["title_hint"] == "Grandma Birthday"


def test_get_job_wrong_family(client, auth_headers, db_session):
    job = GrokJob(family_id=1, member_id=1, status=GrokJobStatus.pending, source_files=[1, 2, 3])
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)
    other = client.post(
        "/api/families/create",
        json={
            "family_name": "Other Grok Family",
            "admin_email": "other-grok@example.com",
            "admin_password": "password123!",
            "admin_display_name": "Other",
            "admin_role": "admin",
        },
    )
    other_headers = {"Authorization": f"Bearer {other.json()['data']['access_token']}"}

    response = client.get(f"/api/grok/jobs/{job.id}", headers=other_headers)

    assert response.status_code == 403


def test_generate_invalid_mood(client, auth_headers, db_session):
    media_files = _create_media_files(db_session)

    response = client.post(
        "/api/grok/generate",
        headers=auth_headers,
        json={"media_ids": [media.id for media in media_files], "mood": "invalid_mood"},
    )

    assert response.status_code == 422


def test_admin_can_update_job_status(client, auth_headers, db_session):
    job = GrokJob(family_id=1, member_id=1, status=GrokJobStatus.pending, source_files=[1, 2, 3])
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    response = client.patch(
        f"/api/grok/jobs/{job.id}/status",
        headers=auth_headers,
        json={"status": "processing", "progress_percent": 45, "current_step": "Selecting memories"},
    )

    body = response.json()
    assert response.status_code == 200
    assert body["data"]["status"] == "processing"
    assert body["data"]["progress_percent"] == 45


def test_mock_worker_completes_job_and_creates_movie(client, auth_headers, db_session):
    job = GrokJob(
        family_id=1,
        member_id=1,
        status=GrokJobStatus.pending,
        source_files=[1, 2, 3],
        title_hint="Mock Generated Trip",
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    for _ in range(5):
        process_mock_grok_jobs_once(db_session)
        db_session.refresh(job)

    movie = db_session.get(Movie, job.result_movie_id)
    assert job.status == GrokJobStatus.completed
    assert job.progress_percent == 100
    assert movie is not None
    assert movie.title == "Mock Generated Trip"
    assert movie.family_id == job.family_id
    assert movie.grok_generated is True


def test_mock_worker_fails_job_when_title_hint_is_fail(client, auth_headers, db_session):
    job = GrokJob(
        family_id=1,
        member_id=1,
        status=GrokJobStatus.pending,
        source_files=[1, 2, 3],
        title_hint="fail",
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    process_mock_grok_jobs_once(db_session)
    db_session.refresh(job)

    assert job.status == GrokJobStatus.failed
    assert job.result_movie_id is None
    assert job.error_message == "Mock failure requested by title_hint=fail."


class FakeFFmpegService:
    async def compose_movie(self, media_paths, output_path, duration_sec, include_music):
        assert len(media_paths) == 3
        assert duration_sec == 120
        assert include_music is False
        with open(output_path, "wb") as file:
            file.write(b"fake mp4")
        return output_path


@pytest.mark.asyncio
async def test_real_worker_composes_local_movie(db_session, tmp_path, monkeypatch):
    import app.services.grok_worker_real as real_worker
    import app.services.storage_service as storage_service

    upload_root = tmp_path / "uploads"
    family_dir = upload_root / "family_1"
    family_dir.mkdir(parents=True)
    monkeypatch.setattr(storage_service, "UPLOAD_ROOT", upload_root)
    monkeypatch.setattr(real_worker, "UPLOAD_ROOT", upload_root)

    media_ids = []
    for index in range(3):
        source = family_dir / f"source_{index}.jpg"
        source.write_bytes(b"image")
        media = MediaFile(
            family_id=1,
            uploaded_by=1,
            file_type="photo",
            url=f"/uploads/family_1/source_{index}.jpg",
            thumbnail_url=f"/uploads/family_1/source_{index}_thumb.jpg",
        )
        db_session.add(media)
        db_session.flush()
        media_ids.append(media.id)
    job = GrokJob(
        family_id=1,
        member_id=1,
        status=GrokJobStatus.pending,
        source_files=media_ids,
        title_hint="Real Generated Trip",
        duration_target_sec=120,
        include_music=False,
        mood="cinematic",
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    await process_real_grok_job(db_session, job, FakeFFmpegService())
    db_session.refresh(job)

    movie = db_session.get(Movie, job.result_movie_id)
    assert job.status == GrokJobStatus.completed, job.error_message
    assert job.progress_percent == 100
    assert movie is not None
    assert movie.title == "Real Generated Trip"
    assert movie.video_url == f"/uploads/family_1/generated/grok_job_{job.id}.mp4"
    assert (family_dir / "generated" / f"grok_job_{job.id}.mp4").exists()

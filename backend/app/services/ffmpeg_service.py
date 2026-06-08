import asyncio
import shutil
import subprocess
import tempfile
from pathlib import Path

from app.config import settings


VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv"}
FRAME_RATE = 30
WIDTH = 1280
HEIGHT = 720


class FFmpegService:
    """Compose uploaded media into a browser-playable mp4."""

    async def compose_movie(
        self,
        media_paths: list[str],
        output_path: str,
        duration_sec: int,
        include_music: bool,
    ) -> str:
        return await asyncio.to_thread(
            self._compose_movie_sync,
            [Path(path) for path in media_paths],
            Path(output_path),
            duration_sec,
            include_music,
        )

    def _compose_movie_sync(
        self,
        media_paths: list[Path],
        output_path: Path,
        duration_sec: int,
        include_music: bool,
    ) -> str:
        valid_paths = [path for path in media_paths if path.exists() and path.is_file()]
        if not valid_paths:
            raise ValueError("NO_LOCAL_MEDIA")
        if not shutil.which(settings.FFMPEG_PATH) and not Path(settings.FFMPEG_PATH).exists():
            raise RuntimeError("FFMPEG_NOT_FOUND")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        total_duration = max(3, duration_sec or 30)
        segment_duration = max(2, total_duration / len(valid_paths))

        with tempfile.TemporaryDirectory(prefix="memoryflix_ffmpeg_") as temp_dir:
            temp_root = Path(temp_dir)
            segments: list[Path] = []
            for index, media_path in enumerate(valid_paths):
                segment = temp_root / f"segment_{index:03d}.mp4"
                self._render_segment(media_path, segment, segment_duration)
                segments.append(segment)

            concat_file = temp_root / "concat.txt"
            concat_file.write_text(
                "".join(f"file '{segment.as_posix()}'\n" for segment in segments),
                encoding="utf-8",
            )
            self._run(
                [
                    settings.FFMPEG_PATH,
                    "-y",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(concat_file),
                    "-c",
                    "copy",
                    "-movflags",
                    "+faststart",
                    str(output_path),
                ]
            )
        return str(output_path)

    def _render_segment(self, media_path: Path, segment_path: Path, duration: float) -> None:
        video_filter = (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
            f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,format=yuv420p"
        )
        if media_path.suffix.lower() in VIDEO_EXTENSIONS:
            command = [
                settings.FFMPEG_PATH,
                "-y",
                "-i",
                str(media_path),
                "-t",
                f"{duration:.2f}",
                "-vf",
                video_filter,
                "-an",
                "-r",
                str(FRAME_RATE),
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                str(segment_path),
            ]
        else:
            command = [
                settings.FFMPEG_PATH,
                "-y",
                "-loop",
                "1",
                "-t",
                f"{duration:.2f}",
                "-i",
                str(media_path),
                "-vf",
                video_filter,
                "-r",
                str(FRAME_RATE),
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                str(segment_path),
            ]
        self._run(command)

    def _run(self, command: list[str]) -> None:
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=120)

"""Burn SRT subtitles into a video using FFmpeg (libass)."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg


def _subtitles_vf_arg(srt_path: Path) -> str:
    """Build the `-vf subtitles=…` value; quote path for spaces/special chars."""
    p = srt_path.expanduser().resolve().as_posix()
    escaped = p.replace("'", r"\'")
    return f"subtitles='{escaped}':charenc=UTF-8"


def _ffmpeg_exe(explicit: str | None) -> str:
    if explicit:
        return explicit
    from_path = shutil.which("ffmpeg")
    if from_path:
        return from_path
    return imageio_ffmpeg.get_ffmpeg_exe()


def burn_captions(
    video_path: str | Path,
    srt_path: str | Path,
    output_path: str | Path,
    *,
    ffmpeg_exe: str | None = None,
) -> Path:
    video_path = Path(video_path)
    srt_path = Path(srt_path)
    output_path = Path(output_path)
    if not video_path.is_file():
        raise FileNotFoundError(f"No such file: {video_path}")
    if not srt_path.is_file():
        raise FileNotFoundError(f"No such file: {srt_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg = _ffmpeg_exe(ffmpeg_exe)
    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-i",
        str(video_path.resolve()),
        "-vf",
        _subtitles_vf_arg(srt_path),
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-crf",
        "23",
        "-preset",
        "medium",
        "-movflags",
        "+faststart",
        str(output_path.resolve()),
    ]
    subprocess.run(cmd, check=True)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Burn an SRT file into a video (hard subtitles).",
    )
    parser.add_argument(
        "-v",
        "--video",
        type=Path,
        default=Path("videos/sample.mp4"),
        help="Input video (default: videos/sample.mp4)",
    )
    parser.add_argument(
        "-s",
        "--srt",
        type=Path,
        default=Path("subs/sample.srt"),
        help="SRT subtitle file (default: subs/sample.srt)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output video (default: videos/<video_stem>_captioned.mp4)",
    )
    parser.add_argument(
        "--ffmpeg",
        default=None,
        help="Path to ffmpeg binary (default: PATH, then imageio-ffmpeg)",
    )
    args = parser.parse_args()
    out = (
        args.output
        if args.output is not None
        else Path("videos") / f"{args.video.stem}_captioned.mp4"
    )
    path = burn_captions(args.video, args.srt, out, ffmpeg_exe=args.ffmpeg)
    print(f"Wrote {path.resolve()}")


if __name__ == "__main__":
    main()

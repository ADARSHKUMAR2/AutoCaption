"""Extract audio from a video file using MoviePy."""

from __future__ import annotations

import argparse
from pathlib import Path

from moviepy import VideoFileClip


def extract_audio(
    video_path: str | Path,
    audio_path: str | Path,
    *,
    logger: str | None = None,
) -> None:
    video_path = Path(video_path)
    audio_path = Path(audio_path)
    if not video_path.is_file():
        raise FileNotFoundError(f"No such file: {video_path}")
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    with VideoFileClip(str(video_path)) as clip:
        if clip.audio is None:
            raise ValueError(f"No audio track in {video_path}")
        clip.audio.write_audiofile(str(audio_path), logger=logger)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract audio from a video file.")
    parser.add_argument("video", type=Path, help="Input video path")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output audio path (default: audios/<video_stem>.wav under the current directory)",
    )
    args = parser.parse_args()
    out = (
        args.output
        if args.output is not None
        else Path("audios") / f"{args.video.stem}.wav"
    )
    extract_audio(args.video, out)


if __name__ == "__main__":
    main()

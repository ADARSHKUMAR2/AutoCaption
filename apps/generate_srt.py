"""Transcribe audio with Whisper and write subtitles as SRT."""

from __future__ import annotations

import argparse
import datetime
from pathlib import Path

import srt
import whisper


def segments_to_srt(segments: list[dict]) -> list[srt.Subtitle]:
    subs: list[srt.Subtitle] = []
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text:
            continue
        subs.append(
            srt.Subtitle(
                index=0,
                start=datetime.timedelta(seconds=float(seg["start"])),
                end=datetime.timedelta(seconds=float(seg["end"])),
                content=text,
            )
        )
    for i, sub in enumerate(subs, start=1):
        sub.index = i
    return subs


def generate_srt(
    audio_path: str | Path,
    output_path: str | Path,
    *,
    model_size: str = "base",
    model: whisper.Whisper | None = None,
    task: str = "transcribe",
    language: str | None = None,
) -> Path:
    audio_path = Path(audio_path)
    output_path = Path(output_path)
    if not audio_path.is_file():
        raise FileNotFoundError(
            f"No audio file at {audio_path.resolve()!s}. "
            "Run `python extract_audio.py videos/your.mp4` first, or pass `-a`."
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    loaded = model or whisper.load_model(model_size)
    decode_kwargs: dict = {"verbose": False, "task": task}
    if language:
        decode_kwargs["language"] = language
    result = loaded.transcribe(str(audio_path), **decode_kwargs)
    segments = result.get("segments") or []
    subs = segments_to_srt(segments)
    output_path.write_text(srt.compose(subs), encoding="utf-8")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate an SRT subtitle file from audio using Whisper.",
    )
    parser.add_argument(
        "-a",
        "--audio",
        type=Path,
        default=Path("audios/sample.wav"),
        help="Input audio path (default: audios/sample.wav)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output .srt path (default: subs/<audio_stem>.srt)",
    )
    parser.add_argument(
        "-m",
        "--model",
        default="base",
        help='Whisper model size (default: "base")',
    )
    parser.add_argument(
        "--task",
        choices=("transcribe", "translate"),
        default="transcribe",
        help="transcribe = same language; translate = to English",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Force language code (e.g. hi, es). Default: auto-detect.",
    )
    args = parser.parse_args()
    out = (
        args.output
        if args.output is not None
        else Path("subs") / f"{args.audio.stem}.srt"
    )
    path = generate_srt(
        args.audio,
        out,
        model_size=args.model,
        task=args.task,
        language=args.language,
    )
    print(f"Wrote {path.resolve()}")


if __name__ == "__main__":
    main()

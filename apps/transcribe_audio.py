import argparse
from pathlib import Path

import whisper


def transcribe(audio_path: str | Path, *, model_size: str = "base") -> dict:
    audio_path = Path(audio_path)
    if not audio_path.is_file():
        raise FileNotFoundError(
            f"No audio file at {audio_path.resolve()!s}. "
            "Run `python extract_audio.py videos/your.mp4` first, or pass `-a`."
        )
    model = whisper.load_model(model_size)
    result = model.transcribe(str(audio_path))

    print("\n Transcription result")
    print(result["text"])

    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Transcribe audio with Whisper.")
    parser.add_argument(
        "-a",
        "--audio",
        type=Path,
        default=Path("audios/sample.wav"),
        help="Path to audio file (default: audios/sample.wav)",
    )
    parser.add_argument(
        "-m",
        "--model",
        default="base",
        help='Whisper model size (default: "base")',
    )
    args = parser.parse_args()
    transcribe(args.audio, model_size=args.model)

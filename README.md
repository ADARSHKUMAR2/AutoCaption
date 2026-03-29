# AutoCaption

## Setup

Requires **Python 3.12+**. From the repo root:

```bash
cd /Users/adarsh/AutoCaption
```

### Virtual environment (optional but recommended)

If you don’t have a `.venv` yet:

```bash
uv venv
```

Activate it (or prefix commands with `uv run`).

```bash
source .venv/bin/activate
```

### Install this project

```bash
uv pip install -e .
```

### Whisper (OpenAI)

**openai-whisper** is listed in `pyproject.toml` and installed with `uv pip install -e .` above. After that, `import whisper` should resolve in the IDE if the interpreter is this project’s `.venv` (**Command Palette → “Python: Select Interpreter”** → choose `./.venv/bin/python`).

To install the latest code straight from GitHub instead of PyPI:

```bash
uv pip install git+https://github.com/openai/whisper.git
```

Optional GPU / tokenizer extras (when using the Git URL):

```bash
uv pip install "git+https://github.com/openai/whisper.git#egg=whisper[tiktoken]"
```

Git must be available on your `PATH` for the `git+https://…` URL to work.

### FFmpeg (bundled in the venv)

This project depends on **imageio-ffmpeg**, which ships an FFmpeg binary inside the environment. Whisper expects a `ffmpeg` command on `PATH`; link it into `.venv/bin` after installs:

```bash
ln -sf "$(.venv/bin/python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")" .venv/bin/ffmpeg
```

Check:

```bash
ffmpeg -version
```

If you recreate `.venv`, run `uv pip install -e .` again, then the `ln -sf` line above.

### System FFmpeg (alternative)

On macOS with Homebrew:

```bash
brew install ffmpeg
```

Then you don’t need the `ln -sf` step.

## Run

```bash
python main.py
```

### Extract audio from a video

Uses **MoviePy** (FFmpeg under the hood). With the venv active, from the repo root:

```bash
python apps/extract_audio.py path/to/video.mp4
```

Default output is **`audios/<video_stem>.wav`** (relative to where you run the command; the `audios` folder is created if needed). Example:

```bash
python apps/extract_audio.py videos/sample.mp4
# writes audios/sample.wav
```

Set the path explicitly:

```bash
python apps/extract_audio.py path/to/video.mp4 -o path/to/audio.wav
```

### Transcribe audio (Whisper)

From the repo root, after you have a file like **`audios/sample.wav`** (e.g. from the step above):

```bash
python apps/transcribe_audio.py
```

Another file or model size:

```bash
python apps/transcribe_audio.py -a audios/other.wav -m small
```

### Generate SRT subtitles

Writes **`subs/<stem>.srt`** by default (creates `subs/` if needed):

```bash
python apps/generate_srt.py
```

Custom paths or model:

```bash
python apps/generate_srt.py -a audios/sample.wav -o subs/sample.srt -m base
```

Original language vs English subtitles (CLI):

```bash
python apps/generate_srt.py -a audios/sample.wav --task translate
python apps/generate_srt.py -a audios/sample.wav --language hi
```

### Web UI (Streamlit)

Upload a video in the browser and download a version with burned-in subtitles (same pipeline as the CLI). From the repo root, with the venv active:

```bash
streamlit run apps/app.py
```

The first run may download the Whisper weights for the model you choose in the UI.

### Burn subtitles into the video

Hard-encodes subtitles with FFmpeg (`libx264` + copied audio). Defaults: **`videos/sample.mp4`**, **`subs/sample.srt`**, output **`videos/sample_captioned.mp4`**:

```bash
python apps/burn_captions.py
```

Custom paths:

```bash
python apps/burn_captions.py -v videos/sample.mp4 -s subs/sample.srt -o videos/out.mp4
```

"""Streamlit UI: upload a video, add burned-in subtitles, download the result."""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

import streamlit as st

# Running `streamlit run apps/app.py` puts `apps/` on sys.path — ensure project root is visible.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import whisper
from apps.burn_captions import burn_captions
from apps.extract_audio import extract_audio
from apps.generate_srt import generate_srt


@st.cache_resource(show_spinner=False)
def _load_whisper(model_size: str) -> whisper.Whisper:
    return whisper.load_model(model_size)


def _safe_stem(name: str) -> str:
    stem = Path(name).stem
    out = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in stem)[:80]
    return out or "video"


def main() -> None:
    st.set_page_config(page_title="AutoCaption", page_icon="🎬")
    st.title("AutoCaption")
    st.caption("Upload a video → Whisper subtitles → download with burned-in captions.")

    uploaded = st.file_uploader(
        "Video file",
        type=["mp4", "mov", "mkv", "webm", "avi"],
    )
    if uploaded is not None:
        _key = f"{uploaded.name}:{uploaded.size}"
        if st.session_state.get("_ac_upload_key") != _key:
            st.session_state["_ac_upload_key"] = _key
            st.session_state.pop("download_bytes", None)
            st.session_state.pop("download_name", None)
    model_size = st.selectbox(
        "Whisper model",
        options=["tiny", "base", "small", "medium", "large"],
        index=1,
        help="Larger models are more accurate and slower.",
    )
    task = st.radio(
        "Subtitle language",
        options=("transcribe", "translate"),
        horizontal=True,
        help="Transcribe: keep original language. Translate: subtitle text in English.",
    )
    language = st.text_input(
        "Force language (optional)",
        placeholder="e.g. hi, es — leave empty for auto-detect",
        help="ISO-639-1 code. Leave blank to let Whisper detect.",
    ).strip() or None

    if uploaded is None:
        st.info("Upload a video to get started.")
        return

    if st.button("Generate video with subtitles", type="primary"):
        stem = _safe_stem(uploaded.name)
        suffix = Path(uploaded.name).suffix or ".mp4"
        work = Path(tempfile.mkdtemp(prefix="autocaption_"))
        st.session_state.pop("download_bytes", None)
        st.session_state.pop("download_name", None)

        video_in = work / f"{stem}{suffix}"
        audio_wav = work / f"{stem}.wav"
        srt_path = work / f"{stem}.srt"
        video_out = work / f"{stem}_captioned.mp4"

        try:
            video_in.write_bytes(uploaded.getvalue())

            with st.status("Working…", expanded=True) as status:
                status.write("Extracting audio…")
                extract_audio(video_in, audio_wav, logger=None)

                status.write("Transcribing with Whisper (this may take a while)…")
                model = _load_whisper(model_size)
                generate_srt(
                    audio_wav,
                    srt_path,
                    model_size=model_size,
                    model=model,
                    task=task,
                    language=language,
                )

                status.write("Burning subtitles into video…")
                burn_captions(video_in, srt_path, video_out)

                status.update(label="Done", state="complete")

            data = video_out.read_bytes()
            st.session_state["download_bytes"] = data
            st.session_state["download_name"] = video_out.name
        except Exception as e:
            st.error(str(e))
        finally:
            shutil.rmtree(work, ignore_errors=True)

    payload = st.session_state.get("download_bytes")
    name = st.session_state.get("download_name", "captioned.mp4")
    if payload:
        st.download_button(
            "Download video with subtitles",
            data=payload,
            file_name=name,
            mime="video/mp4",
            type="primary",
        )


if __name__ == "__main__":
    main()

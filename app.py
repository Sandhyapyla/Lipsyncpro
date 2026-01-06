import os
from pathlib import Path
import shutil

import streamlit as st
import gdown

from pipeline import run_pipeline


st.set_page_config(page_title="Multilingual Lip-Sync Translator", page_icon="🎬", layout="centered", initial_sidebar_state="expanded")

st.title("Multilingual Lip‑Sync Translator")
st.caption("Upload a video in one language and get a lip‑synced version in another language using Whisper, Google Translate, gTTS, and Wav2Lip.")

sidebar = st.sidebar
sidebar.header("Settings")

lang_options = {
    "Auto detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Chinese (Simplified)": "zh-cn",
    "Japanese": "ja",
    "Korean": "ko",
}

src_label = sidebar.selectbox("Source language", list(lang_options.keys()), index=0)
src_lang = lang_options[src_label]
tgt_label = sidebar.selectbox("Target language", list(lang_options.keys()), index=1)
tgt_lang = lang_options[tgt_label]
show_text = sidebar.checkbox("Show intermediate text outputs", value=True)
drive_input = sidebar.text_input("Google Drive file URL or ID", value="")
voice_gender_choice = sidebar.selectbox("Voice gender", ["Male", "Female"], index=0)

st.markdown("<div class='section-title'>Upload video</div>", unsafe_allow_html=True)
uploaded = st.file_uploader("Choose a video file", type=["mp4", "mov", "mkv", "avi"], accept_multiple_files=False)

preview_container = st.empty()
progress_container = st.empty()
result_container = st.container()

def _save_uploaded_file(uploaded_file) -> str:
    base = Path(__file__).resolve().parent
    uploads_dir = base / "uploads"
    uploads_dir.mkdir(exist_ok=True)
    path = uploads_dir / uploaded_file.name
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return str(path)


def _download_from_drive(url_or_id: str) -> str:
    base = Path(__file__).resolve().parent
    uploads_dir = base / "uploads"
    uploads_dir.mkdir(exist_ok=True)
    url = url_or_id if url_or_id.startswith("http") else f"https://drive.google.com/uc?id={url_or_id}"
    out_path = gdown.download(url=url, output=None, quiet=False, fuzzy=True)
    if out_path:
        src = Path(out_path)
        dest = uploads_dir / src.name
        if src != dest:
            shutil.move(str(src), str(dest))
        return str(dest)
    raise RuntimeError("Google Drive download failed")


def _probe_duration(video_path: str):
    try:
        import subprocess

        proc = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                video_path,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        val = proc.stdout.strip()
        return float(val) if val else None
    except Exception:
        return None


tmp_path = None
if uploaded:
    tmp_path = _save_uploaded_file(uploaded)
elif drive_input.strip():
    with st.spinner("Downloading from Google Drive..."):
        try:
            tmp_path = _download_from_drive(drive_input.strip())
        except Exception as e:
            st.error(f"Failed to download from Google Drive: {e}")

if tmp_path:
    preview_container.video(tmp_path)
    dur = _probe_duration(tmp_path)
    if dur and dur > 30:
        st.warning("The selected video is longer than 30 seconds; processing may take longer.")

cta_col1, cta_col2, cta_col3 = st.columns([1, 2, 1])
with cta_col2:
    generate = st.button("Generate Lip‑Synced Video", use_container_width=True, type="primary", disabled=not bool(tmp_path))

progress_line = st.empty()
progress_bar = st.progress(0)

def _progress(msg: str):
    progress_line.markdown(f"**{msg}**")
    pct = 0.0
    m = msg.lower()
    if "extracting audio" in m:
        pct = 0.2
    elif "whisper stt" in m:
        pct = 0.4
    elif "translating" in m:
        pct = 0.6
    elif "generating tts" in m:
        pct = 0.8
    elif "running wav2lip" in m:
        pct = 0.95
    progress_bar.progress(pct)

if generate and tmp_path:
    try:
        with st.spinner("Processing..."):
            output = run_pipeline(
                input_video_path=tmp_path,
                src_lang=src_lang,
                tgt_lang=tgt_lang,
                progress=_progress,
                voice_gender_override=voice_gender_choice.lower(),
            )
        progress_bar.progress(1.0)
        progress_line.markdown("**Completed**")
        if show_text:
            with st.expander("Original transcript"):
                st.write(output.get("original_text", ""))
            with st.expander("Translated text"):
                st.write(output.get("translated_text", ""))

        st.success("Lip‑synced video generated")
        result_path = output.get("output_video")
        if result_path and Path(result_path).exists():
            with result_container:
                st.video(result_path)
                with open(result_path, "rb") as f:
                    st.download_button("Download result", f, file_name=Path(result_path).name, mime="video/mp4", use_container_width=True)
    except Exception as e:
        st.error(f"Failed to process the video: {e}")
elif generate and not tmp_path:
    st.warning("Upload a video or provide a Google Drive file URL/ID.")

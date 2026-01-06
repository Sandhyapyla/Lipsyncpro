import os
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Optional, Callable, Dict

import whisper
import torch
import librosa
import numpy as np
import asyncio
import edge_tts
from googletrans import Translator
from gtts import gTTS


def _project_paths() -> Dict[str, Path]:
    base = Path(__file__).resolve().parent
    wav2lip_dir = base / "Wav2Lip"
    checkpoint = wav2lip_dir / "checkpoints" / "wav2lip.pth"
    outputs = base / "outputs"
    outputs.mkdir(parents=True, exist_ok=True)
    return {
        "base": base,
        "wav2lip_dir": wav2lip_dir,
        "checkpoint": checkpoint,
        "outputs": outputs,
    }

VOICE_MAP = {
    "hi": {"male": "hi-IN-MadhurNeural", "female": "hi-IN-SapnaNeural"},
    "en": {"male": "en-US-GuyNeural", "female": "en-US-JennyNeural"},
    "te": {"male": "te-IN-MohanNeural", "female": "te-IN-ShrutiNeural"},
    "es": {"male": "es-ES-AlvaroNeural", "female": "es-ES-ElviraNeural"},
    "fr": {"male": "fr-FR-HenriNeural", "female": "fr-FR-DeniseNeural"},
    "de": {"male": "de-DE-ConradNeural", "female": "de-DE-KatjaNeural"},
    "it": {"male": "it-IT-DiegoNeural", "female": "it-IT-ElsaNeural"},
    "pt": {"male": "pt-BR-AntonioNeural", "female": "pt-BR-FranciscaNeural"},
    "ru": {"male": "ru-RU-DmitryNeural", "female": "ru-RU-SvetlanaNeural"},
    "zh-cn": {"male": "zh-CN-YunjianNeural", "female": "zh-CN-XiaoxiaoNeural"},
    "ja": {"male": "ja-JP-NaokiNeural", "female": "ja-JP-NanamiNeural"},
    "ko": {"male": "ko-KR-InJoonNeural", "female": "ko-KR-SunHiNeural"},
}

def _detect_gender(audio_wav_path: str) -> str:
    y, sr = librosa.load(audio_wav_path, sr=16000, mono=True)
    try:
        f0, voiced_flag, voiced_prob = librosa.pyin(
            y, fmin=80, fmax=300, sr=sr
        )
        f0_vals = f0[~np.isnan(f0)]
        if len(f0_vals) == 0:
            return "male"
        median_f0 = float(np.median(f0_vals))
        return "male" if median_f0 < 165.0 else "female"
    except Exception:
        return "male"

async def _edge_tts_mp3(text: str, voice: str, mp3_path: str) -> None:
    communicator = edge_tts.Communicate(text=text, voice=voice)
    await communicator.save(mp3_path)

def _tts_edge(text: str, tgt_lang: str, gender: str, mp3_path: str, wav_path: str) -> None:
    voices = VOICE_MAP.get(tgt_lang, VOICE_MAP.get("en"))
    voice = voices.get(gender, voices.get("female"))
    asyncio.run(_edge_tts_mp3(text, voice, mp3_path))
    subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_path, "-ar", "16000", "-ac", "1", wav_path],
        check=True,
    )


def _ffprobe_duration(path: str) -> Optional[float]:
    try:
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
                path,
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


def _extract_audio(input_video_path: str, output_wav_path: str) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            input_video_path,
            "-af",
            "loudnorm",
            "-ar",
            "16000",
            "-ac",
            "1",
            output_wav_path,
        ],
        check=True,
    )


def _stt_whisper(audio_wav_path: str, src_lang: str) -> str:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = whisper.load_model("base", device=device)
    language = None if src_lang.lower() == "auto" else src_lang
    result = model.transcribe(audio_wav_path, language=language)
    return result.get("text", "")


def _translate_text(text: str, src_lang: str, tgt_lang: str) -> str:
    translator = Translator()
    src = "auto" if src_lang.lower() == "auto" else src_lang
    return translator.translate(text, src=src, dest=tgt_lang).text


def _tts_to_wav(text: str, lang: str, mp3_path: str, wav_path: str) -> None:
    tts = gTTS(text, lang=lang)
    tts.save(mp3_path)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            mp3_path,
            "-ar",
            "16000",
            "-ac",
            "1",
            wav_path,
        ],
        check=True,
    )


def _run_wav2lip(
    wav2lip_dir: Path,
    checkpoint_path: Path,
    face_video_path: str,
    audio_wav_path: str,
    outfile_path: str,
) -> None:
    temp_dir = wav2lip_dir / "temp"
    temp_dir.mkdir(exist_ok=True)
    proc = subprocess.run(
        [
            "python",
            "inference.py",
            "--checkpoint_path",
            str(checkpoint_path),
            "--face",
            face_video_path,
            "--audio",
            audio_wav_path,
            "--outfile",
            outfile_path,
        ],
        cwd=str(wav2lip_dir),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        msg = f"Wav2Lip inference failed (code {proc.returncode}).\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        raise RuntimeError(msg)


def run_pipeline(
    input_video_path: str,
    src_lang: str = "en",
    tgt_lang: str = "hi",
    progress: Optional[Callable[[str], None]] = None,
    voice_gender_override: Optional[str] = None,
    original_text_override: Optional[str] = None,
) -> Dict[str, str]:
    paths = _project_paths()
    if not Path(input_video_path).exists():
        raise FileNotFoundError("Input video not found")
    if not paths["wav2lip_dir"].exists():
        raise FileNotFoundError("Wav2Lip directory not found")
    if not paths["checkpoint"].exists():
        raise FileNotFoundError("Wav2Lip checkpoint not found")

    duration = _ffprobe_duration(input_video_path)
    if duration and duration > 30:
        if progress:
            progress("Warning: input video is longer than 30 seconds")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        extracted_wav = str(tmp / "extracted_audio.wav")
        tts_mp3 = str(tmp / "translated_tts.mp3")
        tts_wav = str(tmp / "translated_tts.wav")
        outfile = paths["outputs"] / f"result_{uuid.uuid4().hex}.mp4"

        original_text = ""
        if original_text_override:
            original_text = original_text_override
        else:
            if progress:
                progress("Extracting audio...")
            _extract_audio(input_video_path, extracted_wav)
            if progress:
                progress("Running Whisper STT...")
            original_text = _stt_whisper(extracted_wav, src_lang)

        gender = (voice_gender_override or "female").lower()

        if progress:
            progress("Translating text...")
        translated_text = _translate_text(original_text, src_lang, tgt_lang)

        if progress:
            progress("Generating TTS...")
        try:
            _tts_edge(translated_text, tgt_lang, gender, tts_mp3, tts_wav)
        except Exception:
            _tts_to_wav(translated_text, tgt_lang, tts_mp3, tts_wav)

        if progress:
            progress("Running Wav2Lip (this can take a while)...")
        _run_wav2lip(
            paths["wav2lip_dir"],
            paths["checkpoint"],
            input_video_path,
            tts_wav,
            str(outfile),
        )

    return {
        "output_video": str(outfile),
        "original_text": original_text,
        "translated_text": translated_text,
    }

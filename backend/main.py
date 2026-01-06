import threading
import uuid
from pathlib import Path
from typing import Optional, Dict, Any

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
import gdown
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
import whisper
import torch

from pipeline import run_pipeline


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOADS_DIR = BASE_DIR / "uploads_api"
UPLOADS_DIR.mkdir(exist_ok=True)
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

JOBS: Dict[str, Dict[str, Any]] = {}
STT_STORE: Dict[str, Dict[str, Any]] = {}


def _run_job(job_id: str, video_path: str, src_lang: str, tgt_lang: str, gender: Optional[str]):
    def progress_cb(msg: str):
        JOBS[job_id]["progress"] = msg
        JOBS[job_id]["status"] = "RUNNING"

    try:
        result = run_pipeline(
            input_video_path=video_path,
            src_lang=src_lang,
            tgt_lang=tgt_lang,
            progress=progress_cb,
            voice_gender_override=gender,
        )
        JOBS[job_id]["status"] = "COMPLETED"
        JOBS[job_id]["result"] = result
    except Exception as e:
        JOBS[job_id]["status"] = "FAILED"
        JOBS[job_id]["error"] = str(e)


@app.post("/api/jobs")
async def create_job(
    file: UploadFile | None = File(None),
    src_lang: str = Form("auto"),
    tgt_lang: str = Form("hi"),
    voice_gender: Optional[str] = Form(None),
    drive_url: Optional[str] = Form(None),
):
    job_id = uuid.uuid4().hex
    dest: Path | None = None
    if file is not None:
        dest = UPLOADS_DIR / f"{job_id}_{file.filename}"
        with open(dest, "wb") as f:
            f.write(await file.read())
    elif drive_url:
        out_path = gdown.download(url=drive_url, output=None, quiet=True, fuzzy=True)
        if out_path:
            src = Path(out_path)
            dest = UPLOADS_DIR / f"{job_id}_{src.name}"
            src.replace(dest)
    if dest is None:
        return JSONResponse(status_code=400, content={"error": "no input provided"})
    JOBS[job_id] = {"status": "PENDING", "progress": "queued"}

    t = threading.Thread(
        target=_run_job, args=(job_id, str(dest), src_lang, tgt_lang, (voice_gender or "").lower() or None), daemon=True
    )
    t.start()

    return {"id": job_id}

@app.post("/api/stt")
async def stt(
    file: UploadFile | None = File(None),
    drive_url: Optional[str] = Form(None),
    src_lang: str = Form("auto"),
):
    dest: Path | None = None
    temp_id = uuid.uuid4().hex
    if file is not None:
        dest = UPLOADS_DIR / f"{temp_id}_{file.filename}"
        with open(dest, "wb") as f:
            f.write(await file.read())
    elif drive_url:
        out_path = gdown.download(url=drive_url, output=None, quiet=True, fuzzy=True)
        if out_path:
            src = Path(out_path)
            dest = UPLOADS_DIR / f"{temp_id}_{src.name}"
            src.replace(dest)
    if dest is None:
        return JSONResponse(status_code=400, content={"error": "no input provided"})
    try:
        from pipeline import _extract_audio
        tmp_audio = BASE_DIR / "uploads_api" / f"{temp_id}_extracted.wav"
        _extract_audio(str(dest), str(tmp_audio))
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = whisper.load_model("base", device=device)
        language = None if src_lang.lower() == "auto" else src_lang
        res = model.transcribe(str(tmp_audio), language=language)
        text = res.get("text", "")
        segments = res.get("segments", [])
        STT_STORE[temp_id] = {"video_path": str(dest), "transcript": text, "segments": segments}
        return {"id": temp_id, "video_path": str(dest), "transcript": text, "segments": segments}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/generate")
async def generate(
    stt_id: str = Form(...),
    tgt_lang: str = Form("hi"),
    voice_gender: Optional[str] = Form(None),
):
    stt_item = STT_STORE.get(stt_id)
    if not stt_item:
        return JSONResponse(status_code=404, content={"error": "stt id not found"})
    job_id = uuid.uuid4().hex
    JOBS[job_id] = {"status": "PENDING", "progress": "queued"}
    def progress_cb(msg: str):
        JOBS[job_id]["progress"] = msg
        JOBS[job_id]["status"] = "RUNNING"
    def run():
        try:
            result = run_pipeline(
                input_video_path=stt_item["video_path"],
                src_lang="auto",
                tgt_lang=tgt_lang,
                progress=progress_cb,
                voice_gender_override=(voice_gender or "").lower() or None,
                original_text_override=stt_item["transcript"],
            )
            JOBS[job_id]["status"] = "COMPLETED"
            JOBS[job_id]["result"] = result
        except Exception as e:
            JOBS[job_id]["status"] = "FAILED"
            JOBS[job_id]["error"] = str(e)
    threading.Thread(target=run, daemon=True).start()
    return {"id": job_id}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        return JSONResponse(status_code=404, content={"error": "not found"})
    res = {"id": job_id, "status": job["status"], "progress": job.get("progress")}
    if job["status"] == "COMPLETED":
        result = job.get("result", {})
        res["original_text"] = result.get("original_text")
        res["translated_text"] = result.get("translated_text")
        res["download_url"] = f"/api/jobs/{job_id}/download"
    if job["status"] == "FAILED":
        res["error"] = job.get("error")
    return res


@app.get("/api/jobs/{job_id}/download")
def download_result(job_id: str):
    job = JOBS.get(job_id)
    if not job or job.get("status") != "COMPLETED":
        return JSONResponse(status_code=404, content={"error": "not found"})
    result = job.get("result", {})
    path = result.get("output_video")
    if not path or not Path(path).exists():
        return JSONResponse(status_code=404, content={"error": "file missing"})
    return FileResponse(path, media_type="video/mp4", filename=Path(path).name)


@app.get("/api/health")
def health():
    return {"status": "ok"}

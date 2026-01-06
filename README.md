# Multilingual Lip‑Sync (Wav2Lip)

Upload a video in one language and get a lip‑synced version in another language using Whisper, Google Translate, gTTS, and Wav2Lip. Select the target language in the sidebar.

## Prerequisites
- Python 3.9+
- FFmpeg installed and available on PATH
- Wav2Lip repo present at `./Wav2Lip` with checkpoint `./Wav2Lip/checkpoints/wav2lip.pth`

### Include the official Wav2Lip repo
From the `multilingual-wav2lip-app` folder:
```bash
git clone https://github.com/Rudrabha/Wav2Lip.git
```
Ensure the checkpoint exists at `Wav2Lip/checkpoints/wav2lip.pth`.

## Install
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

## Run locally
```bash
streamlit run app.py
```
Then open the browser link shown. Upload a short video, choose source language (or Auto), select the target language, and generate.

### Use Google Drive
- Paste a Google Drive file URL or file ID in the sidebar field.
- The app downloads the file via gdown and uses it as input.
- Ensure the Drive file is accessible (shared or your account authenticated in browser).

## Deploy on Streamlit Cloud
1. Push this project to a repository with the `Wav2Lip` folder and `checkpoints/wav2lip.pth` included.
2. Create a new Streamlit Cloud app pointing to `app.py`.
3. Ensure FFmpeg is available. If not, add it using your Cloud configuration or custom build steps.

## Structure
```
multilingual-wav2lip-app/
├─ app.py
├─ pipeline.py
├─ requirements.txt
├─ README.md
└─ Wav2Lip/
   ├─ inference.py
   └─ checkpoints/
      └─ wav2lip.pth
```

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from app.translate import translate_text
from app.tts import synthesize_speech
from app.asr import transcribe_audio
import uuid
import os
import shutil
import hashlib
import time

app = FastAPI(title="StepForge3D Voice Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Translation-Time", "X-Tts-Time", "X-Total-Time", "X-Cached"],
)

os.makedirs("generated_audio", exist_ok=True)
os.makedirs("uploaded_audio", exist_ok=True)

@app.get("/")
def read_root():
    return {"message": "StepForge3D Voice Service is running!"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

class TranslateRequest(BaseModel):
    text: str
    target_lang: str = "hindi"

@app.post("/translate")
def translate(request: TranslateRequest):
    translated = translate_text(request.text, request.target_lang)
    return {
        "original_text": request.text,
        "target_lang": request.target_lang,
        "translated_text": translated
    }

class SynthesizeRequest(BaseModel):
    text: str
    language: str = "hindi"

@app.post("/synthesize")
def synthesize(request: SynthesizeRequest):
    filename = f"audio_{uuid.uuid4().hex}.wav"
    output_path = os.path.join("generated_audio", filename)
    synthesize_speech(request.text, request.language, output_path)
    return FileResponse(output_path, media_type="audio/wav", filename=filename)

class GenerateAudioRequest(BaseModel):
    text: str
    target_lang: str = "hindi"

def _cache_key(text: str, target_lang: str) -> str:
    raw = f"{text.strip().lower()}|{target_lang.lower()}"
    return hashlib.md5(raw.encode()).hexdigest()

@app.post("/generate-audio")
def generate_audio(request: GenerateAudioRequest):
    """
    Pipeline B: English text -> translated text -> spoken audio
    Cached: identical text+language requests reuse the saved file.
    """
    cache_id = _cache_key(request.text, request.target_lang)
    cached_path = os.path.join("generated_audio", f"cache_{cache_id}.wav")

    if os.path.exists(cached_path):
        return FileResponse(
            cached_path, media_type="audio/wav", filename=f"cache_{cache_id}.wav",
            headers={"X-Translation-Time": "0.00", "X-Tts-Time": "0.00", "X-Total-Time": "0.00", "X-Cached": "true"}
        )

    start = time.time()
    translated_text = translate_text(request.text, request.target_lang)
    translation_time = time.time() - start

    start = time.time()
    synthesize_speech(translated_text, request.target_lang, cached_path)
    tts_time = time.time() - start

    return FileResponse(
        cached_path, media_type="audio/wav", filename=f"cache_{cache_id}.wav",
        headers={
            "X-Translation-Time": f"{translation_time:.2f}",
            "X-Tts-Time": f"{tts_time:.2f}",
            "X-Total-Time": f"{translation_time + tts_time:.2f}",
            "X-Cached": "false"
        }
    )


@app.post("/speech-to-speech")
def speech_to_speech(
    audio: UploadFile = File(...),
    source_lang: str = Form(...),
    target_lang: str = Form(...)
):
    """
    Pipeline A: spoken audio -> translated spoken audio.
    Uses IndicConformer, which requires the source language to be
    specified directly (no auto-detection), so we trust the user's
    dropdown selection.
    """
    original_ext = os.path.splitext(audio.filename)[1] or ".wav"
    input_path = os.path.join("uploaded_audio", f"input_{uuid.uuid4().hex}{original_ext}")
    with open(input_path, "wb") as f:
        shutil.copyfileobj(audio.file, f)

    transcription = transcribe_audio(input_path, expected_language=source_lang)

    if transcription["warning"] == "unclear_audio":
        return JSONResponse(status_code=400, content={
            "error": "unclear_audio",
            "message": "We couldn't understand the audio clearly. Please speak clearly and try again."
        })

    recognized_text = transcription["text"]

    translated_text = translate_text(recognized_text, target_lang, source_lang=source_lang)

    output_filename = f"speech_{uuid.uuid4().hex}.wav"
    output_path = os.path.join("generated_audio", output_filename)
    synthesize_speech(translated_text, target_lang, output_path)

    return FileResponse(output_path, media_type="audio/wav", filename=output_filename)
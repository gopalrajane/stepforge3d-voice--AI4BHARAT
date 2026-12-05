# StepForge3D Voice Engine

Multilingual text-to-speech and speech-to-speech translation for Indian languages, built for technical instructions. Numbers, units, bolt specifications and safety terms (for example torque values and safety equipment) are protected during translation so that the meaning stays accurate.

## Features

- English text-to-speech with translation into Indian languages
- Indian language speech-to-speech translation
- Live microphone recording
- Audio and video file uploads
- Seven supported Indian languages
- Technical terminology protection (glossary-based)
- Cached text-to-speech responses
- Dark and light themes
- Interactive FastAPI documentation

## Supported Languages

| Language | Code |
|----------|------|
| Hindi | `hindi` |
| Marathi | `marathi` |
| Tamil | `tamil` |
| Telugu | `telugu` |
| Kannada | `kannada` |
| Bengali | `bengali` |
| Gujarati | `gujarati` |

## How It Works

### Text-to-Speech

```text
English text
  -> Technical glossary protection
  -> NLLB translation
  -> MMS-TTS synthesis
  -> WAV output
```

Results from `/generate-audio` are cached using an MD5 key derived from the text and target language.

### Speech-to-Speech

```text
Recorded or uploaded audio/video
  -> FFmpeg conversion to 16 kHz mono WAV
  -> IndicConformer transcription
  -> NLLB translation
  -> MMS-TTS synthesis
  -> WAV output
```

The source language is selected manually because this implementation does not auto-detect the spoken language.

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, FastAPI, Uvicorn |
| Speech recognition (ASR) | AI4Bharat IndicConformer 600M multilingual |
| Translation | Meta NLLB-200 Distilled 600M |
| Text-to-speech | Facebook MMS-TTS (language-specific models) |
| Machine learning | PyTorch, Hugging Face Transformers |
| Audio processing | FFmpeg, Torchaudio, SoundFile |
| Frontend | HTML, CSS, JavaScript (single page) |

## Project Structure

```text
frontend-hook/
  index.html                 UI, recording, uploads, themes, API calls

voice-service/
  app/
    main.py                  FastAPI routes and pipelines
    asr.py                   IndicConformer transcription
    translate.py             NLLB translation
    tts.py                   MMS-TTS synthesis
    glossary.py              Technical term protection
    regression_test.py       Multilingual pipeline regression checks
    test_all_languages.py    All-language TTS test
  requirements.txt
  marathi_natural_test.wav
  test_output.wav
  regression_results.txt
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/gopalrajane/stepforge3d-voice--AI4BHARAT.git
cd stepforge3d-voice--AI4BHARAT
```

### 2. Install FFmpeg

FFmpeg must be installed and available on your `PATH`.

- **Windows:** install FFmpeg and add its `bin` folder to `PATH`
- **Ubuntu/Debian:**
  ```bash
  sudo apt update
  sudo apt install ffmpeg
  ```
- **macOS:**
  ```bash
  brew install ffmpeg
  ```

Verify:

```bash
ffmpeg -version
```

### 3. Set up the Python environment

```bash
cd voice-service
python -m venv .venv
```

Activate it:

```bash
# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

### Start the backend

```bash
cd voice-service
uvicorn app.main:app --reload
```

- Backend: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs

### Start the frontend

In a second terminal:

```bash
cd frontend-hook
python -m http.server 5500
```

Open http://127.0.0.1:5500. The frontend calls the backend at `http://127.0.0.1:8000`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Service status |
| GET | `/health` | Health check |
| POST | `/translate` | Translate text |
| POST | `/synthesize` | Convert already-translated text to speech |
| POST | `/generate-audio` | Translate English text and generate speech |
| POST | `/speech-to-speech` | Transcribe, translate and synthesize speech |

### Examples

**Translate text**

```bash
curl -X POST http://127.0.0.1:8000/translate \
  -H "Content-Type: application/json" \
  -d '{"text":"Wear safety gloves before starting.","target_lang":"hindi"}'
```

**Generate translated audio**

```bash
curl -X POST http://127.0.0.1:8000/generate-audio \
  -H "Content-Type: application/json" \
  -d '{"text":"Wear safety gloves before starting.","target_lang":"marathi"}' \
  --output marathi.wav
```

**Speech-to-speech**

```bash
curl -X POST http://127.0.0.1:8000/speech-to-speech \
  -F "audio=@recording.wav" \
  -F "source_lang=hindi" \
  -F "target_lang=tamil" \
  --output translated.wav
```

## Running Tests

```bash
cd voice-service

# Text-to-speech for all supported languages
python -m app.test_all_languages

# Text and speech pipeline regression test
python -m app.regression_test
```

Outputs are saved in `test_outputs/` and `regression_test_outputs/`.

## Technical Notes

- Models are downloaded from Hugging Face on first use, so the first request is slower.
- ASR and translation models need enough RAM; a GPU is used automatically through PyTorch when available.
- FFmpeg is required for WebM, MP3, MP4 and uploaded video files.
- Browser microphone access requires `localhost` or HTTPS.
- Uploaded and generated audio files are stored in local directories.

## Known Limitations

- The source language for speech input must be selected manually.
- Only the seven languages listed above are supported.
- CORS currently allows all origins.
- Files are stored locally, not in object storage.
- The first run needs network access to download models.
- No license or deployment configuration is included yet.

## Acknowledgements

- [AI4Bharat](https://ai4bharat.iitm.ac.in/) for IndicConformer
- [Meta AI](https://ai.meta.com/) for NLLB-200 and MMS-TTS
- [Hugging Face](https://huggingface.co/) for model hosting

## Author

**Gopal Rajane**
[GitHub](https://github.com/gopalrajane) | [LinkedIn](https://www.linkedin.com/in/gopal-rajane/)

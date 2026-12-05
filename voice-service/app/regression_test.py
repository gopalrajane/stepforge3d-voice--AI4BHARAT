from app.translate import translate_text
from app.tts import synthesize_speech
from app.asr import transcribe_audio
import os

os.makedirs("regression_test_outputs", exist_ok=True)

languages = ["hindi", "marathi", "tamil", "telugu", "kannada", "bengali", "gujarati"]

simple_sentence = "Please wear safety gloves before starting the procedure."
technical_sentence = "Tighten the M10 bolt to 55 Nm using the torque wrench."

print("=" * 60)
print("PART 1: TEXT-TO-SPEECH REGRESSION (all 7 languages)")
print("=" * 60)

for lang in languages:
    print(f"\n--- {lang.upper()} ---")
    try:
        translated_simple = translate_text(simple_sentence, lang)
        print(f"Simple: {translated_simple}")
        synthesize_speech(translated_simple, lang, f"regression_test_outputs/{lang}_simple.wav")

        translated_tech = translate_text(technical_sentence, lang)
        print(f"Technical: {translated_tech}")
        synthesize_speech(translated_tech, lang, f"regression_test_outputs/{lang}_technical.wav")

        print(f"PASS: {lang}")
    except Exception as e:
        print(f"FAIL: {lang} - {e}")

print("\n" + "=" * 60)
print("PART 2: SPEECH-TO-SPEECH REGRESSION (each language as source)")
print("=" * 60)

# Rotate: hindi->marathi, marathi->tamil, tamil->telugu, etc.
for i, source_lang in enumerate(languages):
    target_lang = languages[(i + 1) % len(languages)]
    source_audio = f"regression_test_outputs/{source_lang}_simple.wav"

    print(f"\n--- {source_lang.upper()} -> {target_lang.upper()} ---")
    try:
        transcription = transcribe_audio(source_audio, expected_language=source_lang)
        print(f"Transcribed: {transcription['text']}")
        print(f"Warning: {transcription['warning']}")

        translated = translate_text(transcription['text'], target_lang, source_lang=source_lang)
        print(f"Translated: {translated}")

        output_path = f"regression_test_outputs/s2s_{source_lang}_to_{target_lang}.wav"
        synthesize_speech(translated, target_lang, output_path)
        print(f"PASS: {source_lang} -> {target_lang}")
    except Exception as e:
        print(f"FAIL: {source_lang} -> {target_lang} - {e}")

print("\n" + "=" * 60)
print("REGRESSION TEST COMPLETE")
print("=" * 60)
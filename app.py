from flask import Flask, render_template, request, send_from_directory, redirect, url_for
import os
from datetime import datetime

from gtts import gTTS
import pyttsx3
import speech_recognition as sr
from googletrans import Translator
import nltk
from nltk.tokenize import sent_tokenize
from wordcloud import WordCloud

from emotion_tts import apply_emotion
from waveform import create_waveform
from spectrogram import create_spectrogram


nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)

app = Flask(__name__)

BASE_DIR = app.root_path
OUTPUT_DIR = os.path.join(BASE_DIR, "static", "outputs")
HISTORY_FILE = os.path.join(BASE_DIR, "history.txt")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def add_history(tag: str, text: str):
    snippet = (text[:120] + "...") if len(text) > 120 else text
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {tag}: {snippet}\n")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/tts", methods=["GET", "POST"])
def tts():
    audio_filename = None
    waveform_image = None
    spectrogram_image = None

    if request.method == "POST":
        text = request.form.get("text", "").strip()
        lang = request.form.get("lang", "en")
        emotion = request.form.get("emotion", "")
        engine_type = request.form.get("engine", "gtts")
        voice_type = request.form.get("voice", "female")

        if text:
            # gTTS
            if engine_type == "gtts":
                audio_filename = f"tts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
                audio_path = os.path.join(OUTPUT_DIR, audio_filename)
                gTTS(text=text, lang=lang).save(audio_path)

            # pyttsx3 (WAV → MP3)
            else:
                wav_temp = os.path.join(
                    OUTPUT_DIR,
                    f"temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav",
                )

                audio_filename = (
                    f"tts_voice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
                )
                audio_path = os.path.join(OUTPUT_DIR, audio_filename)

                engine = pyttsx3.init()
                voices = engine.getProperty("voices")

                if voice_type == "male":
                    engine.setProperty("voice", voices[0].id)
                else:
                    engine.setProperty("voice", voices[1].id)

                engine.save_to_file(text, wav_temp)
                engine.runAndWait()

                os.system(f'ffmpeg -i "{wav_temp}" -y "{audio_path}"')
                os.remove(wav_temp)

            
            if emotion != "":
                final_name = f"tts_{emotion}_{datetime.now().strftime('%H%M%S')}.mp3"
                final_path = os.path.join(OUTPUT_DIR, final_name)
                apply_emotion(audio_path, emotion.lower(), final_path)
                audio_filename = final_name
                audio_path = final_path

            
            waveform_image = f"wave_{datetime.now().strftime('%H%M%S')}.png"
            create_waveform(audio_path, os.path.join(OUTPUT_DIR, waveform_image))

            
            spectrogram_image = f"spectro_{datetime.now().strftime('%H%M%S')}.png"
            create_spectrogram(audio_path, os.path.join(OUTPUT_DIR, spectrogram_image))

            add_history("TTS", text)

    return render_template(
        "tts.html",
        audio_filename=audio_filename,
        waveform_image=waveform_image,
        spectrogram_image=spectrogram_image,
    )


@app.route("/stt", methods=["GET", "POST"])
def stt():
    transcript = None

    if request.method == "POST":
        file = request.files.get("audio_file")
        if file:
            temp_path = os.path.join(OUTPUT_DIR, "temp.wav")
            file.save(temp_path)

            recognizer = sr.Recognizer()
            with sr.AudioFile(temp_path) as source:
                audio_data = recognizer.record(source)

            try:
                transcript = recognizer.recognize_google(audio_data)
            except:
                transcript = "Audio not recognized."

            add_history("STT", transcript)

    return render_template("stt.html", transcript=transcript)


@app.route("/translate", methods=["GET", "POST"])
def translate():
    result = None
    src_text = ""

    if request.method == "POST":
        src_text = request.form.get("text", "")
        lang = request.form.get("lang", "en")

        if src_text:
            try:
                result = Translator().translate(src_text, dest=lang).text
            except:
                result = "Translation failed."

            add_history("TRANSLATE", src_text)

    return render_template("translate.html", src_text=src_text, result=result)


@app.route("/summarize", methods=["GET", "POST"])
def summarize():
    summary = None
    text = ""

    if request.method == "POST":
        text = request.form.get("text", "")
        if text:
            sentences = sent_tokenize(text)
            summary = (
                text if len(sentences) <= 3 else " ".join(sentences[: len(sentences) // 2])
            )
            add_history("SUMMARY", summary)

    return render_template("summarize.html", original=text, summary=summary)


@app.route("/visualization", methods=["GET", "POST"])
def visualization():
    image_filename = None

    if request.method == "POST":
        text = request.form.get("text", "")

        if text:
            image_filename = f"wc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            WordCloud(width=800, height=400, background_color="black").generate(text)\
                .to_file(os.path.join(OUTPUT_DIR, image_filename))

            add_history("WORDCLOUD", text)

    return render_template("visualization.html", image_filename=image_filename)


@app.route("/history")
def history():
    lines = open(HISTORY_FILE).readlines() if os.path.exists(HISTORY_FILE) else []
    return render_template("history.html", lines=lines)


@app.route("/outputs/<path:filename>")
def outputs(filename):
    return send_from_directory(OUTPUT_DIR, filename)


if __name__ == "__main__":
    app.run(debug=True)

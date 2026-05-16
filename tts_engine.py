from gtts import gTTS
import os
from datetime import datetime

def text_to_speech(text, lang="en"):
    filename = f"tts_{datetime.now().strftime('%H%M%S')}.mp3"
    path = os.path.join("web_app/static/outputs", filename)

    tts = gTTS(text=text, lang=lang)
    tts.save(path)
    return filename

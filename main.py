import pyttsx3
from datetime import datetime
import os

engine = pyttsx3.init(driverName='sapi5')

# ---- Speed ----
speed_choice = input("\nSpeed (slow/normal/fast): ").lower()
if speed_choice == "slow":
    speed = 150
elif speed_choice == "fast":
    speed = 250
else:
    speed = 200
engine.setProperty('rate', speed)

# ---- Voice ----
voices = engine.getProperty('voices')
print("\nAvailable Voices:")
for i, v in enumerate(voices):
    print(i, v.name)

voice = int(input("\nChoose voice number: "))
engine.setProperty('voice', voices[voice].id)

# ---- Input Text ----
text = input("\nEnter text to speak: ")

engine.say(text)
engine.runAndWait()

print("\n🔊 Voice Played Successfully")

# ---- Save File ----
file_name = f"tts_{datetime.now().strftime('%d%m%Y_%H%M%S')}.mp3"
save_path = os.path.join("../output", file_name)

engine.save_to_file(text, save_path)
engine.runAndWait()

print(f"📁 Saved as: {save_path}")

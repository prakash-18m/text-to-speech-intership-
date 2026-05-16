import pyttsx3

engine = pyttsx3.init(driverName='sapi5')   # Force Windows speech engine

voices = engine.getProperty('voices')

print("\nAvailable Voices:")
for i,v in enumerate(voices):
    print(i, v.id)

# Select a voice manually
engine.setProperty('voice', voices[0].id)   # 0 = David, 1 = Zira
engine.setProperty('rate', 170)             # Moderate speed
engine.setProperty('volume', 1.0)           # Max volume

engine.say("Hello Prakash, this is a voice output test.")
engine.runAndWait()

print("\n✔ If you heard the voice, Step-1 is successful!")

# ===== LARGE AI-POWERED TTS PROJECT GUI =====
# Created by Prakash (with ChatGPT assistance)
# Features:
# TTS, STT, Summarizer, Sentiment Voice, PDF/TXT Reader,
# Translator + Speak + Auto Save, Visualization, Theme Toggle

import tkinter as tk
from tkinter import messagebox, filedialog
import pyttsx3
from datetime import datetime
import os, threading
import PyPDF2
import librosa
import librosa.display
import matplotlib.pyplot as plt
from transformers import pipeline
from textblob import TextBlob
from googletrans import Translator
from gtts import gTTS
import playsound
import speech_recognition as sr

# ================== Initializing Engines ==================
engine = pyttsx3.init("sapi5")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
current_theme = "light"


# ================== THEME FUNCTION ==================
def apply_theme():
    if current_theme == "light":
        bg, fg, txt = "white", "black", "#F2F2F2"
    else:
        bg, fg, txt = "#1A1A1A", "white", "#333333"
    app.config(bg=bg)
    text_box.config(bg=txt, fg=fg, insertbackground=fg)
    for widget in app.winfo_children():
        try: widget.config(bg=bg, fg=fg)
        except: pass

def toggle_theme():
    global current_theme
    current_theme = "dark" if current_theme == "light" else "light"
    apply_theme()


# ================== TTS FUNCTIONS ==================
def speak_thread():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showerror("Error", "Enter text first!")
        return

    speed = {"Slow":150, "Normal":200, "Fast":250}[speed_var.get()]
    engine.setProperty("rate", speed)
    engine.setProperty("voice", voices[voice_var.get()].id)

    engine.say(text)
    engine.runAndWait()

def speak(): threading.Thread(target=speak_thread).start()
def stop(): engine.stop()


# ================== SAVE AUDIO ==================
def save_audio():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showerror("Error", "Nothing to save!")
        return

    name = f"tts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
    path = os.path.join("../output", name)
    engine.save_to_file(text, path)
    engine.runAndWait()

    messagebox.showinfo("Saved", f"File saved at:\n{path}")


# ================== SUMMARIZER ==================
def summarize_text():
    text = text_box.get("1.0", tk.END).strip()
    if len(text) < 60:
        messagebox.showwarning("Short Text", "Enter longer content!")
        return

    try:
        summary = summarizer(text, max_length=120, min_length=30, do_sample=False)[0]["summary_text"]
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, summary)
        messagebox.showinfo("Done", "Summary Created!")
    except Exception as e:
        messagebox.showerror("Error", f"Summarization failed:\n{e}")


# ================== SENTIMENT TTS ==================
def sentiment_voice():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showerror("Error", "Enter text")
        return

    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0.2:
        engine.setProperty("rate", 240)
        tone = "😊 Positive — Fast Speed"
    elif polarity < -0.2:
        engine.setProperty("rate", 160)
        tone = "😞 Negative — Slow Soft Speed"
    else:
        engine.setProperty("rate", 200)
        tone = "😐 Neutral — Normal Speed"

    messagebox.showinfo("Emotion", tone)
    threading.Thread(target=speak_thread).start()


# ================== TRANSLATE + SPEAK + SAVE ==================
def translate_and_speak():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showerror("Error", "Enter text first")
        return

    translator = Translator()
    lang = lang_var.get()

    try:
        translated = translator.translate(text, dest=lang).text
        filename = f"../output/translated_{datetime.now().strftime('%H%M%S')}.mp3"
        gTTS(translated, lang=lang).save(filename)
        playsound.playsound(filename)
        messagebox.showinfo("Success", f"Translated & Saved at:\n{filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Translation failed:\n{e}")


# ================== SPEECH TO TEXT ==================
def speech_to_text():
    rec = sr.Recognizer()
    with sr.Microphone() as mic:
        messagebox.showinfo("Listening...", "Speak now!")
        rec.adjust_for_ambient_noise(mic)
        audio = rec.listen(mic)

        try:
            text = rec.recognize_google(audio)
            text_box.insert(tk.END, text + " ")
        except Exception as e:
            messagebox.showerror("Error", f"Could not recognize speech:\n{e}")


# ================== FILE IMPORT ==================
def load_txt():
    f = filedialog.askopenfilename(filetypes=[("Text Files","*.txt")])
    if f:
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, open(f,"r",encoding="utf-8").read())

def load_pdf():
    f = filedialog.askopenfilename(filetypes=[("PDF Files","*.pdf")])
    if f:
        text_box.delete("1.0", tk.END)
        for page in PyPDF2.PdfReader(f).pages:
            text_box.insert(tk.END, page.extract_text()+"\n")


# ================== VISUALIZE ==================
def visualize():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showerror("Error", "Enter text")
        return

    temp = "temp.wav"
    engine.save_to_file(text, temp)
    engine.runAndWait()

    audio, sr = librosa.load(temp)

    plt.figure(figsize=(8,4))
    librosa.display.waveshow(audio, sr=sr)
    plt.title("Waveform"); plt.show()

    X = librosa.stft(audio)
    X_db = librosa.amplitude_to_db(abs(X))
    plt.figure(figsize=(8,4))
    librosa.display.specshow(X_db, sr=sr, x_axis="time", y_axis="hz")
    plt.colorbar(); plt.title("Spectrogram"); plt.show()


# ================== GUI SECTION ==================
app = tk.Tk()
app.title("AI Voice Assistant - Prakash")
app.geometry("700x800")

tk.Label(app,text="Enter / Load Text:",font=("Arial",12)).pack()
text_box = tk.Text(app,height=10,width=75,font=("Arial",11))
text_box.pack(pady=10)

voices = engine.getProperty("voices")

tk.Label(app,text="Voice:").pack()
voice_var = tk.IntVar(value=0)
tk.Radiobutton(app,text="Male",variable=voice_var,value=0).pack()
tk.Radiobutton(app,text="Female",variable=voice_var,value=1).pack()

tk.Label(app,text="Speed:").pack()
speed_var = tk.StringVar(value="Normal")
for s in ["Slow","Normal","Fast"]:
    tk.Radiobutton(app,text=s,variable=speed_var,value=s).pack()

# Buttons Area
tk.Button(app,text="Speak",command=speak,bg="green",fg="white",width=20).pack(pady=4)
tk.Button(app,text="Stop",command=stop,bg="orange",fg="black",width=20).pack(pady=4)
tk.Button(app,text="Save",command=save_audio,bg="blue",fg="white",width=20).pack(pady=4)
tk.Button(app,text="Summarize",command=summarize_text,bg="#006666",fg="white",width=20).pack(pady=4)
tk.Button(app,text="Speak with Emotion",command=sentiment_voice,bg="#AA0077",fg="white",width=20).pack(pady=4)
tk.Button(app,text="🎤 Speech To Text",command=speech_to_text,bg="#005599",fg="white",width=20).pack(pady=4)
tk.Button(app,text="Visualize",command=visualize,bg="purple",fg="white",width=20).pack(pady=4)

# File Import
tk.Label(app,text="File Options:").pack(pady=6)
tk.Button(app,text="Load TXT",command=load_txt,bg="#444",fg="white",width=20).pack(pady=3)
tk.Button(app,text="Load PDF",command=load_pdf,bg="#444",fg="white",width=20).pack(pady=3)

# Language translate
tk.Label(app,text="Translate & Speak Language:").pack(pady=6)
lang_var = tk.StringVar(value="ta")
tk.OptionMenu(app, lang_var, "en","hi","ta","te","kn","ml","mr","gu","bn").pack(pady=4)
tk.Button(app,text="🌍 Translate & Speak + Save",command=translate_and_speak,bg="#007744",fg="white",width=22).pack(pady=6)

tk.Button(app,text="Toggle Theme (Light/Dark)",command=toggle_theme,bg="#222",fg="white",width=20).pack(pady=15)

apply_theme()
app.mainloop()

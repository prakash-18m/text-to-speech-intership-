import matplotlib.pyplot as plt
import numpy as np
from scipy.io.wavfile import read
from pydub import AudioSegment
import os

def create_spectrogram(audio_path, save_path):
    # Convert MP3 → WAV if needed
    if audio_path.endswith(".mp3"):
        wav_path = audio_path.replace(".mp3", "_temp.wav")
        sound = AudioSegment.from_mp3(audio_path)
        sound.export(wav_path, format="wav")
        audio_path = wav_path

    sr, data = read(audio_path)

    # Stereo → mono
    if data.ndim > 1:
        data = data[:, 0]

    # Generate Spectrogram
    plt.figure(figsize=(10,4))
    plt.specgram(data, Fs=sr, cmap="viridis")
    plt.xlabel("Time (s)")
    plt.ylabel("Frequency (Hz)")
    plt.colorbar(label="Intensity")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

    # Remove temp wav
    if "_temp.wav" in audio_path:
        os.remove(audio_path)

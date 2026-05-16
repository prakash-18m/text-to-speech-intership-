import matplotlib.pyplot as plt
import numpy as np
from scipy.io.wavfile import read
from pydub import AudioSegment
import os

def create_waveform(audio_path, save_path):

    #  convert mp3 → wav internally
    if audio_path.endswith(".mp3"):
        wav_path = audio_path.replace(".mp3", "_temp.wav")
        sound = AudioSegment.from_mp3(audio_path)
        sound.export(wav_path, format="wav")
        audio_path = wav_path

    sr, data = read(audio_path)

    if data.ndim > 1:
        data = data[:, 0]

    plt.figure(figsize=(10,3))
    plt.plot(np.linspace(0, len(data)/sr, len(data)), data)
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

    #  Optional: remove temp wav after processing
    if "_temp.wav" in audio_path:
        os.remove(audio_path)

from pydub import AudioSegment

def apply_emotion(audio_file, emotion, save_file):
    sound = AudioSegment.from_file(audio_file)

    if emotion == "happy":
        sound = sound._spawn(sound.raw_data, overrides={"frame_rate": int(sound.frame_rate * 1.15)})
    elif emotion == "sad":
        sound = sound._spawn(sound.raw_data, overrides={"frame_rate": int(sound.frame_rate * 0.85)})
        sound = sound - 4        # lower volume
    elif emotion == "angry":
        sound = sound + 6        # increase volume
        sound = sound._spawn(sound.raw_data, overrides={"frame_rate": int(sound.frame_rate * 1.25)})

    sound.export(save_file, format="mp3")
    return save_file

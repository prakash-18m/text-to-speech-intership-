import nltk
from nltk.tokenize import sent_tokenize

nltk.download("punkt")

def summarize_text(text, ratio=0.6):
    sentences = sent_tokenize(text)
    keep = int(len(sentences)*ratio)
    return " ".join(sentences[:keep])

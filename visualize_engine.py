import matplotlib.pyplot as plt
from wordcloud import WordCloud

def generate_wordcloud(text):
    wc = WordCloud(width=800,height=400,background_color="white").generate(text)
    filename="wordcloud.png"
    wc.to_file(f"web_app/static/outputs/{filename}")
    return filename

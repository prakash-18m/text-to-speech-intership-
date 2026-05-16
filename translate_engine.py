from deep_translator import GoogleTranslator

def translate_text(text, target="ta"):
    return GoogleTranslator(source="auto", target=target).translate(text)

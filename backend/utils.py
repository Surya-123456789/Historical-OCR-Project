import cv2
import pytesseract
import os
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

tamil_ancient_words = {
    "அரசன்": "King",
    "திருக்கோவில்": "Temple",
    "தருமம்": "Dharma",
    "விழா": "Festival",
    "நதி": "River",
    "அன்பு": "Love",
    "புகழ்": "Fame",
    "வழிபாடு": "Worship",
    "மரபு": "Tradition",
    "அறம்": "Virtue",
    "நிலம்": "Land",
    "அமைதி": "Peace",
    "திருவிழா": "Holy Festival",
    "சாகரம்": "Ocean",
    "புதுக்கோட்டை": "Pudukkோட்டை (City)"
}

def preprocess_image(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Image not found!")

    img = cv2.resize(img, (1024, 768))
    blur = cv2.GaussianBlur(img, (5,5), 0)
    _, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    denoised = cv2.fastNlMeansDenoising(binary, h=30)
    return denoised

def recognize_text_tesseract(img, lang='tam'):
    temp_path = 'temp_processed.png'
    cv2.imwrite(temp_path, img)
    config = f'--psm 6 -l {lang}'
    text = pytesseract.image_to_string(temp_path, config=config)
    if os.path.exists(temp_path):
        os.remove(temp_path)
    return text

def clean_tamil_text(text):
    cleaned = ""
    for ch in text:
        if '\u0B80' <= ch <= '\u0BFF' or ch == " ":
            cleaned += ch
    return cleaned

def translate_word(word, lang='tam'):
    if lang == 'tam' and word in tamil_ancient_words:
        return tamil_ancient_words[word]
    else:
        return transliterate(word, sanscript.TAMIL, sanscript.ITRANS)

import streamlit as st
st.set_page_config(page_title="Ancient Manuscript OCR & Translation", layout="centered")

import cv2
import pytesseract
import numpy as np
import os
from PIL import Image, ImageEnhance, ImageFilter
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

# Set Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Tamil Dictionary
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
    "புதுக்கோட்டை": "Pudukkottai (City)"
}

# Preprocessing - Refined for Ancient Script

def preprocess_image(uploaded_image):
    image = uploaded_image.convert('L')
    image = image.filter(ImageFilter.MedianFilter(size=3))
    enhancer = ImageEnhance.Contrast(image)
    enhanced = enhancer.enhance(2.5)  # Increased contrast
    img = np.array(enhanced)
    img = cv2.resize(img, (1024, 768))
    _, binary = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary

# OCR

def recognize_text_tesseract(img, lang='tam'):
    temp_path = 'temp_processed.png'
    cv2.imwrite(temp_path, img)
    config = f'--oem 3 --psm 11 -l {lang}'  # psm 11 for sparse lines
    try:
        text = pytesseract.image_to_string(temp_path, config=config)
    except Exception as e:
        text = f"[ERROR] {e}"
    os.remove(temp_path)
    return text

# Clean Text

def clean_text(text, lang='tam'):
    if lang == 'tam':
        return ''.join([ch for ch in text if '\u0B80' <= ch <= '\u0BFF' or ch == ' '])
    elif lang == 'san':
        return ''.join([ch for ch in text if '\u0900' <= ch <= '\u097F' or ch == ' '])
    return text

# Translation / Transliteration

def translate_word(word, lang='tam'):
    if lang == 'tam' and word in tamil_ancient_words:
        return tamil_ancient_words[word]
    else:
        script_map = {
            'tam': (sanscript.TAMIL, sanscript.ITRANS),
            'san': (sanscript.DEVANAGARI, sanscript.ITRANS)
        }
        source, target = script_map.get(lang, (sanscript.DEVANAGARI, sanscript.ITRANS))
        return transliterate(word, source, target)

# Streamlit Interface

def run_app():
    st.markdown('<style>body { background-color: #f9f9f9; font-family:Arial; }</style>', unsafe_allow_html=True)
    st.title("📜 Enhanced Ancient Manuscript OCR & Translation (Tamil + Sanskrit)")
    st.write("Upload an image of a Tamil or Sanskrit manuscript to extract and translate text with greater fidelity.")

    lang = st.selectbox("Choose Language", ["Tamil", "Sanskrit"])
    lang_code = 'tam' if lang == "Tamil" else 'san'

    uploaded_file = st.file_uploader("Upload Manuscript Image", type=["jpg", "png", "jpeg"])

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)

        st.write("🔧 Preprocessing image with adaptive thresholding and filtering...")
        processed_img = preprocess_image(image)
        st.image(processed_img, caption="Preprocessed", use_container_width=True, channels="GRAY")

        st.write("🔍 Performing OCR...")
        raw_text = recognize_text_tesseract(processed_img, lang=lang_code)
        st.text_area("Raw OCR Text", raw_text, height=200)

        st.write("🧹 Cleaning Unicode text...")
        cleaned_text = clean_text(raw_text, lang=lang_code)
        st.text_area("Cleaned Text", cleaned_text, height=120)

        st.write("📖 Word-by-Word Translation / Transliteration:")
        for word in cleaned_text.split():
            translated = translate_word(word, lang=lang_code)
            st.markdown(f"{word}** ➜ {translated}")

if _name_ == "_main_":
    run_app()
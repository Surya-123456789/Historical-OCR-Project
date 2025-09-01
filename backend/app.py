from flask import Flask, request, jsonify
import os
import cv2
import pytesseract
import numpy as np
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
from utils import preprocess_image, recognize_text_tesseract, clean_tamil_text, translate_word

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    try:
        processed_img = preprocess_image(filepath)
        raw_text = recognize_text_tesseract(processed_img)
        cleaned_text = clean_tamil_text(raw_text)
        words_detected = cleaned_text.split()

        translations = []
        for word in words_detected:
            translations.append({
                "word": word,
                "translation": translate_word(word)
            })

        response = {
            "raw_text": raw_text,
            "cleaned_text": cleaned_text,
            "words_detected": words_detected,
            "translations": translations
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)

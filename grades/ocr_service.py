import pytesseract
from PIL import Image
import cv2
import numpy as np
import re

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


class GradeRecognizer:

    def __init__(self):
        self.lang = 'ukr+rus+eng'

    def preprocess_image(self, image_path):
        img = cv2.imread(image_path)

        height, width = img.shape[:2]
        if width < 2000:
            scale = 2000 / width
            img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        denoised = cv2.fastNlMeansDenoising(gray)

        thresh = cv2.adaptiveThreshold(
            denoised, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11, 2
        )

        return thresh

    def extract_text(self, image_path):
        try:
            processed = self.preprocess_image(image_path)

            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(
                processed,
                lang=self.lang,
                config=custom_config
            )

            return text
        except Exception as e:
            print(f"Помилка при розпізнаванні: {e}")
            return ""

    def clean_name(self, name):
        name = re.sub(r'\d+', '', name)
        name = re.sub(r'[^\w\s\'-іїєґІЇЄҐ]', '', name, flags=re.UNICODE)
        name = re.sub(r'\s+', ' ', name).strip()

        if len(name) < 5:
            return None

        return name

    def parse_grades(self, text):
        students_data = []
        lines = text.strip().split('\n')

        for line in lines:
            line = line.strip()
            if not line or len(line) < 5:
                continue

            if any(word in line.lower() for word in ['студент', 'дата', 'оцінк', 'table', 'name']):
                continue

            all_numbers = re.findall(r'\b\d+\b', line)
            grades = []

            for num_str in all_numbers:
                try:
                    num = int(num_str)
                    if (1 <= num <= 12) or (50 <= num <= 100):
                        grades.append(num)
                except:
                    continue

            name_part = re.sub(r'\b\d+\b', '', line)
            name_part = re.sub(r'\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b', '', name_part)

            name = self.clean_name(name_part)

            if name and grades and len(grades) >= 1:
                students_data.append({
                    'name': name,
                    'grades': grades
                })

        return students_data

    def recognize_from_image(self, image_path):
        text = self.extract_text(image_path)
        print(f"Розпізнаний текст:\n{text[:500]}\n")

        students = self.parse_grades(text)
        return students
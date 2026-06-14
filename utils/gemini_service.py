import os
import mimetypes
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-2.5-flash")

def ask_gemini(prompt):
    response = model.generate_content(prompt)
    return response.text


def analyze_image(image_path, prompt):
    mime_type, _ = mimetypes.guess_type(image_path)
    with open(image_path, "rb") as image:
        image_part = {
            "mime_type": mime_type or "image/jpeg",
            "data": image.read(),
        }
    response = model.generate_content([prompt, image_part])
    return response.text

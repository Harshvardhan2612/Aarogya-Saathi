import json
import google.generativeai as genai

MODEL = "gemini-3.5-flash-lite"

PROMPT = """
Read this handwritten prescription. Return ONLY JSON, no markdown:
{
  "doctor_name": "string or null",
  "medicines": [
    {"name": "string", "dosage": "string", "timing": "string such as 1-0-1 or after meals",
     "duration_days": integer or null}
  ],
  "follow_up_days": integer or null,
  "special_instructions": ["string"]
}
duration_days and follow_up_days must be plain numbers or null.
For any unreadable text value, write "Unclear - verify". Do not give medical advice.
"""

def to_int(value, default=None):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default

def read_prescription(api_key, image):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(MODEL)
    response = model.generate_content([PROMPT, image])
    text = response.text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)

def translate(api_key, text, language):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(MODEL)
    prompt = (f"Translate these medicine instructions into {language} for a patient. "
              f"Use simple words. Keep medicine names, doses and numbers unchanged.\n\n{text}")
    return model.generate_content(prompt).text
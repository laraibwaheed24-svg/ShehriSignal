import json
from google import genai
from backend.config import GEMINI_API_KEY


MODEL_NAME = "gemini-3.8-flash"


def analyze_complaint(title, description):

    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = f"""
    You are an AI assistant for ShehriSignal,
    a civic complaint management system.

    Analyze this citizen complaint:

    Title: {title}
    Description: {description}

    Identify:
    1. Category
    2. Priority (Low, Medium, High, Critical)
    3. Responsible government department
    4. Short summary

    Return your answer as valid JSON with these keys:
    category, priority, department, summary.

    Treat priority as a recommendation, not a final decision.
    Do not invent facts that are not in the complaint.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    return json.loads(response.text)

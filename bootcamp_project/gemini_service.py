"""
Gemini Service Module

Integrates with the Google Gemini API to extract structured JSON data
from cleaned resume text. Handles authentication, prompt creation, API requests,
error handling, markdown stripping, and strict JSON validation.
"""

import json
import os
import time
from dotenv import load_dotenv
from google import genai


def load_api_key():
    """Load and validate the Gemini API key from environment variables."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    placeholders = {
        "your_gemini_api_key_here",
        "your_actual_gemini_api_key_here",
        "your_actual_key",
        "your_api_key_here",
    }

    if not api_key or api_key.strip() in placeholders or api_key.startswith("your_"):
        raise ValueError(
            "GEMINI_API_KEY not found in environment. "
            "Please create a .env file and set GEMINI_API_KEY=your_actual_key."
        )

    return api_key



def load_cleaned_resume(file_path="cleaned.txt"):
    """Read the cleaned resume text from disk."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"'{file_path}' not found. Please run resume_processor.py first."
        )

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def create_prompt(cleaned_resume):
    """Create a structured prompt instructing Gemini to parse resume text into JSON."""
    return f"""
You are an expert resume parser and portfolio content generator.

Your task is to analyze the following cleaned resume and convert it into VALID JSON.

Strict Rules:
1. Use ONLY the information present in the resume.
2. NEVER invent skills.
3. NEVER invent projects.
4. NEVER invent companies.
5. NEVER invent achievements.
6. NEVER invent certifications.
7. NEVER invent education details.
8. NEVER invent dates.
9. NEVER invent GitHub, LinkedIn, social links, or project demo URLs.
10. If information is missing, use an empty string "" or an empty array [].
11. Return ONLY valid JSON.
12. Do NOT return Markdown or code blocks.
13. Do NOT explain anything.
14. The JSON must be directly parseable by Python's json.loads().
15. Do not use em dashes anywhere in the output. Use clean hyphens or commas instead.

Resume:

{cleaned_resume}

Return JSON exactly in this structure:

{{
    "name": "",
    "headline": "",
    "professional_summary": "",

    "education": [
        {{
            "degree": "",
            "institution": "",
            "duration": ""
        }}
    ],

    "skills": [],

    "projects": [
        {{
            "title": "",
            "description": "",
            "technologies": [],
            "github": "",
            "demo": ""
        }}
    ],

    "experience": [
        {{
            "role": "",
            "company": "",
            "duration": "",
            "description": ""
        }}
    ],

    "certifications": [],

    "achievements": [],

    "languages": [],

    "interests": [],

    "contact": {{
        "email": "",
        "phone": "",
        "location": "",
        "github": "",
        "linkedin": "",
        "twitter": "",
        "instagram": "",
        "behance": "",
        "dribbble": "",
        "youtube": "",
        "portfolio": ""
    }}
}}

For "projects[].technologies", include a technology only when the resume explicitly says it was used for that project.
For "projects[].github" and "projects[].demo", extract the specific link only if it is explicitly present in the resume text for that project; otherwise use "".
For "experience", include an entry only when the resume explicitly describes work, an internship, a job, or another clearly labelled experience. Otherwise return an empty array.
For "contact", extract social links only if explicitly mentioned in the resume. Never guess or hallucinate URLs.
"""


def call_gemini(prompt):
    """
    Send prompt to Google Gemini API and return raw text response.
    Implements model fallback and timeout configuration.
    """
    from google.genai import types

    configured_model = os.getenv("GEMINI_MODEL")
    models_to_try = [configured_model] if configured_model else []
    models_to_try.extend([
        "gemini-3.6-flash",
        "gemini-flash-latest",
        "gemini-2.5-flash",
    ])
    # Remove duplicates while preserving order
    deduped_models = []
    for m in models_to_try:
        if m and m not in deduped_models:
            deduped_models.append(m)

    last_error = None
    api_key = load_api_key()

    for model_name in deduped_models:
        for attempt in range(2):
            try:
                client = genai.Client(
                    api_key=api_key,
                    http_options={"timeout": 30_000}
                )

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.1,
                        max_output_tokens=4096,
                    )
                )

                text = response.text.strip() if response.text else ""

                # Strip markdown code fencing if returned
                if text.startswith("```json"):
                    text = text.replace("```json", "", 1)
                elif text.startswith("```"):
                    text = text.replace("```", "", 1)

                if text.endswith("```"):
                    text = text[:-3]

                text = text.strip()
                if text:
                    return text

            except Exception as e:
                last_error = e
                time.sleep(1)
                continue

    raise last_error or RuntimeError("Failed to generate portfolio data from Gemini API.")


def validate_json(text):
    """Parse and validate that the response text is valid JSON."""
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("Gemini returned JSON that is not an object/dictionary.")
        return data
    except json.JSONDecodeError as exc:
        raise ValueError(f"Gemini returned invalid JSON: {exc}")


def save_json(data, output_file="gemini_resume.json"):
    """Write parsed JSON dictionary to disk."""
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def generate_portfolio_data(cleaned_resume):
    """
    Run full Gemini AI extraction on cleaned resume text and return parsed dictionary.
    Used directly by the web application and CLI pipeline.
    """
    prompt = create_prompt(cleaned_resume)
    response_text = call_gemini(prompt)
    return validate_json(response_text)


def main():
    """CLI entry point to process cleaned.txt into gemini_resume.json."""
    print("\n========== Gemini Resume Service ==========\n")
    cleaned_resume = load_cleaned_resume("cleaned.txt")
    print("Loaded cleaned.txt successfully.")

    print("Sending resume to Google Gemini API...")
    portfolio_data = generate_portfolio_data(cleaned_resume)

    save_json(portfolio_data, "gemini_resume.json")
    print("Structured resume saved to 'gemini_resume.json' successfully.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Error in Gemini service: {error}")
        raise SystemExit(1)

# Setup Guide

A quick, step-by-step guide to run the AI-Assisted Resume Portfolio Generator locally.

---

## 1. Prerequisites

- **Python 3.10+** installed on your system
- A **Google Gemini API Key** ([Get a key from Google AI Studio](https://aistudio.google.com/app/apikey))

---

## 2. Install Dependencies

Open your terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

*(Optional: You may create and activate a virtual environment first with `python -m venv venv`)*

---

## 3. Configure Your Gemini API Key

1. Copy `.env.example` to create a `.env` file:
   - **Windows (PowerShell)**: `Copy-Item .env.example .env`
   - **macOS / Linux**: `cp .env.example .env`
2. Open `.env` in any text editor.
3. Add your personal Gemini API key:

```text
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

4. Save the file.

> **Security Note**: Never upload or commit your `.env` file to GitHub. It contains your private API key and is automatically excluded by `.gitignore`.

---

## 4. Run the Application

Start the web server by running:

```bash
python app.py
```

Then open your web browser and navigate to:

```text
http://localhost:5000
```

---

## 5. Generate Your Portfolio

1. **Choose an Input Method**:
   - **Select TXT File**: Upload a `.txt` resume file (a sample resume is available at `sample/resume.txt`).
   - **Write New TXT File**: Type or paste resume text directly into the web editor.
2. Click **Generate My Portfolio**.
3. **View and Export**:
   - Preview the generated portfolio directly in the live preview window.
   - Click **View Portfolio** to open it full screen in a new tab.
   - Click **Download HTML** to save the standalone portfolio file for immediate hosting or sharing.

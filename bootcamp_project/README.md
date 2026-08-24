# AI-Assisted Resume Portfolio Generator

A complete software application that transforms plain-text resumes into clean, modern, and responsive developer portfolio websites using Python, Google Gemini AI, HTML, and CSS.

---

## Project Overview

The AI-Assisted Resume Portfolio Generator reads raw, unstructured plain-text resume files, validates and normalizes the text, extracts structured information through Google Gemini AI, and dynamically generates a personalized developer portfolio website.

The application is engineered around strict responsible AI principles:
- **Zero Hallucination**: The AI extracts only facts explicitly written in the input resume.
- **Dynamic Section Rendering**: Missing sections are omitted cleanly rather than filled with synthetic or placeholder content.
- **Server-Side Security**: Gemini API keys are managed securely on the backend via environment variables and are never exposed to the client browser.

The project offers two flexible execution modes:
1. **Interactive Flask Web Application**: Complete with dual input modes (file upload or live text editor), dark and light themes, live iframe preview, and one-click standalone HTML export.
2. **Automated CLI Pipeline**: A terminal runner (`run.py`) for automated workflows, batch processing, and headless environments.

---

## What Does This Project Do?

Many developers and students maintain their resumes in plain text or standard document formats, but building a tailored portfolio website from scratch requires significant frontend setup and styling effort.

This project bridges that gap by:
1. **Ingesting Unstructured Text**: Accepting `.txt` resume files or direct text input without requiring specific markup.
2. **Normalizing and Validating Input**: Ensuring minimum length requirements (at least 100 characters), stripping excess whitespace, and cleaning blank lines.
3. **Structured AI Extraction**: Prompting Google Gemini with a rigorous JSON schema to extract verified personal details, summaries, skills, projects, work history, education, certifications, and contact links.
4. **Generating Standalone Web Portfolios**: Rendering a fully responsive, single-page HTML portfolio with embedded styling that can be viewed immediately or hosted on platforms like GitHub Pages, Netlify, or Vercel.

---

## Key Features

- **Dual Input Modes**:
  - **Select TXT File**: Upload an existing `.txt` resume file with drag and drop support.
  - **Write New TXT File**: Type or paste resume content directly into a built-in text editor with real-time word counting.
- **Smart Input Validation**: Automatically detects empty submissions, missing files, and short inputs (< 100 characters) with clear user feedback.
- **Strict Grounding in Source Data**: The system prompt strictly prohibits the AI from inventing jobs, skills, dates, companies, social links, or project repositories.
- **Conditional Section Rendering**: Every section is dynamically rendered. If a user has no certifications or work experience listed, the generator omits the section and re-indexes section numbers (01, 02, 03...) sequentially.
- **Zero Placeholder Artifacts**: No default placeholder images, broken links, or empty card outlines are ever rendered.
- **Live Preview and Standalone HTML Export**: View the generated portfolio directly in an embedded preview frame or download the standalone HTML file ready for deployment.
- **Dark and Light Theme Support**: Modern UI with theme switching, responsive design, and smooth animations.
- **Dual Runtime Support**: Full web interface powered by Flask and a rich-formatted CLI pipeline runner (`run.py`).

---

## Technologies Used

| Category | Technology | Purpose |
| --- | --- | --- |
| Core Language | Python 3.10+ | Resume parsing, validation, AI communication, and HTML generation |
| Backend Framework | Flask | Web server, API routing, and JSON endpoint handling |
| AI Integration | Google Gemini API (`google-genai` SDK) | Intelligent resume extraction and strict JSON structuring |
| Frontend | HTML5, Vanilla CSS, JavaScript | Interactive web app, light/dark themes, and responsive design |
| Terminal UI | Rich | Formatted console output and status panels for CLI runs |
| Environment Config | python-dotenv | Secure server-side loading of API keys from `.env` |

---

## Project Structure

```text
resume-portfolio-generator/
│
├── app.py                     # Flask web application entry point
├── resume_processor.py        # Resume reading, validation, and text cleaning
├── gemini_service.py          # Gemini API client, prompts, and JSON validation
├── portfolio_generator.py     # Dynamic HTML portfolio rendering engine
├── json_parser.py             # Safe JSON parser and getter utilities
├── run.py                     # CLI pipeline runner (runs processor -> gemini -> generator)
│
├── templates/
│   ├── index.html             # Web application landing page
│   └── template.html          # Portfolio HTML template with dynamic placeholders
│
├── static/
│   ├── css/
│   │   ├── style.css          # Landing page styles (light/dark themes, animations)
│   │   └── portfolio.css      # Generated portfolio stylesheet
│   └── js/
│       └── script.js          # Web app frontend interactivity and API calls
│
├── sample/
│   └── resume.txt             # Clean, safe sample resume for testing
│
├── resume.txt                 # Default input resume for CLI workflow
├── requirements.txt           # Python package dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules for keys, caches, and outputs
├── SETUP_GUIDE.md             # Step-by-step setup and execution guide for evaluators
└── README.md                  # Main project documentation
```

---

## How It Works

The application operates through three distinct processing phases:

```text
+-------------------+      +-------------------+      +----------------------+
|  1. Text Cleaning | ---> |  2. AI Extraction | ---> | 3. Portfolio Render  |
| (resume_processor)|      |  (gemini_service) |      | (portfolio_generator)|
+-------------------+      +-------------------+      +----------------------+
```

### Phase 1: Input Validation and Normalization (`resume_processor.py`)
- Reads raw text from file upload, web editor, or `resume.txt`.
- Validates that content is present and contains at least 100 characters.
- Strips trailing whitespace, collapses duplicate blank lines, and normalizes formatting into `cleaned.txt`.

### Phase 2: AI Parsing and Schema Enforcement (`gemini_service.py`)
- Reads the cleaned resume text and injects it into a structured system prompt.
- Invokes Google Gemini (`gemini-2.5-flash`, `gemini-3.6-flash`, or `gemini-flash-latest`).
- Receives response in JSON format, strips any markdown code blocks, validates the schema, and saves structured data to `gemini_resume.json`.

### Phase 3: Dynamic HTML Generation (`portfolio_generator.py`)
- Loads structured JSON from memory or disk.
- Analyzes which sections contain verified data.
- Dynamically numbers active sections (01, 02, 03...).
- Inlines CSS and compiles a self-contained, responsive `portfolio.html` file.

---

## Architecture / Workflow

```text
+-------------------------------------------------------+
|                 User Input (Web / CLI)                |
|       - Option A: Upload TXT Resume File              |
|       - Option B: Type/Paste Resume in Web Editor     |
|       - Option C: Provide resume.txt for CLI          |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|             resume_processor.ResumeCleaner            |
|       - Validates minimum length (>= 100 chars)       |
|       - Strips excess whitespace and blank lines      |
|       - Produces cleaned.txt                          |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  gemini_service Module                |
|       - Loads GEMINI_API_KEY from .env (server-side)  |
|       - Constructs zero-hallucination prompt          |
|       - Calls Google Gemini API with JSON mode        |
|       - Validates and saves gemini_resume.json        |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|             portfolio_generator.render_portfolio      |
|       - Evaluates present vs. absent sections         |
|       - Sequentially numbers active sections          |
|       - Escapes HTML entities and sanitizes links     |
|       - Generates standalone portfolio.html           |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                     Output Display                    |
|       - Live interactive preview in web browser       |
|       - Standalone HTML export for immediate hosting  |
+-------------------------------------------------------+
```

---

## Portfolio Features

The generated developer portfolio includes the following conditional sections:

| Section | Content Description | Behavior When Missing |
| --- | --- | --- |
| **Hero / Header** | Candidate name, professional headline, and quick contact action buttons | Uses fallback header; buttons hide if links missing |
| **About Me** | Extracted professional summary highlighting background and focus areas | Section is completely omitted |
| **Skills** | Technical competencies grouped as modern, styled tag badges | Section is completely omitted |
| **Projects** | Project cards with descriptions, tech stacks, GitHub links, and live demo links | Section is completely omitted; links hide if unlisted |
| **Experience** | Chronological career history with roles, companies, dates, and key accomplishments | Section is completely omitted |
| **Education** | Academic background with degree, institution, and graduation timeframe | Section is completely omitted |
| **Certifications** | Professional credentials, licenses, and verified certifications | Section is completely omitted |
| **Achievements** | Honors, awards, hackathon recognitions, and competitive milestones | Section is completely omitted |
| **Languages** | Spoken and programming languages | Section is completely omitted |
| **Interests** | Personal interests and technical hobbies | Section is completely omitted |
| **Contact & Footer** | Direct email, phone, location, and social links (GitHub, LinkedIn, Twitter, Portfolio) | Only verified contact links are rendered |

---

## Testing

The system has been verified across multiple input scenarios and edge cases:

| Test Case | Input Scenario | Expected Outcome | Result |
| --- | --- | --- | --- |
| Valid Resume File | Upload `sample/resume.txt` or choose file | Complete portfolio generated with correct sections | PASS |
| Manual Resume Input | Paste resume text into web editor | Complete portfolio generated with correct sections | PASS |
| Missing Resume File | Run CLI when `resume.txt` is missing | Informative FileNotFoundError with clear instructions | PASS |
| Empty Resume Input | Submit blank text or empty file | Validation error: "Resume content is empty" | PASS |
| Short Resume Input | Submit text with fewer than 100 characters | Validation error: "Resume content is too short" | PASS |
| Incomplete Resume | Resume missing work experience or skills | Present sections render; missing sections are omitted | PASS |
| Missing API Key | `GEMINI_API_KEY` missing from `.env` | Config error: "Gemini API key is not set" | PASS |
| Invalid API Key | Malformed or unauthorized API key in `.env` | Graceful error message returned without crashing | PASS |
| Markdown JSON Response | Gemini returns markdown code blocks | Fences stripped safely before JSON parsing | PASS |
| Mobile Responsiveness | Viewport width below 768px | Responsive stacked layout and touch navigation | PASS |

---

## Responsible AI and Privacy

### 1. Data Privacy and Security
- **Strict Server-Side Key Management**: The Gemini API key is loaded only on the server through environment variables. The browser never makes direct API calls and never receives API credentials.
- **Local Text Processing**: Resume content is processed in memory on your local machine and transmitted securely to the Gemini API endpoint.
- **Safe Test Data**: All sample resumes provided in this repository are synthetic and free from personal passwords, government identification numbers, and financial details.
- **Git Protection**: The `.env` file is explicitly ignored in `.gitignore` to prevent credential leakage.

### 2. Preventing AI Hallucinations
- **Strict Prompt Grounding**: The system prompt instructs Gemini to use only facts explicitly written in the input resume text.
- **No Data Fabrication**: The AI is instructed never to guess dates, companies, skills, social links, or project URLs.
- **Conditional Visibility**: If an applicant has not listed certifications or work experience, the generator omits the corresponding section rather than displaying empty cards.

### 3. Human Oversight and Verification
- **User Review Step**: The live preview and HTML export features allow the user to review all generated portfolio content against their original resume before sharing or publishing.

---

## Limitations

- **Plain Text Input**: The application currently accepts plain text (`.txt`) input. PDF and DOCX files must be converted to plain text before processing.
- **Internet Dependency**: Portfolio generation requires an active internet connection to communicate with the Google Gemini API.
- **Heading Clarity**: Resumes with clearly delineated sections (e.g., "Education", "Skills", "Projects", "Experience") yield the highest extraction accuracy.

---

## AI Usage

In accordance with project requirements, this section documents all AI tools and assistance utilized during development:

### 1. Google Gemini API (Core Application AI)
- **AI Tool**: Google Gemini API (`gemini-2.5-flash` / `gemini-3.6-flash` / `gemini-flash-latest`).
- **Prompt and Schema Design**: A structured system prompt instructing Gemini to analyze cleaned plain-text resume content and extract a strict JSON schema covering personal information, headline, summary, education, skills, projects, experience, certifications, achievements, languages, interests, and contact links.
- **Anti-Hallucination Constraints**: The prompt explicitly enforces zero hallucinations (no invented skills, dates, companies, or URLs) and returns empty strings or arrays for unmentioned sections.
- **Defensive Implementation**:
  - Implemented automatic stripping of markdown code fencing (````json ... ````).
  - Added schema validation to ensure missing or null attributes default safely to empty values without runtime exceptions.
  - Implemented model fallback logic to maintain high availability across API quotas.

### 2. AI Coding Assistant (Development and Refactoring)
- **AI Tool**: Antigravity AI Coding Assistant.
- **Tasks Executed**:
  - Architectural audit and modular refactoring into single-responsibility Python modules (`resume_processor.py`, `gemini_service.py`, `portfolio_generator.py`, `json_parser.py`, `app.py`, `run.py`).
  - Frontend engineering of the responsive web interface (`templates/index.html`, `static/css/style.css`, `static/js/script.js`).
  - Documentation reorganization into two streamlined files (`README.md` and `SETUP_GUIDE.md`).
- **Human Review and Verification**:
  - All AI-assisted code was manually reviewed, executed, and validated for correctness.
  - API key protection was verified server-side with zero frontend exposure.
  - All test cases (valid input, empty input, short input, missing files, API key errors) were verified.

---

## Team / Contributors

This project was developed for demonstration and educational purposes.

---

**For complete installation and usage instructions, see [SETUP_GUIDE.md](SETUP_GUIDE.md).**

"""
AI-Assisted Resume Portfolio Generator - Flask Web Application

Provides the web interface for the resume portfolio generator.
Connects the modular Python backend pipeline:
  - resume_processor.py: for text validation and cleaning
  - gemini_service.py: for Google Gemini AI extraction
  - portfolio_generator.py: for dynamic HTML portfolio generation
"""

import json
import logging
import os
import traceback
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import pipeline modules
from resume_processor import ResumeCleaner
from gemini_service import generate_portfolio_data, load_api_key
from portfolio_generator import render_portfolio

# Flask application
app = Flask(__name__)

# Configure logging: errors are logged server-side, never sent raw to the user
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# Response Headers
# ---------------------------------------------------------------------

@app.after_request
def add_cache_headers(response):
    """Disable aggressive browser caching for development and interactive updates."""
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------

@app.route("/")
def index():
    """Serve the landing page web interface."""
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    """
    Receive resume text, run the full pipeline, and return portfolio HTML.

    Expected JSON body:
        { "resume_text": "..." }

    Returns JSON:
        Success: { "success": true, "portfolio_html": "...", "data": {...} }
        Error:   { "success": false, "error": "..." }
    """
    try:
        # 1. Extract resume text
        body = request.get_json(silent=True)

        if not body or "resume_text" not in body:
            return jsonify({
                "success": False,
                "error": "No resume text provided. Please upload a file or type your resume."
            }), 400

        resume_text = body["resume_text"]

        # 2. Validate API key is configured
        try:
            load_api_key()
        except ValueError:
            logger.error("GEMINI_API_KEY not configured")
            return jsonify({
                "success": False,
                "error": "Server configuration error: Gemini API key is not set. "
                         "Please create a .env file and set GEMINI_API_KEY."
            }), 500

        # 3. Clean and validate the resume
        try:
            cleaned = ResumeCleaner.clean_text(resume_text)
        except ValueError as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 400

        logger.info("Resume cleaned successfully (%d characters)", len(cleaned))

        # 4. Send to Gemini and get structured JSON
        try:
            portfolio_data = generate_portfolio_data(cleaned)
        except ValueError as e:
            logger.error("Gemini returned invalid JSON: %s", e)
            return jsonify({
                "success": False,
                "error": "The AI returned an invalid response. Please try again."
            }), 502
        except Exception as e:
            logger.error("Gemini API error: %s\n%s", e, traceback.format_exc())
            return jsonify({
                "success": False,
                "error": "Failed to connect to the AI service. Please check your API key and try again."
            }), 502

        logger.info(
            "Gemini returned valid portfolio data for: %s",
            portfolio_data.get("name", "Unknown")
        )

        # 5. Generate portfolio HTML
        try:
            portfolio_html = render_portfolio(portfolio_data)
        except Exception as e:
            logger.error("HTML generation failed: %s\n%s", e, traceback.format_exc())
            return jsonify({
                "success": False,
                "error": "Failed to generate the portfolio HTML. Please try again."
            }), 500

        logger.info("Portfolio HTML generated successfully")

        # 6. Return the successful response
        return jsonify({
            "success": True,
            "portfolio_html": portfolio_html,
            "data": portfolio_data
        })

    except Exception as e:
        logger.error("Unexpected error: %s\n%s", e, traceback.format_exc())
        return jsonify({
            "success": False,
            "error": "An unexpected error occurred. Please try again."
        }), 500


# ---------------------------------------------------------------------
# Main Execution
# ---------------------------------------------------------------------

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    print("\n========================================================")
    print("  AI-Assisted Resume Portfolio Generator")
    print(f"  Web application running at: http://localhost:{port}")
    print("========================================================\n")

    app.run(host="0.0.0.0", port=port, debug=debug)

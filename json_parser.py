"""
JSON Parser Module

Provides helper utilities and getter methods for safely inspecting
and extracting structured resume data from Gemini-generated JSON.
"""

import json
import os


class ResumeParser:
    """Helper parser class with safe getter methods for structured resume JSON."""

    def __init__(self, filename="gemini_resume.json"):
        self.filename = filename
        self.data = {}

    def load_json(self):
        """Read and parse the JSON file safely from disk."""
        if not os.path.exists(self.filename):
            raise FileNotFoundError(
                f"File '{self.filename}' not found. Please run the extraction service first."
            )

        with open(self.filename, "r", encoding="utf-8") as file:
            try:
                self.data = json.load(file)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Failed to parse JSON from '{self.filename}': {exc}")

        if not isinstance(self.data, dict):
            self.data = {}

        return self.data

    def get_name(self):
        return self.data.get("name", "") or ""

    def get_headline(self):
        return self.data.get("headline", "") or ""

    def get_summary(self):
        return self.data.get("professional_summary", "") or ""

    def get_education(self):
        edu = self.data.get("education", [])
        return edu if isinstance(edu, list) else []

    def get_skills(self):
        skills = self.data.get("skills", [])
        return skills if isinstance(skills, list) else []

    def get_projects(self):
        projects = self.data.get("projects", [])
        return projects if isinstance(projects, list) else []

    def get_experience(self):
        exp = self.data.get("experience", [])
        return exp if isinstance(exp, list) else []

    def get_certifications(self):
        certs = self.data.get("certifications", [])
        return certs if isinstance(certs, list) else []

    def get_achievements(self):
        ach = self.data.get("achievements", [])
        return ach if isinstance(ach, list) else []

    def get_languages(self):
        langs = self.data.get("languages", [])
        return langs if isinstance(langs, list) else []

    def get_interests(self):
        interests = self.data.get("interests", [])
        return interests if isinstance(interests, list) else []

    def get_contact(self):
        contact = self.data.get("contact", {})
        return contact if isinstance(contact, dict) else {}

    def get_resume(self):
        """Return the complete sanitized dictionary."""
        return {
            "name": self.get_name(),
            "headline": self.get_headline(),
            "summary": self.get_summary(),
            "education": self.get_education(),
            "skills": self.get_skills(),
            "projects": self.get_projects(),
            "experience": self.get_experience(),
            "certifications": self.get_certifications(),
            "achievements": self.get_achievements(),
            "languages": self.get_languages(),
            "interests": self.get_interests(),
            "contact": self.get_contact(),
        }


if __name__ == "__main__":
    parser = ResumeParser()
    try:
        parser.load_json()
        print("Parsed resume data successfully:")
        print(json.dumps(parser.get_resume(), indent=2))
    except Exception as err:
        print(f"Parser note: {err}")

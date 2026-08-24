"""
Resume Processor Module

Handles reading, validating, and cleaning raw plain-text resume files.
Performs input validation (checking for missing files, empty content, and short input)
and normalizes whitespace and blank lines before sending to the AI extraction pipeline.
"""

import os
import re


class ResumeCleaner:
    """Class for reading, validating, and cleaning resume text files."""

    def __init__(self, input_file="resume.txt", output_file="cleaned.txt"):
        self.input_file = input_file
        self.output_file = output_file
        self.cleaned_text = ""

    def read_resume(self):
        """Read and validate the raw resume file from disk."""
        if not os.path.exists(self.input_file):
            raise FileNotFoundError(
                f"Resume file '{self.input_file}' not found. Please provide a valid resume file."
            )

        with open(self.input_file, "r", encoding="utf-8") as file:
            text = file.read()

        stripped = text.strip()
        if not stripped:
            raise ValueError("Resume file is empty. Please provide resume content.")

        if len(stripped) < 100:
            raise ValueError(
                "Resume content is too short (minimum 100 characters required). "
                "Please provide a more detailed resume."
            )

        return text

    @staticmethod
    def clean_text(text):
        """
        Validate and clean raw resume text string in memory.
        Used by both the web interface and CLI pipeline.
        """
        stripped = str(text).strip() if text else ""

        if not stripped:
            raise ValueError("Resume content is empty. Please provide resume text.")

        if len(stripped) < 100:
            raise ValueError(
                "Resume content is too short (minimum 100 characters required). "
                "Please provide at least a few lines of detail."
            )

        cleaned_lines = []
        previous_blank = False

        for line in stripped.splitlines():
            normalized_line = re.sub(r"\s+", " ", line).strip()
            if normalized_line:
                cleaned_lines.append(normalized_line)
                previous_blank = False
            else:
                if not previous_blank:
                    cleaned_lines.append("")
                    previous_blank = True

        return "\n".join(cleaned_lines).strip()

    def clean_resume(self, text):
        """Clean the provided raw text and store it in self.cleaned_text."""
        self.cleaned_text = self.clean_text(text)
        return self.cleaned_text

    def save_cleaned_resume(self):
        """Save the cleaned text to the output file."""
        with open(self.output_file, "w", encoding="utf-8") as file:
            file.write(self.cleaned_text)

    def run(self):
        """Execute the full file reading, cleaning, and saving workflow."""
        text = self.read_resume()
        self.clean_resume(text)
        self.save_cleaned_resume()
        print(f"Resume cleaned successfully. Output saved to '{self.output_file}'.")
        return self.cleaned_text


def process_resume(input_path="resume.txt", output_path="cleaned.txt"):
    """Convenience function to process a resume file from disk."""
    cleaner = ResumeCleaner(input_file=input_path, output_file=output_path)
    return cleaner.run()


if __name__ == "__main__":
    try:
        process_resume()
    except Exception as error:
        print(f"Error in resume processor: {error}")
        raise SystemExit(1)

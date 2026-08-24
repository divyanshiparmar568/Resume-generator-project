"""
CLI Pipeline Runner for AI-Assisted Resume Portfolio Generator

Runs the end-to-end processing pipeline sequentially:
1. resume_processor.py: Reads and cleans resume.txt -> creates cleaned.txt
2. gemini_service.py: Sends cleaned text to Gemini AI -> creates gemini_resume.json
3. portfolio_generator.py: Converts JSON to dynamic HTML -> creates portfolio.html
4. Opens the generated portfolio.html in the default web browser.
"""

import subprocess
import sys
import webbrowser
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

console = Console()

SCRIPTS = [
    ("resume_processor.py", "Step 1: Cleaning and validating resume text"),
    ("gemini_service.py", "Step 2: AI extraction via Google Gemini"),
    ("portfolio_generator.py", "Step 3: Generating responsive portfolio HTML"),
]


def run_script(script_name, description):
    """Run a pipeline script as a subprocess and display formatted output."""
    console.print(f"[bold cyan]Running {script_name}[/bold cyan] ({description})...")

    result = subprocess.run(
        [sys.executable, script_name],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        error_output = result.stderr.strip() or result.stdout.strip()
        console.print()
        console.print(
            Panel.fit(
                error_output or "The script exited with an error.",
                title=f"[red]{script_name} Failed",
                border_style="red"
            )
        )
        sys.exit(1)

    console.print(f"[green][OK] {script_name} completed successfully.[/green]\n")


def open_portfolio():
    """Attempt to open the generated portfolio in the default browser."""
    file_path = Path("portfolio.html").resolve()

    if file_path.exists():
        opened = webbrowser.open(file_path.as_uri())
        if opened:
            console.print(
                "[bold green]Portfolio opened successfully in your browser![/bold green]"
            )
        else:
            console.print(
                "[yellow]Portfolio generated at portfolio.html. Open it in any browser.[/yellow]"
            )
    else:
        console.print("[red]portfolio.html not found.[/red]")


def main():
    """Run the complete CLI pipeline."""
    console.clear()
    console.print(
        Panel.fit(
            "[bold cyan]AI-Assisted Resume Portfolio Generator[/bold cyan]\n\n"
            "Pipeline: resume.txt -> resume_processor -> gemini_service -> portfolio_generator",
            border_style="bright_blue"
        )
    )
    console.print()

    for script_name, description in SCRIPTS:
        run_script(script_name, description)

    console.print(
        Panel.fit(
            "[bold green]Portfolio Generated Successfully![/bold green]\n"
            "Output file: portfolio.html",
            border_style="green"
        )
    )
    console.print()
    open_portfolio()


if __name__ == "__main__":
    main()

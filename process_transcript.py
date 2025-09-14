#!/usr/bin/env python3
"""
Processes a raw text transcript to generate a formatted, high-quality
version and a summary using the Gemini API.
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Environment and Dependency Check ---
try:
    from dotenv import load_dotenv
except ImportError:
    logger.error("python-dotenv is not installed. Please run: pip install python-dotenv")
    sys.exit(1)

try:
    import google.generativeai as genai
except ImportError:
    logger.error("google-generativeai is not installed. Please run: pip install google-generativeai")
    sys.exit(1)

# --- Core Functions ---
def load_api_key():
    """Load Gemini API key from .env file."""
    load_dotenv()  # Load environment variables from .env
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY not found in .env file or environment variables.")
        sys.exit(1)
    return api_key

def generate_content(api_key: str, transcript: str, prompt_type: str) -> str:
    """
    Generates content using the Gemini API based on the provided transcript and prompt type.

    Args:
        api_key: The Gemini API key.
        transcript: The raw transcript text.
        prompt_type: Either 'format' or 'summarize'.

    Returns:
        The generated content as a string.
    """
    model = genai.GenerativeModel('gemini-2.5-flash')
    genai.configure(api_key=api_key)

    prompts = {
        "format": (
            "You are a transcription correction expert. Take the following raw, unformatted ASR transcript "
            "and format it into a clean, readable document. Correct punctuation, capitalization, and sentence structure. "
            "Fix any obvious transcription errors. Ensure the output is a polished, accurate representation of the spoken content. "
            "Do not add any commentary or headers. Just provide the corrected transcript text.\n\n---\n\n{transcript}"
        ),
        "summarize": (
            "You are an expert summarizer. Provide a concise, high-quality summary of the following transcript. "
            "Identify the key topics, main points, and any conclusions or action items. "
            "The summary should be easy to read and capture the essence of the conversation.\n\n---\n\n{transcript}"
        )
    }

    if prompt_type not in prompts:
        raise ValueError("Invalid prompt_type specified.")

    try:
        logger.info(f"Sending request to Gemini API for {prompt_type}...")
        response = model.generate_content(prompts[prompt_type].format(transcript=transcript))
        logger.info("Successfully received response from Gemini API.")
        return response.text
    except Exception as e:
        logger.error(f"An error occurred with the Gemini API: {e}")
        return f"Error: Could not generate content for {prompt_type}."

def main():
    """Main function to process the transcript."""
    parser = argparse.ArgumentParser(
        description="Clean and summarize a raw transcript file using the Gemini API."
    )
    parser.add_argument(
        "input_file",
        type=Path,
        help="Path to the raw transcript text file."
    )
    parser.add_argument(
        "output_file",
        type=Path,
        help="Path for the final output Markdown file."
    )
    args = parser.parse_args()

    # --- Input File Validation ---
    if not args.input_file.is_file():
        logger.error(f"Input file not found: {args.input_file}")
        sys.exit(1)

    # --- API Key and Transcript Loading ---
    api_key = load_api_key()
    logger.info(f"Reading transcript from {args.input_file}")
    raw_transcript = args.input_file.read_text()

    if not raw_transcript.strip():
        logger.warning("Input transcript is empty. Nothing to process.")
        # Write an empty file to signify completion
        args.output_file.write_text("# Empty Transcript\n\nNo content to process.")
        sys.exit(0)

    # --- Content Generation ---
    summary = generate_content(api_key, raw_transcript, "summarize")
    formatted_transcript = generate_content(api_key, raw_transcript, "format")

    # --- Markdown Output ---
    logger.info(f"Writing final Markdown output to {args.output_file}")
    markdown_content = (
        f"# Summary\n\n{summary}\n\n---\n\n"
        f"# Full Transcript\n\n{formatted_transcript}\n"
    )

    try:
        args.output_file.write_text(markdown_content)
        logger.info("Successfully created Markdown file.")
    except IOError as e:
        logger.error(f"Failed to write to output file: {e}")
        sys.exit(1)

    logger.info("Processing complete!")


if __name__ == "__main__":
    main()

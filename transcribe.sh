#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# --- Configuration ---
URL="$1"
# Clean up escaped backslashes that might be present in the URL
CLEAN_URL=$(echo "$URL" | sed 's/\\//g')


DOWNLOAD_DIR="./downloads"
# Define FILENAME_BASE later, once the name is known.
FILENAME_BASE=""


# --- Cleanup Function ---
# Ensures temporary files are deleted even if the script fails.
cleanup() {
  echo "\nCleaning up temporary files..."
  # Only try to remove files if FILENAME_BASE was set
  if [ -n "$FILENAME_BASE" ]; then
    rm -f "${DOWNLOAD_DIR}/${FILENAME_BASE}.wav"
    rm -f "${DOWNLOAD_DIR}/${FILENAME_BASE}.txt"
    echo "Cleanup complete."
  else
    echo "No files to clean up."
  fi
}

trap cleanup EXIT

# --- Validation ---
if [ -z "$URL" ]; then
  echo "Error: No YouTube URL provided."
  echo "Usage: $0 \"<youtube_url>\""
  exit 1
fi

# --- Main Workflow ---

# 1. Activate Virtual Environment
echo "Activating Python virtual environment..."
source venv/bin/activate

# 2. Install/Upgrade Dependencies
echo "\nEnsuring Python dependencies are installed and up-to-date..."
pip install --upgrade -r requirements.txt

# 2. Download Audio
echo "\nStep 1: Downloading audio..."
# The python script will output the full path to the wav file
WAV_FILE_PATH=$(python youtube_audio_downloader.py "$CLEAN_URL")

if [ ! -f "$WAV_FILE_PATH" ]; then
    echo "Error: Audio download failed. WAV file not found."
    exit 1
fi

echo "Audio downloaded to: $WAV_FILE_PATH"

# Extract filename without extension to use for other files
FILENAME_BASE=$(basename "$WAV_FILE_PATH" .wav)

# 3. Transcribe Audio
# The raw transcript is saved to a text file in the downloads directory.
RAW_TRANSCRIPT_PATH="${DOWNLOAD_DIR}/${FILENAME_BASE}.txt"
echo "\nStep 2: Transcribing audio with Parakeet/MLX..."
parakeet-mlx "$WAV_FILE_PATH" --model models/parakeet-tdt-1.1b --output-format txt --output-dir "$DOWNLOAD_DIR"
echo "Raw transcript saved to: $RAW_TRANSCRIPT_PATH"

# 4. Process with Gemini
# The final output is a Markdown file in the specified directory.
TRANSCRIPTS_DIR="/Users/prateek/Documents/transcripts"
mkdir -p "$TRANSCRIPTS_DIR"
# We derive the output name from the base filename.
MARKDOWN_OUTPUT_PATH="${TRANSCRIPTS_DIR}/${FILENAME_BASE}.md"
echo "\nStep 3: Processing transcript with Gemini to create Markdown file..."
python process_transcript.py "$RAW_TRANSCRIPT_PATH" "$MARKDOWN_OUTPUT_PATH"


echo "\n--------------------------------------------------"
echo "Success! Final output saved to: ${MARKDOWN_OUTPUT_PATH}"
echo "--------------------------------------------------"

# The 'trap' will handle cleanup automatically upon exit.

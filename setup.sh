#!/bin/bash

# Setup script for YouTube Audio Downloader with Parakeet TDT
# This script installs all necessary dependencies

echo "========================================"
echo "YouTube Audio Downloader Setup"
echo "========================================"

# Detect OS
OS="$(uname -s)"
case "${OS}" in
    Linux*)     OS_TYPE=Linux;;
    Darwin*)    OS_TYPE=Mac;;
    CYGWIN*)    OS_TYPE=Windows;;
    MINGW*)     OS_TYPE=Windows;;
    *)          OS_TYPE="UNKNOWN:${OS}"
esac

echo "Detected OS: ${OS_TYPE}"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python
echo "Checking Python installation..."
if command_exists python3; then
    PYTHON_CMD=python3
    PIP_CMD=pip3
elif command_exists python; then
    PYTHON_CMD=python
    PIP_CMD=pip
else
    echo "Error: Python is not installed"
    echo "Please install Python 3.8 or higher from https://www.python.org"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
echo "Found Python version: $PYTHON_VERSION"

# Check and install ffmpeg
echo ""
echo "Checking ffmpeg installation..."
if ! command_exists ffmpeg; then
    echo "ffmpeg not found. Installing..."
    
    case "${OS_TYPE}" in
        Linux)
            if command_exists apt-get; then
                sudo apt-get update
                sudo apt-get install -y ffmpeg
            elif command_exists yum; then
                sudo yum install -y ffmpeg
            elif command_exists pacman; then
                sudo pacman -S ffmpeg
            else
                echo "Please install ffmpeg manually for your Linux distribution"
            fi
            ;;
        Mac)
            if command_exists brew; then
                brew install ffmpeg
            else
                echo "Please install Homebrew first: https://brew.sh"
                echo "Then run: brew install ffmpeg"
            fi
            ;;
        Windows)
            echo "Please download ffmpeg from: https://ffmpeg.org/download.html"
            echo "And add it to your PATH"
            ;;
    esac
else
    echo "ffmpeg is already installed"
fi

# Create virtual environment
echo ""
echo "Creating Python virtual environment..."
$PYTHON_CMD -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "${OS_TYPE}" == "Windows" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Upgrade pip
echo ""
echo "Upgrading pip..."
$PIP_CMD install --upgrade pip

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
$PIP_CMD install -r requirements.txt

# Special handling for Apple Silicon Macs
if [[ "${OS_TYPE}" == "Mac" ]] && [[ $(uname -m) == "arm64" ]]; then
    echo ""
    echo "Detected Apple Silicon Mac (M1/M2/M3)"
    echo "Installing MLX for optimized performance..."
    $PIP_CMD install mlx mlx-lm
fi

# Create downloads directory
mkdir -p downloads
mkdir -p models

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Usage examples:"
echo ""
echo "1. Download a single video:"
echo "   $PYTHON_CMD youtube_audio_downloader.py https://youtube.com/watch?v=VIDEO_ID"
echo ""
echo "2. Download with custom name:"
echo "   $PYTHON_CMD youtube_audio_downloader.py https://youtube.com/watch?v=VIDEO_ID -n my_audio"
echo ""
echo "3. Download and transcribe:"
echo "   $PYTHON_CMD youtube_audio_downloader.py https://youtube.com/watch?v=VIDEO_ID -t"
echo ""
echo "4. Download multiple videos:"
echo "   $PYTHON_CMD youtube_audio_downloader.py URL1 URL2 URL3"
echo ""
echo "5. Setup model only (one-time):"
echo "   $PYTHON_CMD youtube_audio_downloader.py --setup-model URL"
echo ""
echo "Note: Activate the virtual environment before running:"
echo "  source venv/bin/activate  (Linux/Mac)"
echo "  venv\\Scripts\\activate   (Windows)"
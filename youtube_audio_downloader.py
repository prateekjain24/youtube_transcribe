#!/usr/bin/env python3
"""
YouTube Audio Downloader with WAV conversion.
This script downloads audio from a YouTube video and converts it to WAV format.
"""

import sys
import argparse
import logging
import shutil
from pathlib import Path
from typing import Optional

# Configure logging - force output to stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger(__name__)

# Import required libraries with error handling
try:
    import yt_dlp
    import ffmpeg
except ImportError:
    logger.error("Missing required packages. Please install them using:")
    logger.error("pip install yt-dlp ffmpeg-python")
    sys.exit(1)


class YouTubeAudioDownloader:
    """Handle YouTube audio downloading and conversion"""

    def __init__(self, output_dir: str = "downloads"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def download_audio(self, url: str, output_filename: Optional[str] = None) -> Optional[Path]:
        """
        Download audio from YouTube and convert to WAV.

        Args:
            url: YouTube video URL.
            output_filename: Optional custom filename (without extension).

        Returns:
            Absolute path to the downloaded WAV file or None if failed.
        """
        try:
            # Configure yt-dlp options
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
                'quiet': True,
                'no_warnings': True,
                'noprogress': True,  # Explicitly disable progress bar
                'extractaudio': True,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'wav',
                    'preferredquality': '192',
                }],
            }

            # If custom filename provided, use it
            if output_filename:
                ydl_opts['outtmpl'] = str(self.output_dir / f'{output_filename}.%(ext)s')

            # Download the audio
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info(f"Downloading audio from: {url}")
                info = ydl.extract_info(url, download=True)

                # After download and post-processing, the final file is a WAV.
                # We can construct the expected path by getting the sanitized title
                # from yt-dlp and adding the .wav extension.
                
                # Get the sanitized filename (without extension) that yt-dlp used
                base_filename_no_ext = Path(ydl.prepare_filename(info)).stem
                
                # Construct the expected path for the final .wav file
                wav_file = self.output_dir / f"{base_filename_no_ext}.wav"

                if wav_file.exists():
                    absolute_path = wav_file.resolve()
                    logger.info(f"Successfully downloaded and converted to: {absolute_path}")
                    return absolute_path
                else:
                    logger.warning(f"WAV file was not found at the expected path: {wav_file}")
                    # As a fallback, scan the directory for the newest .wav file.
                    # This can recover from subtle filename mismatches.
                    list_of_wavs = self.output_dir.glob('*.wav')
                    latest_wav = max(list_of_wavs, key=lambda p: p.stat().st_ctime, default=None)
                    
                    if latest_wav:
                        logger.info(f"Found a WAV file by scanning directory: {latest_wav}")
                        return latest_wav.resolve()

                    logger.error("WAV file was not created and could not be found.")
                    return None

        except Exception as e:
            logger.error(f"Error downloading audio: {str(e)}")
            return None


def main():
    """Main function with CLI interface"""
    parser = argparse.ArgumentParser(
        description="Download a YouTube video's audio as a WAV file."
    )
    parser.add_argument(
        "url",
        help="YouTube video URL to download."
    )
    parser.add_argument(
        "-o", "--output-dir",
        default="downloads",
        help="Output directory for downloaded files (default: downloads)."
    )
    parser.add_argument(
        "-n", "--name",
        help="Custom filename for the output file (without extension)."
    )

    args = parser.parse_args()

    # Check if ffmpeg is available
    if not shutil.which("ffmpeg"):
        logger.warning("ffmpeg not found in PATH. Please install it.")
        logger.info("  - On macOS: brew install ffmpeg")
        logger.info("  - On Debian/Ubuntu: sudo apt-get install ffmpeg")
        sys.exit(1)

    # Initialize downloader
    downloader = YouTubeAudioDownloader(args.output_dir)

    # Download audio
    wav_file_path = downloader.download_audio(args.url, args.name)

    if wav_file_path:
        # Print the absolute path to stdout for shell script consumption
        print(wav_file_path)
        return 0
    else:
        logger.error("Failed to download audio.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

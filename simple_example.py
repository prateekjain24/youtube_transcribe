#!/usr/bin/env python3
"""
Simple example script for downloading YouTube audio and transcribing with Parakeet TDT
"""

import sys
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def simple_download_and_transcribe(youtube_url: str):
    """
    Simple function to download a YouTube video as WAV and transcribe it
    
    Args:
        youtube_url: URL of the YouTube video
    """
    try:
        # Import the main modules
        from youtube_audio_downloader import YouTubeAudioDownloader, ParakeetTDTModel
        
        # Step 1: Download the audio
        logger.info("Step 1: Downloading audio from YouTube...")
        downloader = YouTubeAudioDownloader(output_dir="downloads")
        wav_file = downloader.download_audio(youtube_url)
        
        if not wav_file:
            logger.error("Failed to download audio")
            return
        
        logger.info(f"Audio saved to: {wav_file}")
        
        # Step 2: Setup and use the Parakeet model for transcription
        logger.info("\nStep 2: Setting up Parakeet TDT model...")
        model = ParakeetTDTModel()
        model.setup_model()
        
        # Step 3: Transcribe the audio
        logger.info("\nStep 3: Transcribing audio...")
        transcription = model.transcribe_audio(wav_file)
        
        if transcription:
            print("\n" + "="*60)
            print("TRANSCRIPTION RESULT:")
            print("="*60)
            print(transcription)
            print("="*60)
            
            # Save to text file
            txt_file = wav_file.with_suffix('.txt')
            txt_file.write_text(transcription)
            logger.info(f"\nTranscription saved to: {txt_file}")
        else:
            logger.error("Transcription failed")
            
    except ImportError:
        logger.error("Please ensure all dependencies are installed:")
        logger.error("pip install -r requirements.txt")
    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")


# Example usage
if __name__ == "__main__":
    # You can change this URL to any YouTube video
    test_url = "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
    
    if len(sys.argv) > 1:
        # Use URL from command line if provided
        test_url = sys.argv[1]
    else:
        print("Usage: python simple_example.py <youtube_url>")
        print("Example: python simple_example.py https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        sys.exit(1)
    
    simple_download_and_transcribe(test_url)
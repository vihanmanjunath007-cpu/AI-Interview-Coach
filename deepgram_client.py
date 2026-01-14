"""
Deepgram API Client
Handles speech-to-text transcription using Deepgram API
"""

import os
import requests
from pathlib import Path


class DeepgramClient:
    """Client for Deepgram speech-to-text API"""
    
    def __init__(self, api_key=None):
        """
        Initialize Deepgram client
        
        Args:
            api_key: Deepgram API key (if None, reads from environment)
        """
        self.api_key = api_key or os.getenv("DEEPGRAM_API_KEY")
        self.base_url = "https://api.deepgram.com/v1/listen"
        
        if not self.api_key:
            print("WARNING: DEEPGRAM_API_KEY not set. Transcription will fail.")
            
    def transcribe(self, audio_file):
        """
        Transcribe audio file to text
        
        Args:
            audio_file: Path to audio file (WAV format)
            
        Returns:
            str: Transcribed text, or None if failed
        """
        if not self.api_key:
            print("Error: No API key configured")
            return None
            
        try:
            # Read audio file
            with open(audio_file, 'rb') as f:
                audio_data = f.read()
                
            # Prepare request
            headers = {
                "Authorization": f"Token {self.api_key}",
                "Content-Type": "audio/wav"
            }
            
            # API parameters for best transcription quality
            params = {
                "punctuate": "true",
                "utterances": "true",
                "diarize": "false",
                "model": "nova-2",  # Latest model
                "smart_format": "true"
            }
            
            # Make API request
            response = requests.post(
                self.base_url,
                headers=headers,
                params=params,
                data=audio_data,
                timeout=60
            )
            
            response.raise_for_status()
            
            # Parse response
            result = response.json()
            
            # Extract transcript
            if "results" in result and "channels" in result["results"]:
                channels = result["results"]["channels"]
                if channels and "alternatives" in channels[0]:
                    alternatives = channels[0]["alternatives"]
                    if alternatives and "transcript" in alternatives[0]:
                        transcript = alternatives[0]["transcript"]
                        return transcript.strip()
                        
            print("Error: Unexpected response format from Deepgram")
            return None
            
        except requests.exceptions.RequestException as e:
            print(f"Error calling Deepgram API: {e}")
            return None
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return None
            
    def transcribe_with_timestamps(self, audio_file):
        """
        Transcribe with word-level timestamps
        
        Args:
            audio_file: Path to audio file
            
        Returns:
            dict: Detailed transcription with timestamps
        """
        if not self.api_key:
            return None
            
        try:
            with open(audio_file, 'rb') as f:
                audio_data = f.read()
                
            headers = {
                "Authorization": f"Token {self.api_key}",
                "Content-Type": "audio/wav"
            }
            
            params = {
                "punctuate": "true",
                "utterances": "true",
                "diarize": "false",
                "model": "nova-2",
                "smart_format": "true",
                "detect_language": "false"
            }
            
            response = requests.post(
                self.base_url,
                headers=headers,
                params=params,
                data=audio_data,
                timeout=60
            )
            
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            print(f"Error getting detailed transcription: {e}")
            return None
"""
Cloud Transcription Module
Handles transcription using OpenAI's Whisper API (cloud-based)
"""

import os
import requests
from typing import Optional, Dict


class CloudTranscriptionEngine:
    """
    Cloud-based transcription using OpenAI's Whisper API
    Much faster than local processing but requires API key and internet
    """

    def __init__(self, settings_manager):
        """
        Initialize cloud transcription engine

        Args:
            settings_manager: SettingsManager instance for API key access
        """
        self.settings_manager = settings_manager
        self.api_base_url = "https://api.openai.com/v1/audio/transcriptions"

    def get_api_key(self) -> Optional[str]:
        """
        Get OpenAI API key from settings

        Returns:
            API key string or None if not configured
        """
        api_key = self.settings_manager.get_setting("ai_openai_api_key", "")
        if not api_key or api_key.strip() == "":
            print("Error: OpenAI API key not configured")
            return None
        return api_key.strip()

    def transcribe(self, audio_file: str, language: Optional[str] = None) -> Optional[Dict]:
        """
        Transcribe audio file using OpenAI Whisper API

        Args:
            audio_file: Path to audio file
            language: Optional language code (e.g., 'en', 'es', 'fr')

        Returns:
            Transcription result dict with 'text' key, or None if failed
        """
        try:
            # Get API key
            api_key = self.get_api_key()
            if not api_key:
                return None

            # Verify file exists
            if not os.path.exists(audio_file):
                print(f"Error: Audio file not found: {audio_file}")
                return None

            # Get model from settings
            model = self.settings_manager.get_setting("whisper_cloud_model", "whisper-1")

            print(f"Transcribing with OpenAI Whisper API (model: {model})...")

            # Prepare request
            headers = {
                "Authorization": f"Bearer {api_key}"
            }

            # Prepare form data
            with open(audio_file, 'rb') as audio:
                files = {
                    'file': (os.path.basename(audio_file), audio, 'audio/wav')
                }

                data = {
                    'model': model,
                    'response_format': 'verbose_json'  # Get detailed response with segments
                }

                # Add language if specified
                if language:
                    data['language'] = language

                # Make API request
                response = requests.post(
                    self.api_base_url,
                    headers=headers,
                    files=files,
                    data=data,
                    timeout=60  # 60 second timeout
                )

            # Check response
            if response.status_code == 200:
                result = response.json()
                print("Cloud transcription completed successfully")

                # Format response to match local Whisper format
                formatted_result = {
                    'text': result.get('text', ''),
                    'language': result.get('language', language or 'unknown'),
                    'duration': result.get('duration', 0),
                }

                # Add segments if available
                if 'segments' in result:
                    formatted_result['segments'] = result['segments']

                return formatted_result

            elif response.status_code == 401:
                print("Error: Invalid API key")
                return None
            elif response.status_code == 429:
                print("Error: Rate limit exceeded. Please try again later.")
                return None
            else:
                print(f"Error: API request failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return None

        except requests.exceptions.Timeout:
            print("Error: Request timed out. Please try again.")
            return None
        except requests.exceptions.RequestException as e:
            print(f"Error: Network request failed: {e}")
            return None
        except Exception as e:
            print(f"Error during cloud transcription: {e}")
            import traceback
            traceback.print_exc()
            return None

    def is_available(self) -> bool:
        """
        Check if cloud transcription is available (API key configured)

        Returns:
            True if API key is configured, False otherwise
        """
        api_key = self.get_api_key()
        return api_key is not None and api_key != ""

    def estimate_cost(self, duration_seconds: float) -> float:
        """
        Estimate cost for transcription based on audio duration
        OpenAI Whisper API pricing: $0.006 per minute

        Args:
            duration_seconds: Audio duration in seconds

        Returns:
            Estimated cost in USD
        """
        minutes = duration_seconds / 60.0
        cost_per_minute = 0.006
        return minutes * cost_per_minute

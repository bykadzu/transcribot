"""
Speaker Diarization Module
Identifies and labels multiple speakers in audio recordings
"""

import os
import torch
import numpy as np
import warnings
from typing import List, Tuple, Dict, Optional

warnings.filterwarnings("ignore")


class SpeakerDiarization:
    """
    Handles speaker diarization using pyannote.audio
    Identifies multiple speakers and assigns labels
    """
    
    def __init__(self):
        self.pipeline = None
        self.model_loaded = False
        self.speaker_names = {}  # Map speaker IDs to custom names
        
    def load_model(self, hf_token: Optional[str] = None):
        """
        Load the pyannote speaker diarization pipeline
        Requires HuggingFace token for model access

        Args:
            hf_token: HuggingFace token (optional, will check environment if not provided)
        """
        try:
            from pyannote.audio import Pipeline

            # Check for HuggingFace token - first from parameter, then from environment
            if not hf_token:
                hf_token = os.environ.get("HUGGINGFACE_TOKEN")

            if not hf_token:
                print("Warning: HUGGINGFACE_TOKEN not found in settings or environment")
                print("Speaker diarization requires a HuggingFace token")
                print("Get one at: https://huggingface.co/settings/tokens")
                return False
            
            # Load the pipeline
            print("Loading speaker diarization model...")
            self.pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                use_auth_token=hf_token
            )
            
            # Move to GPU if available
            if torch.cuda.is_available():
                self.pipeline.to(torch.device("cuda"))
                print("Using GPU for speaker diarization")
            else:
                print("Using CPU for speaker diarization")
            
            self.model_loaded = True
            print("Speaker diarization model loaded successfully")
            return True
            
        except ImportError:
            print("Error: pyannote.audio not installed")
            print("Install with: pip install pyannote.audio")
            return False
        except Exception as e:
            print(f"Error loading speaker diarization model: {e}")
            return False
    
    def process_audio(self, audio_file: str, num_speakers: Optional[int] = None, hf_token: Optional[str] = None) -> List[Dict]:
        """
        Process audio file and identify speakers

        Args:
            audio_file: Path to audio file
            num_speakers: Optional hint for number of speakers (None for auto-detect)
            hf_token: HuggingFace token (optional, will check environment if not provided)

        Returns:
            List of speaker segments with format:
            [
                {
                    'speaker': 'SPEAKER_00',
                    'start': 0.5,
                    'end': 3.2
                },
                ...
            ]
        """
        try:
            if not self.model_loaded:
                if not self.load_model(hf_token):
                    return []
            
            if not os.path.exists(audio_file):
                print(f"Audio file not found: {audio_file}")
                return []
            
            print(f"Processing audio for speaker diarization: {audio_file}")
            
            # Run diarization
            if num_speakers:
                diarization = self.pipeline(audio_file, num_speakers=num_speakers)
            else:
                diarization = self.pipeline(audio_file)
            
            # Extract speaker segments
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segments.append({
                    'speaker': speaker,
                    'start': turn.start,
                    'end': turn.end
                })
            
            print(f"Detected {len(set(s['speaker'] for s in segments))} unique speaker(s)")
            print(f"Total segments: {len(segments)}")
            
            return segments
            
        except Exception as e:
            print(f"Error during speaker diarization: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def merge_with_transcription(
        self,
        transcription_segments: List[Dict],
        speaker_segments: List[Dict]
    ) -> List[Dict]:
        """
        Merge speaker labels with transcription segments
        
        Args:
            transcription_segments: Whisper transcription segments with 'text', 'start', 'end'
            speaker_segments: Speaker diarization segments with 'speaker', 'start', 'end'
            
        Returns:
            Merged segments with speaker labels:
            [
                {
                    'speaker': 'SPEAKER_00',
                    'text': 'Hello, how are you?',
                    'start': 0.5,
                    'end': 3.2
                },
                ...
            ]
        """
        try:
            if not transcription_segments or not speaker_segments:
                return transcription_segments
            
            merged = []
            
            for trans_seg in transcription_segments:
                trans_start = trans_seg.get('start', 0)
                trans_end = trans_seg.get('end', 0)
                trans_mid = (trans_start + trans_end) / 2
                
                # Find the speaker segment that overlaps most with this transcription
                best_speaker = None
                best_overlap = 0
                
                for spk_seg in speaker_segments:
                    spk_start = spk_seg['start']
                    spk_end = spk_seg['end']
                    
                    # Calculate overlap
                    overlap_start = max(trans_start, spk_start)
                    overlap_end = min(trans_end, spk_end)
                    overlap = max(0, overlap_end - overlap_start)
                    
                    if overlap > best_overlap:
                        best_overlap = overlap
                        best_speaker = spk_seg['speaker']
                    
                    # Also check if midpoint falls within speaker segment
                    if spk_start <= trans_mid <= spk_end:
                        best_speaker = spk_seg['speaker']
                        break
                
                # Create merged segment
                merged_seg = trans_seg.copy()
                merged_seg['speaker'] = best_speaker if best_speaker else 'UNKNOWN'
                merged.append(merged_seg)
            
            return merged
            
        except Exception as e:
            print(f"Error merging speaker labels with transcription: {e}")
            return transcription_segments
    
    def format_transcript_with_speakers(
        self,
        segments: List[Dict],
        include_timestamps: bool = False
    ) -> str:
        """
        Format transcription segments with speaker labels
        
        Args:
            segments: Merged segments with speaker labels
            include_timestamps: Whether to include timestamps
            
        Returns:
            Formatted transcript string
        """
        try:
            if not segments:
                return ""
            
            lines = []
            current_speaker = None
            current_text = []
            
            for seg in segments:
                # Get speaker ID and apply custom name if available
                speaker_id = seg.get('speaker', 'UNKNOWN')
                speaker = self.speaker_names.get(speaker_id, speaker_id)
                text = seg.get('text', '').strip()
                
                if not text:
                    continue
                
                # If speaker changed, output previous speaker's text
                if current_speaker and speaker != current_speaker:
                    speaker_line = f"{current_speaker}: {' '.join(current_text)}"
                    lines.append(speaker_line)
                    current_text = []
                
                current_speaker = speaker
                
                # Add timestamp if requested
                if include_timestamps:
                    start = seg.get('start', 0)
                    timestamp = self._format_timestamp(start)
                    current_text.append(f"[{timestamp}] {text}")
                else:
                    current_text.append(text)
            
            # Add final speaker's text
            if current_speaker and current_text:
                speaker_line = f"{current_speaker}: {' '.join(current_text)}"
                lines.append(speaker_line)
            
            return "\n\n".join(lines)
            
        except Exception as e:
            print(f"Error formatting transcript with speakers: {e}")
            return ""
    
    def _format_timestamp(self, seconds: float) -> str:
        """Format seconds as HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def set_speaker_name(self, speaker_id: str, name: str):
        """
        Set a custom name for a speaker
        
        Args:
            speaker_id: Original speaker ID (e.g., 'SPEAKER_00')
            name: Custom name (e.g., 'John', 'Interviewer')
        """
        self.speaker_names[speaker_id] = name
        print(f"Set speaker name: {speaker_id} -> {name}")
    
    def get_speaker_names(self) -> Dict[str, str]:
        """Get all custom speaker names"""
        return self.speaker_names.copy()
    
    def clear_speaker_names(self):
        """Clear all custom speaker names"""
        self.speaker_names.clear()
    
    def get_unique_speakers(self, segments: List[Dict]) -> List[str]:
        """
        Get list of unique speakers from segments
        
        Args:
            segments: Speaker segments
            
        Returns:
            List of unique speaker IDs
        """
        if not segments:
            return []
        
        speakers = set()
        for seg in segments:
            speaker = seg.get('speaker')
            if speaker:
                speakers.add(speaker)
        
        return sorted(list(speakers))

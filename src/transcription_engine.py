"""
Transcription Engine Module
Handles transcription using OpenAI Whisper (local or cloud)
"""

import whisper
import os
import warnings
import numpy as np
import soundfile as sf
import threading
import time
import re
from vad_processor import VADProcessor
from dictionary_manager import DictionaryManager
from speaker_diarization import SpeakerDiarization
from cloud_transcription import CloudTranscriptionEngine

# Suppress warnings
warnings.filterwarnings("ignore")


class TranscriptionEngine:
    def __init__(self, settings_manager, dictionary_manager=None):
        self.settings_manager = settings_manager
        self.model = None
        self.model_name = None
        self.streaming_active = False
        self.streaming_thread = None
        self.vad_processor = None
        self.dictionary_manager = dictionary_manager if dictionary_manager else DictionaryManager()
        self.speaker_diarization = SpeakerDiarization()
        self.cloud_engine = CloudTranscriptionEngine(settings_manager)  # Cloud transcription support
        self.load_model()
    
    def load_model(self):
        """Load Whisper model"""
        try:
            model_name = self.settings_manager.get_setting("model", "base")
            
            # Only reload if model changed
            if self.model is None or self.model_name != model_name:
                print(f"Loading Whisper model: {model_name}")
                self.model = whisper.load_model(model_name)
                self.model_name = model_name
                print(f"Model {model_name} loaded successfully")
            
            return True
            
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            return False
    
    def get_language_code(self, language_name):
        """Convert language name to Whisper language code"""
        language_map = {
            "English": "en",
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Italian": "it",
            "Portuguese": "pt",
            "Chinese": "zh",
            "Japanese": "ja",
            "Auto-detect": None
        }
        
        return language_map.get(language_name, None)
    
    def transcribe(self, audio_file, use_vad=False, extract_word_timestamps=False, use_diarization=False, num_speakers=None, hf_token=None):
        """
        Transcribe audio file using either local Whisper or cloud API

        Args:
            audio_file: Path to audio file
            use_vad: If True, use VAD to segment audio before transcription (local only)
            extract_word_timestamps: If True, extract word-level timestamps and confidence
            use_diarization: If True, identify and label different speakers (local only)
            num_speakers: Optional hint for number of speakers (None for auto-detect)
            hf_token: HuggingFace token for speaker diarization (optional)
        """
        try:
            if not os.path.exists(audio_file):
                print(f"Audio file not found: {audio_file}")
                return None

            # Get language setting
            language_name = self.settings_manager.get_setting("language", "English")
            language_code = self.get_language_code(language_name)

            # Check transcription mode (local or cloud)
            whisper_mode = self.settings_manager.get_setting("whisper_mode", "local")

            # Use cloud transcription if enabled and available
            if whisper_mode == "cloud" and self.cloud_engine.is_available():
                print(f"Using cloud transcription (OpenAI Whisper API)")
                print(f"Language: {language_name} ({language_code})")

                result = self.cloud_engine.transcribe(audio_file, language_code)

                if result is None:
                    print("Cloud transcription failed, falling back to local...")
                    whisper_mode = "local"  # Fall back to local
                else:
                    # Apply dictionary post-processing
                    if result and 'text' in result:
                        result['text'] = self._apply_dictionary(result['text'])

                    # Clean up temporary audio file
                    try:
                        os.remove(audio_file)
                    except:
                        pass

                    return result

            # Use local transcription (default or fallback)
            if whisper_mode == "local" or not self.cloud_engine.is_available():
                # Ensure model is loaded
                if self.model is None:
                    self.load_model()

                if self.model is None:
                    print("Failed to load Whisper model")
                    return None

                print(f"Using local transcription")
                print(f"Transcribing audio file: {audio_file}")
                print(f"Language: {language_name} ({language_code})")

            # Use VAD if enabled
            if use_vad:
                result = self._transcribe_with_vad(audio_file, language_code, extract_word_timestamps)
            else:
                # Standard transcription
                if language_code:
                    result = self.model.transcribe(
                        audio_file,
                        language=language_code,
                        fp16=False,  # Use FP32 for better CPU compatibility
                        word_timestamps=extract_word_timestamps  # Extract word-level data
                    )
                else:
                    # Auto-detect language
                    result = self.model.transcribe(
                        audio_file,
                        fp16=False,
                        word_timestamps=extract_word_timestamps
                    )

            print("Transcription completed")

            # Extract word-level confidence if requested
            if extract_word_timestamps and result and 'segments' in result:
                result['words'] = self._extract_word_confidence(result)

            # Apply speaker diarization if requested
            if use_diarization and result and 'segments' in result:
                print("Applying speaker diarization...")
                speaker_segments = self.speaker_diarization.process_audio(audio_file, num_speakers, hf_token)
                
                if speaker_segments:
                    # Merge speaker labels with transcription
                    result['segments'] = self.speaker_diarization.merge_with_transcription(
                        result['segments'],
                        speaker_segments
                    )
                    
                    # Store speaker segments for reference
                    result['speaker_segments'] = speaker_segments
                    
                    # Get unique speakers
                    result['speakers'] = self.speaker_diarization.get_unique_speakers(speaker_segments)
                    
                    # Format text with speaker labels
                    include_timestamps = self.settings_manager.get_setting("include_timestamps", False)
                    result['text_with_speakers'] = self.speaker_diarization.format_transcript_with_speakers(
                        result['segments'],
                        include_timestamps
                    )
                    
                    print(f"Identified {len(result['speakers'])} speaker(s)")

            # Apply dictionary post-processing
            if result and 'text' in result:
                result['text'] = self._apply_dictionary(result['text'])

                # Also apply to segments if present
                if 'segments' in result:
                    for segment in result['segments']:
                        if 'text' in segment:
                            segment['text'] = self._apply_dictionary(segment['text'])

            # Clean up temporary audio file
            try:
                os.remove(audio_file)
            except:
                pass

            return result

        except Exception as e:
            print(f"Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _transcribe_with_vad(self, audio_file, language_code, extract_word_timestamps=False):
        """
        Transcribe audio file using VAD segmentation
        Segments audio by speech pauses for better accuracy
        """
        try:
            # Load audio file
            import soundfile as sf
            audio_data, sample_rate = sf.read(audio_file)
            
            # Initialize VAD processor
            vad = VADProcessor(sample_rate=sample_rate)
            
            # Detect speech segments
            segments = vad.process_audio(audio_data)
            
            if not segments:
                print("VAD: No speech detected in audio")
                return {"text": "", "segments": []}
            
            print(f"VAD: Detected {len(segments)} speech segment(s)")
            
            # Transcribe each segment
            all_text = []
            all_segments = []
            
            for i, (start, end) in enumerate(segments):
                segment_audio = audio_data[start:end]
                
                # Save segment to temp file
                temp_segment_file = audio_file.replace(".wav", f"_seg{i}.wav")
                sf.write(temp_segment_file, segment_audio, sample_rate)
                
                # Transcribe segment
                if language_code:
                    result = self.model.transcribe(
                        temp_segment_file,
                        language=language_code,
                        fp16=False,
                        verbose=False,
                        word_timestamps=extract_word_timestamps
                    )
                else:
                    result = self.model.transcribe(
                        temp_segment_file,
                        fp16=False,
                        verbose=False,
                        word_timestamps=extract_word_timestamps
                    )
                
                if result and 'text' in result:
                    all_text.append(result['text'].strip())
                    if 'segments' in result:
                        all_segments.extend(result['segments'])
                
                # Clean up segment file
                try:
                    os.remove(temp_segment_file)
                except:
                    pass
            
            # Combine results
            combined_text = " ".join(all_text)
            
            # Apply dictionary to combined text
            combined_text = self._apply_dictionary(combined_text)
            
            return {
                "text": combined_text,
                "segments": all_segments,
                "language": language_code
            }
            
        except Exception as e:
            print(f"VAD transcription error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _extract_word_confidence(self, result):
        """
        Extract word-level confidence data from transcription result

        Args:
            result: Whisper transcription result with segments

        Returns:
            List of dictionaries containing word, confidence, start, end times
        """
        words_data = []

        try:
            if 'segments' not in result:
                return words_data

            for segment in result['segments']:
                # Check if segment has word-level data
                if 'words' in segment:
                    for word_info in segment['words']:
                        # Extract word data
                        word = word_info.get('word', '').strip()
                        confidence = word_info.get('probability', 0.0)
                        start = word_info.get('start', 0.0)
                        end = word_info.get('end', 0.0)

                        if word:
                            words_data.append({
                                'word': word,
                                'confidence': confidence,
                                'start': start,
                                'end': end
                            })
                else:
                    # Fallback: use segment-level confidence
                    # Split segment text into words and assign average confidence
                    segment_text = segment.get('text', '').strip()
                    segment_confidence = segment.get('avg_logprob', 0.0)

                    # Convert log probability to probability (approximate)
                    # Whisper uses log probabilities, convert to 0-1 range
                    confidence = self._logprob_to_confidence(segment_confidence)

                    if segment_text:
                        # Split into words
                        words = segment_text.split()
                        segment_duration = segment.get('end', 0) - segment.get('start', 0)
                        word_duration = segment_duration / max(len(words), 1)

                        for i, word in enumerate(words):
                            word_start = segment.get('start', 0) + (i * word_duration)
                            word_end = word_start + word_duration

                            words_data.append({
                                'word': word,
                                'confidence': confidence,
                                'start': word_start,
                                'end': word_end,
                                'estimated': True  # Mark as estimated timing
                            })

        except Exception as e:
            print(f"Error extracting word confidence: {e}")

        return words_data

    def _logprob_to_confidence(self, logprob):
        """
        Convert log probability to confidence score (0-1)

        Args:
            logprob: Log probability from Whisper

        Returns:
            Confidence score between 0 and 1
        """
        import math

        try:
            # Whisper uses natural log probabilities
            # Convert to probability: e^logprob
            prob = math.exp(logprob)

            # Clamp to [0, 1] range
            confidence = max(0.0, min(1.0, prob))

            return confidence

        except (ValueError, OverflowError):
            # If conversion fails, return neutral confidence
            return 0.5

    def start_streaming_transcription(self, audio_recorder, update_callback):
        """
        Start streaming transcription that processes audio chunks in real-time
        
        Args:
            audio_recorder: AudioRecorder instance to get audio data from
            update_callback: Function to call with partial transcription results
        """
        self.streaming_active = True
        self.streaming_thread = threading.Thread(
            target=self._streaming_worker,
            args=(audio_recorder, update_callback),
            daemon=True
        )
        self.streaming_thread.start()
    
    def stop_streaming_transcription(self):
        """Stop streaming transcription"""
        self.streaming_active = False
        if self.streaming_thread:
            self.streaming_thread.join(timeout=2.0)
    
    def _apply_dictionary(self, text):
        """
        Apply custom dictionary replacements to transcribed text
        
        Args:
            text: Original transcribed text
            
        Returns:
            Text with dictionary replacements applied
        """
        if not text:
            return text
        
        # Get all dictionary entries
        entries = self.dictionary_manager.get_entries()
        
        if not entries:
            return text
        
        # Apply each dictionary entry
        modified_text = text
        
        for entry in entries:
            word = entry.get('word', '')
            replacement = entry.get('replacement', word)
            case_sensitive = entry.get('case_sensitive', False)
            
            if not word or word == replacement:
                continue
            
            try:
                # Check if word contains only alphanumeric characters
                # If it contains special characters, use simpler matching
                is_alphanumeric = word.replace(' ', '').replace('-', '').replace('_', '').isalnum()
                
                if is_alphanumeric:
                    # Use word boundary matching for alphanumeric words
                    if case_sensitive:
                        pattern = r'\b' + re.escape(word) + r'\b'
                        flags = 0
                    else:
                        pattern = r'\b' + re.escape(word) + r'\b'
                        flags = re.IGNORECASE
                else:
                    # For words with special characters, use lookahead/lookbehind
                    # to ensure we're matching whole "words" (surrounded by whitespace or punctuation)
                    if case_sensitive:
                        pattern = r'(?<![^\s])' + re.escape(word) + r'(?![^\s])'
                        flags = 0
                    else:
                        pattern = r'(?<![^\s])' + re.escape(word) + r'(?![^\s])'
                        flags = re.IGNORECASE
                
                # Check if pattern matches before replacement
                if re.search(pattern, modified_text, flags=flags):
                    # Perform replacement
                    modified_text = re.sub(pattern, replacement, modified_text, flags=flags)
                    
                    # Increment usage count for this entry
                    self.dictionary_manager.increment_usage(entry['id'])
                    
                    print(f"Dictionary: Replaced '{word}' with '{replacement}'")
            
            except Exception as e:
                print(f"Error applying dictionary entry '{word}': {e}")
                continue
        
        return modified_text
    
    def reload_dictionary(self):
        """
        Reload dictionary from disk
        Useful when dictionary is updated externally
        """
        self.dictionary_manager.load_dictionary()
        print("Dictionary reloaded")
    
    def set_speaker_name(self, speaker_id, name):
        """Set custom name for a speaker"""
        self.speaker_diarization.set_speaker_name(speaker_id, name)
    
    def get_speaker_names(self):
        """Get all custom speaker names"""
        return self.speaker_diarization.get_speaker_names()
    
    def clear_speaker_names(self):
        """Clear all custom speaker names"""
        self.speaker_diarization.clear_speaker_names()
    
    def _streaming_worker(self, audio_recorder, update_callback):
        """
        Worker thread for streaming transcription
        Processes audio in chunks and provides progressive updates
        Uses VAD to detect speech and segment audio intelligently
        """
        try:
            # Ensure model is loaded
            if self.model is None:
                self.load_model()
            
            if self.model is None:
                print("Failed to load Whisper model for streaming")
                return
            
            # Get language setting
            language_name = self.settings_manager.get_setting("language", "English")
            language_code = self.get_language_code(language_name)
            
            # Initialize VAD processor
            sample_rate = self.settings_manager.get_setting("sample_rate", 16000)
            self.vad_processor = VADProcessor(sample_rate=sample_rate)
            
            print("Starting streaming transcription with VAD...")

            chunk_duration = 5.0  # Process every 5 seconds of audio (performance optimized)
            chunk_samples = int(chunk_duration * sample_rate)
            last_processed_samples = 0
            accumulated_text = ""
            
            while self.streaming_active:
                # Get current audio buffer
                audio_data = audio_recorder.get_audio_buffer()
                
                if audio_data is None or len(audio_data) == 0:
                    time.sleep(0.5)
                    continue
                
                # Check if we have enough new samples to process
                current_samples = len(audio_data)
                
                if current_samples - last_processed_samples >= chunk_samples:
                    # Extract the new chunk
                    chunk = audio_data[last_processed_samples:]
                    
                    # Use VAD to check if chunk contains speech
                    if not self.vad_processor.is_speaking(chunk):
                        print("VAD: No speech detected in chunk, skipping...")
                        last_processed_samples = current_samples
                        time.sleep(0.5)
                        continue
                    
                    # Save chunk to temporary file
                    temp_chunk_file = os.path.join(
                        os.path.dirname(__file__),
                        "..",
                        "data",
                        f"temp_chunk_{int(time.time() * 1000)}.wav"
                    )
                    
                    try:
                        # Ensure data directory exists
                        os.makedirs(os.path.dirname(temp_chunk_file), exist_ok=True)
                        
                        # Convert float32 to int16 for WAV
                        chunk_int16 = np.int16(chunk * 32767)
                        
                        # Save as WAV file
                        sf.write(temp_chunk_file, chunk_int16, sample_rate)
                        
                        # Transcribe the chunk
                        if language_code:
                            result = self.model.transcribe(
                                temp_chunk_file,
                                language=language_code,
                                fp16=False,
                                verbose=False
                            )
                        else:
                            result = self.model.transcribe(
                                temp_chunk_file,
                                fp16=False,
                                verbose=False
                            )
                        
                        # Extract text from result
                        if result and 'text' in result:
                            chunk_text = result['text'].strip()
                            
                            # Apply dictionary to chunk
                            chunk_text = self._apply_dictionary(chunk_text)
                            
                            if chunk_text:
                                # Add to accumulated text
                                if accumulated_text:
                                    accumulated_text += " " + chunk_text
                                else:
                                    accumulated_text = chunk_text
                                
                                # Call update callback with partial result
                                update_callback(accumulated_text, False)
                                
                                print(f"Streaming update: {chunk_text}")
                        
                        # Clean up temp file
                        try:
                            os.remove(temp_chunk_file)
                        except:
                            pass
                        
                        # Update last processed position
                        last_processed_samples = current_samples
                        
                    except Exception as e:
                        print(f"Error processing chunk: {e}")
                        # Clean up on error
                        try:
                            if os.path.exists(temp_chunk_file):
                                os.remove(temp_chunk_file)
                        except:
                            pass
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.5)
            
            # Final callback to indicate streaming is complete
            if accumulated_text:
                update_callback(accumulated_text, True)
            
            print("Streaming transcription stopped")
            
        except Exception as e:
            print(f"Streaming transcription error: {e}")
            import traceback
            traceback.print_exc()

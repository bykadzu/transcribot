"""
Audio Recorder Module
Handles audio recording using sounddevice
"""

import sounddevice as sd
import numpy as np
import wave
import os
from datetime import datetime
import tempfile


class AudioRecorder:
    def __init__(self, settings_manager):
        self.settings_manager = settings_manager
        self.recording = False
        self.audio_data = []
        self.stream = None
        self.temp_dir = tempfile.gettempdir()
        self.visualization_callback = None  # Callback for real-time visualization
        
    def get_input_devices(self):
        """Get list of available input devices"""
        try:
            devices = sd.query_devices()
            input_devices = []
            
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    input_devices.append({
                        'id': i,
                        'name': device['name'],
                        'channels': device['max_input_channels'],
                        'sample_rate': device['default_samplerate']
                    })
            
            return input_devices
        except Exception as e:
            print(f"Error getting audio devices: {e}")
            return []
    
    def get_device_id(self):
        """Get the device ID for selected device"""
        device_name = self.settings_manager.get_setting("audio_device", "Default")
        
        if device_name == "Default":
            return None
        
        devices = self.get_input_devices()
        for device in devices:
            if device['name'] == device_name:
                return device['id']
        
        return None
    
    def audio_callback(self, indata, frames, time, status):
        """Callback for audio stream"""
        if status:
            print(f"Audio callback status: {status}")

        if self.recording:
            self.audio_data.append(indata.copy())

            # Call visualization callback if set (for real-time waveform)
            if self.visualization_callback:
                try:
                    self.visualization_callback(indata.copy())
                except Exception as e:
                    print(f"Error in visualization callback: {e}")
    
    def start_recording(self):
        """Start recording audio"""
        try:
            self.recording = True
            self.audio_data = []
            
            # Get settings
            sample_rate = self.settings_manager.get_setting("sample_rate", 16000)
            device_id = self.get_device_id()
            
            # Start audio stream
            self.stream = sd.InputStream(
                samplerate=sample_rate,
                channels=1,
                dtype='float32',
                callback=self.audio_callback,
                device=device_id
            )
            self.stream.start()
            
            print(f"Recording started (device: {device_id}, sample_rate: {sample_rate})")
            return True
            
        except Exception as e:
            print(f"Error starting recording: {e}")
            self.recording = False
            return False
    
    def stop_recording(self):
        """Stop recording and save to file"""
        try:
            self.recording = False
            
            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None
            
            if not self.audio_data:
                print("No audio data recorded")
                return None
            
            # Concatenate audio data
            audio_array = np.concatenate(self.audio_data, axis=0)
            
            # Get sample rate
            sample_rate = self.settings_manager.get_setting("sample_rate", 16000)
            
            # Generate temporary filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.temp_dir, f"recording_{timestamp}.wav")
            
            # Save to WAV file
            # Convert float32 to int16
            audio_int16 = np.int16(audio_array * 32767)
            
            with wave.open(filename, 'w') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 2 bytes for int16
                wf.setframerate(sample_rate)
                wf.writeframes(audio_int16.tobytes())
            
            print(f"Recording saved to: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error stopping recording: {e}")
            return None
    
    def get_audio_buffer(self):
        """
        Get the current audio buffer for streaming transcription
        Returns concatenated audio data as numpy array
        """
        try:
            if not self.audio_data:
                return None
            
            # Concatenate all audio chunks
            audio_array = np.concatenate(self.audio_data, axis=0)
            return audio_array.flatten()
            
        except Exception as e:
            print(f"Error getting audio buffer: {e}")
            return None
    
    def cleanup(self):
        """Cleanup resources"""
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except:
                pass

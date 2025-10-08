import numpy as np

class VADProcessor:
    def __init__(self, sample_rate=16000, frame_duration_ms=30):
        self.sample_rate = sample_rate
        self.frame_duration_ms = frame_duration_ms
        self.frame_size = int(sample_rate * frame_duration_ms / 1000)
        self.energy_threshold = 0.01
        self.speech_pad_ms = 300
        self.min_speech_duration_ms = 250
        self.min_silence_duration_ms = 500
        self.speech_pad_frames = int(self.speech_pad_ms / frame_duration_ms)
        self.min_speech_frames = int(self.min_speech_duration_ms / frame_duration_ms)
        self.min_silence_frames = int(self.min_silence_duration_ms / frame_duration_ms)
    
    def calculate_energy(self, frame):
        return np.sqrt(np.mean(frame ** 2))
    
    def is_speech(self, frame):
        energy = self.calculate_energy(frame)
        return energy > self.energy_threshold

    def process_audio(self, audio_data):
        if audio_data is None or len(audio_data) == 0:
            return []
        if len(audio_data.shape) > 1:
            audio_data = audio_data.flatten()
        num_frames = len(audio_data) // self.frame_size
        frames = []
        for i in range(num_frames):
            start = i * self.frame_size
            end = start + self.frame_size
            frame = audio_data[start:end]
            frames.append(frame)
        speech_frames = [self.is_speech(frame) for frame in frames]
        segments = []
        in_speech = False
        speech_start = 0
        silence_counter = 0
        for i, is_speech_frame in enumerate(speech_frames):
            if is_speech_frame:
                if not in_speech:
                    speech_start = max(0, i - self.speech_pad_frames)
                    in_speech = True
                silence_counter = 0
            else:
                if in_speech:
                    silence_counter += 1
                    if silence_counter >= self.min_silence_frames:
                        speech_end = min(num_frames, i - silence_counter + self.speech_pad_frames)
                        if speech_end - speech_start >= self.min_speech_frames:
                            start_sample = speech_start * self.frame_size
                            end_sample = speech_end * self.frame_size
                            segments.append((start_sample, end_sample))
                        in_speech = False
                        silence_counter = 0
        if in_speech:
            speech_end = num_frames
            if speech_end - speech_start >= self.min_speech_frames:
                start_sample = speech_start * self.frame_size
                end_sample = speech_end * self.frame_size
                segments.append((start_sample, end_sample))
        return segments

    def extract_segments(self, audio_data, segments):
        extracted = []
        for start, end in segments:
            segment = audio_data[start:end]
            extracted.append(segment)
        return extracted
    
    def set_sensitivity(self, sensitivity):
        sensitivity_map = {0: 0.05, 1: 0.02, 2: 0.01, 3: 0.005}
        self.energy_threshold = sensitivity_map.get(sensitivity, 0.01)
    
    def is_speaking(self, audio_data):
        if audio_data is None or len(audio_data) == 0:
            return False
        energy = self.calculate_energy(audio_data)
        return energy > self.energy_threshold

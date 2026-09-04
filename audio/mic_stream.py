"""
Microphone Stream Listener for AI Voice Controlled Smart Whiteboard.
Continuously captures live audio from default microphone input,
implements a circular pre-speech ring buffer (0.8s) to prevent initial word loss,
performs Voice Activity Detection (VAD) buffer accumulation,
filters low-volume noise segments (peak < 0.05), enforces a post-speech cooldown (1.5s),
resets audio buffers cleanly between phrases, and feeds complete speech audio frames to Whisper STT.
"""

import sys
import time
from datetime import datetime
from collections import deque
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal

class MicrophoneStream(QThread):
    """
    Thread that streams real-time audio from microphone input.
    Features ring pre-buffering, peak-volume noise filtering, clean buffer resets, and post-speech cooldown.
    """
    audio_chunk_ready = pyqtSignal(bytes, int) # (pcm_bytes, sample_rate)
    volume_level_changed = pyqtSignal(float) # 0.0 to 1.0 for mic level meter
    mic_status_changed = pyqtSignal(bool, str) # (is_listening, status_text)

    def __init__(self, sample_rate: int = 16000, chunk_duration: float = 2.5, parent=None):
        super().__init__(parent)
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration
        self.is_active = False
        self.is_muted = False
        self.has_hardware_mic = False

    def toggle_mic(self) -> bool:
        self.is_muted = not self.is_muted
        if self.is_muted:
            self.mic_status_changed.emit(False, "Microphone Muted")
            print("[MIC] Microphone muted by user")
        else:
            self.mic_status_changed.emit(True, "Listening...")
            print("[MIC] Microphone unmuted by user")
        return not self.is_muted

    def run(self):
        self.is_active = True
        self.mic_status_changed.emit(True, "Initializing Audio Device...")

        # VAD & Filtering Parameters
        NOISE_THRESHOLD = 0.03     # Sensitivity threshold for speech onset
        SILENCE_PAUSE_SEC = 1.0    # Silence duration to mark end of phrase
        MAX_SPEECH_SEC = 10.0      # Max phrase length before flushing
        MIN_SPEECH_SEC = 1.2       # Ignore short audio clicks < 1.2s
        PEAK_VOL_THRESHOLD = 0.05  # Minimum required peak volume for valid speech segment
        COOLDOWN_SEC = 1.5         # Cooldown period after valid speech before next recording
        
        # Pre-speech buffer capacity: 0.8s of audio at 16000Hz (1024 samples/frame ~= 13 frames)
        PRE_BUFF_FRAMES = 13
        pre_speech_ring_buffer = deque(maxlen=PRE_BUFF_FRAMES)

        print(f"[MIC] Audio parameters: sample_rate={self.sample_rate}Hz, channels=1 (mono), format=int16 (16-bit PCM)")
        print(f"[MIC] VAD thresholds: NOISE_THRESHOLD={NOISE_THRESHOLD}, MIN_SPEECH_SEC={MIN_SPEECH_SEC}s, SILENCE_PAUSE_SEC={SILENCE_PAUSE_SEC}s, PEAK_VOL_THRESHOLD={PEAK_VOL_THRESHOLD}")

        # 1. Try PyAudio Stream
        try:
            import pyaudio
            pa = pyaudio.PyAudio()
            
            default_input = pa.get_default_input_device_info()
            dev_name = default_input.get('name', 'Default Mic')
            print(f"[MIC] PyAudio detected default input device: {dev_name}")
            
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=1024
            )
            self.has_hardware_mic = True
            self.mic_status_changed.emit(True, "Microphone Active (PyAudio)")
            print("[MIC] PyAudio audio stream opened successfully.")

            speech_frames = []
            silence_start_time = None
            speech_start_time = None
            cooldown_until_time = 0.0
            peak_volume = 0.0
            is_speaking = False

            while self.is_active:
                if not self.is_muted:
                    try:
                        data = stream.read(1024, exception_on_overflow=False)
                    except Exception as re:
                        print(f"[MIC] PyAudio read error: {re}")
                        continue

                    # Always append incoming audio frame to circular pre-speech ring buffer
                    pre_speech_ring_buffer.append(data)

                    # Compute RMS Volume
                    audio_samples = np.frombuffer(data, dtype=np.int16)
                    volume = float(np.sqrt(np.mean(audio_samples.astype(float)**2))) / 32768.0 * 5.0
                    self.volume_level_changed.emit(min(1.0, volume))

                    now = time.time()

                    # Enforce post-speech cooldown
                    if now < cooldown_until_time:
                        continue

                    if volume > NOISE_THRESHOLD:
                        if not is_speaking:
                            is_speaking = True
                            speech_start_time = now
                            peak_volume = volume
                            start_ts_str = datetime.fromtimestamp(now).strftime('%H:%M:%S.%f')[:-3]
                            
                            # Prepend the pre-speech ring buffer so initial word starts aren't lost
                            speech_frames = list(pre_speech_ring_buffer)
                            pre_buff_duration = len(speech_frames) * 1024 / self.sample_rate
                            print(f"[MIC] Speech start timestamp: {start_ts_str} (pre-speech buffer: {pre_buff_duration:.2f}s included)")
                        else:
                            peak_volume = max(peak_volume, volume)

                        speech_frames.append(data)
                        silence_start_time = None
                    else:
                        if is_speaking:
                            speech_frames.append(data)
                            peak_volume = max(peak_volume, volume)

                            if silence_start_time is None:
                                silence_start_time = now
                            
                            speech_duration = len(speech_frames) * 1024 / self.sample_rate
                            silence_duration = now - silence_start_time

                            if silence_duration >= SILENCE_PAUSE_SEC or speech_duration >= MAX_SPEECH_SEC:
                                is_speaking = False
                                end_ts_str = datetime.fromtimestamp(now).strftime('%H:%M:%S.%f')[:-3]
                                print(f"[MIC] Speech end timestamp: {end_ts_str} (duration: {speech_duration:.2f}s, peak_vol: {peak_volume:.3f})")
                                silence_start_time = None

                                # Filter 1: Check minimum peak volume threshold
                                if peak_volume < PEAK_VOL_THRESHOLD:
                                    print(f"[MIC] Ignored low-confidence audio segment (peak_vol: {peak_volume:.3f} < {PEAK_VOL_THRESHOLD})")
                                # Filter 2: Check minimum speech duration
                                elif speech_duration < MIN_SPEECH_SEC:
                                    print(f"[MIC] Discarded short audio segment (duration: {speech_duration:.2f}s < {MIN_SPEECH_SEC}s)")
                                else:
                                    pcm_bytes = b"".join(speech_frames)
                                    print(f"[MIC] Accepted audio segment: duration={speech_duration:.2f}s, peak_vol={peak_volume:.3f}, bytes={len(pcm_bytes)}")
                                    self.audio_chunk_ready.emit(pcm_bytes, self.sample_rate)
                                    cooldown_until_time = now + COOLDOWN_SEC
                                    print(f"[MIC] Cooldown active for {COOLDOWN_SEC}s to prevent phantom re-recordings.")

                                speech_frames = []
                                pre_speech_ring_buffer.clear()
                                peak_volume = 0.0
                else:
                    self.msleep(10)

            stream.stop_stream()
            stream.close()
            pa.terminate()
            return
        except Exception as e:
            print(f"[MIC] PyAudio stream note: {e}")

        # 2. Try Sounddevice fallback
        try:
            import sounddevice as sd
            print("[MIC] Attempting Sounddevice input stream...")

            speech_frames = []
            silence_start_time = [None]
            speech_start_time = [None]
            cooldown_until_time = [0.0]
            peak_volume = [0.0]
            is_speaking = [False]

            def callback(indata, frames, time_info, status):
                if not self.is_active or self.is_muted:
                    return
                
                now = time.time()
                if now < cooldown_until_time[0]:
                    return

                clipped_indata = np.clip(indata, -1.0, 1.0)
                pcm_16bit = (clipped_indata * 32767).astype(np.int16).tobytes()
                
                pre_speech_ring_buffer.append(pcm_16bit)

                volume = float(np.sqrt(np.mean(indata**2))) * 5.0
                self.volume_level_changed.emit(min(1.0, volume))

                if volume > NOISE_THRESHOLD:
                    if not is_speaking[0]:
                        is_speaking[0] = True
                        speech_start_time[0] = now
                        peak_volume[0] = volume
                        start_ts_str = datetime.fromtimestamp(now).strftime('%H:%M:%S.%f')[:-3]
                        
                        speech_frames.clear()
                        speech_frames.extend(list(pre_speech_ring_buffer))
                        pre_buff_duration = len(speech_frames) * frames / self.sample_rate
                        print(f"[MIC] Speech start timestamp (sounddevice): {start_ts_str} (pre-speech buffer: {pre_buff_duration:.2f}s included)")
                    else:
                        peak_volume[0] = max(peak_volume[0], volume)

                    speech_frames.append(pcm_16bit)
                    silence_start_time[0] = None
                else:
                    if is_speaking[0]:
                        speech_frames.append(pcm_16bit)
                        peak_volume[0] = max(peak_volume[0], volume)

                        if silence_start_time[0] is None:
                            silence_start_time[0] = now
                        
                        speech_duration = len(speech_frames) * frames / self.sample_rate
                        silence_duration = now - silence_start_time[0]

                        if silence_duration >= SILENCE_PAUSE_SEC or speech_duration >= MAX_SPEECH_SEC:
                            is_speaking[0] = False
                            end_ts_str = datetime.fromtimestamp(now).strftime('%H:%M:%S.%f')[:-3]
                            print(f"[MIC] Speech end timestamp: {end_ts_str} (duration: {speech_duration:.2f}s, peak_vol: {peak_volume[0]:.3f})")
                            silence_start_time[0] = None

                            if peak_volume[0] < PEAK_VOL_THRESHOLD:
                                print(f"[MIC] Ignored low-confidence audio segment (peak_vol: {peak_volume[0]:.3f} < {PEAK_VOL_THRESHOLD})")
                            elif speech_duration < MIN_SPEECH_SEC:
                                print(f"[MIC] Discarded short audio segment (duration: {speech_duration:.2f}s < {MIN_SPEECH_SEC}s)")
                            else:
                                pcm_bytes = b"".join(speech_frames)
                                print(f"[MIC] Accepted audio segment: duration={speech_duration:.2f}s, peak_vol={peak_volume[0]:.3f}, bytes={len(pcm_bytes)}")
                                self.audio_chunk_ready.emit(pcm_bytes, self.sample_rate)
                                cooldown_until_time[0] = now + COOLDOWN_SEC
                                print(f"[MIC] Cooldown active for {COOLDOWN_SEC}s to prevent phantom re-recordings.")

                            speech_frames.clear()
                            pre_speech_ring_buffer.clear()
                            peak_volume[0] = 0.0

            with sd.InputStream(samplerate=self.sample_rate, channels=1, callback=callback):
                self.has_hardware_mic = True
                self.mic_status_changed.emit(True, "Microphone Active (Sounddevice)")
                print("[MIC] Sounddevice stream active.")
                while self.is_active:
                    self.msleep(100)
            return
        except Exception as e:
            print(f"[MIC] Sounddevice stream note: {e}")

        self.mic_status_changed.emit(True, "Voice Simulator Ready (Use Voice Bar below)")
        print("[MIC] Running in simulation mode.")
        while self.is_active:
            self.msleep(200)

    def stop(self):
        self.is_active = False
        self.wait()

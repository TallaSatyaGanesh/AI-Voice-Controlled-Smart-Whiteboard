"""
Whisper Speech-to-Text Engine for AI Voice Controlled Smart Whiteboard.
Handles Whisper model initialization, asynchronous background audio transcription queue,
stale queue flushing (real-time responsiveness), direct in-memory float32 NumPy array transcription,
domain vocabulary priming via initial_prompt, and Qt signal dispatching.
"""

import os
import queue
import tempfile
import numpy as np
from typing import Optional

from PyQt6.QtCore import QThread, pyqtSignal

# Known Whisper silence/ambient hallucination phrases to filter out
HALLUCINATED_PHRASES = {
    "square", "a square", "draw a square.", "thank you.", "thank you",
    "subtitles by", "subtitles by Amara.org", "by Amara.org", "MBC", "amara.org"
}

class WhisperSTTWorker(QThread):
    """
    Worker thread running asynchronous background speech recognition queue.
    """
    text_recognized = pyqtSignal(str) # Emits recognized speech text
    status_changed = pyqtSignal(str) # Status updates for UI status bar
    error_occurred = pyqtSignal(str)

    def __init__(self, model_name: str = "small", parent=None):
        super().__init__(parent)
        self.model_name = model_name
        self.whisper_model = None
        self.is_running = True
        self.is_whisper_available = False
        self.fallback_stt = None
        self.audio_queue = queue.Queue()
        
        # Comprehensive research & command domain prompt to prime Whisper's decoder
        self.initial_prompt = (
            "Identification of hub genes in cervical cancer. Bioinformatics, genetics, "
            "molecular biology, computer science, hub genes, cancer research, algorithms, seminar notes. "
            "Draw a laptop, draw a square, draw a circle, draw an arrow, draw a house, draw a tree, draw a person, draw a book."
        )

    def initialize_engine(self):
        self.status_changed.emit(f"Loading Whisper AI Model ({self.model_name})...")
        print(f"[STT] Loading Whisper AI Model ({self.model_name})...")
        try:
            import whisper
            self.whisper_model = whisper.load_model(self.model_name)
            self.is_whisper_available = True
            self.status_changed.emit(f"Whisper ({self.model_name}) Ready")
            print(f"[STT] Whisper ({self.model_name}) loaded successfully.")
        except Exception as e:
            print(f"[STT] Whisper model load note ({self.model_name}): {e}")
            if self.model_name != "base":
                try:
                    import whisper
                    self.model_name = "base"
                    self.whisper_model = whisper.load_model("base")
                    self.is_whisper_available = True
                    self.status_changed.emit("Whisper (base) Ready")
                    print("[STT] Whisper (base) loaded successfully as fallback.")
                    return
                except Exception:
                    pass

            self.status_changed.emit("Whisper local model unavailable. Using SpeechRecognition Fallback.")
            try:
                import speech_recognition as sr
                self.fallback_stt = sr.Recognizer()
                print("[STT] SpeechRecognition Google fallback ready.")
            except Exception as se:
                print(f"[STT] SpeechRecognition fallback note: {se}")

    def process_audio(self, pcm_bytes: bytes, sample_rate: int = 16000):
        """
        Thread-safe method to add audio frames to transcription queue.
        Flushes any stale pending audio chunks so new speech is processed immediately.
        """
        if pcm_bytes:
            # Flush stale pending chunks from queue to prevent audio backlog/lag
            flushed_count = 0
            while not self.audio_queue.empty():
                try:
                    self.audio_queue.get_nowait()
                    self.audio_queue.task_done()
                    flushed_count += 1
                except Exception:
                    break

            if flushed_count > 0:
                print(f"[STT] Flushed {flushed_count} stale audio chunk(s) from queue.")

            print(f"[STT] audio queued for transcription ({len(pcm_bytes)} bytes)")
            self.audio_queue.put((pcm_bytes, sample_rate))

    def transcribe_audio_data(self, pcm_data: bytes, sample_rate: int = 16000) -> Optional[str]:
        """
        Transcribes raw PCM audio data directly in memory using float32 NumPy arrays.
        Bypasses temporary WAV files, OS file locks, and FFmpeg disk reads.
        """
        if not pcm_data:
            return None

        audio_sec = len(pcm_data) / (sample_rate * 2)
        print(f"[STT] transcription started: buffer={len(pcm_data)} bytes ({audio_sec:.2f}s audio), model={self.model_name}")

        # 1. Try OpenAI Whisper In-Memory Processing
        if self.is_whisper_available and self.whisper_model:
            try:
                # Convert 16-bit signed PCM integer bytes to float32 NumPy array normalized to [-1.0, 1.0]
                audio_np = np.frombuffer(pcm_data, dtype=np.int16).astype(np.float32) / 32768.0

                # Transcribe numpy float32 array directly in-memory (no FFmpeg / temp files needed)
                result = self.whisper_model.transcribe(
                    audio_np,
                    fp16=False,
                    language="en",
                    temperature=0.0,
                    beam_size=5,
                    best_of=5,
                    condition_on_previous_text=False,
                    initial_prompt=self.initial_prompt
                )

                text = result.get("text", "").strip()
                print(f"[STT] raw microphone transcription from Whisper: '{text}'")

                # Filter out ambient silence hallucinations
                if text.lower() in HALLUCINATED_PHRASES and audio_sec < 1.8:
                    print(f"[STT] Filtered out ambient noise hallucination: '{text}'")
                    return None

                if text:
                    return text
                else:
                    print("[STT] transcription result: (empty/silence)")
                    return None
            except Exception as e:
                print(f"[STT] Whisper transcription error: {e}")

        # 2. Try SpeechRecognition Fallback
        if self.fallback_stt:
            try:
                import speech_recognition as sr
                audio = sr.AudioData(pcm_data, sample_rate, 2)
                text = self.fallback_stt.recognize_google(audio)
                print(f"[STT] SpeechRecognition fallback result: '{text}'")
                return text.strip()
            except Exception as fe:
                print(f"[STT] SpeechRecognition error: {fe}")

        return None

    def run(self):
        self.initialize_engine()
        while self.is_running:
            try:
                # Pop audio task from queue (timeout 0.2s to check self.is_running)
                pcm_data, sample_rate = self.audio_queue.get(timeout=0.2)
                text = self.transcribe_audio_data(pcm_data, sample_rate)
                if text:
                    self.text_recognized.emit(text)
                self.audio_queue.task_done()
            except queue.Empty:
                pass
            except Exception as e:
                print(f"[STT] Worker loop error: {e}")

    def stop(self):
        self.is_running = False
        self.wait()

"""
Smart Audio Recorder using sounddevice (thread-safe, no segfaults)
Replaces PyAudio to eliminate segmentation faults in GUI applications
"""

import sounddevice as sd
import soundfile as sf
import numpy as np
import threading
import queue
from pathlib import Path


class SmartRecorder:
    """Thread-safe audio recorder using sounddevice"""
    
    def __init__(self, rate=16000, channels=1):
        self.rate = rate
        self.channels = channels
        self.is_recording = False
        self.current_file = None
        self.audio_queue = queue.Queue()
        self.recording_thread = None
        
        # Verify audio devices are available
        try:
            devices = sd.query_devices()
            print(f"[Recorder]: Found {len(devices)} audio devices")
            default_input = sd.query_devices(kind='input')
            print(f"[Recorder]: Using input device: {default_input['name']}")
        except Exception as e:
            print(f"[Recorder WARNING]: Could not query audio devices: {e}")
    
    def start_recording(self, filename: str):
        """Start recording audio to file"""
        if self.is_recording:
            print("[Recorder]: Already recording!")
            return
        
        self.current_file = filename
        self.is_recording = True
        self.audio_queue = queue.Queue()
        
        # Ensure directory exists
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        
        # Start recording thread
        self.recording_thread = threading.Thread(
            target=self._record_thread,
            daemon=True
        )
        self.recording_thread.start()
        
        print(f"[Recorder]: Recording started -> {filename}")
    
    def _record_thread(self):
        """Background thread for recording audio"""
        try:
            # Callback function for sounddevice stream
            def callback(indata, frames, time, status):
                if status:
                    print(f"[Recorder]: Status: {status}")
                if self.is_recording:
                    self.audio_queue.put(indata.copy())
            
            # Open stream and record
            with sd.InputStream(
                samplerate=self.rate,
                channels=self.channels,
                callback=callback,
                dtype='int16'
            ):
                while self.is_recording:
                    sd.sleep(100)  # Sleep 100ms between checks
                    
        except Exception as e:
            print(f"[Recorder ERROR]: Recording failed: {e}")
            self.is_recording = False
    
    def stop_recording(self) -> str | None:
        """Stop recording and save to WAV file"""
        if not self.is_recording:
            print("[Recorder]: Not recording!")
            return None
        
        self.is_recording = False
        
        # Wait for recording thread to finish
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join(timeout=2.0)
        
        # Collect all audio data from queue
        audio_data = []
        while not self.audio_queue.empty():
            try:
                chunk = self.audio_queue.get_nowait()
                audio_data.append(chunk)
            except queue.Empty:
                break
        
        if not audio_data:
            print("[Recorder]: No audio data captured!")
            return None
        
        try:
            # Concatenate all chunks
            full_audio = np.concatenate(audio_data, axis=0)
            
            # Save to WAV file
            sf.write(
                self.current_file,
                full_audio,
                self.rate,
                subtype='PCM_16'
            )
            
            print(f"[Recorder]: Recording saved -> {self.current_file}")
            return self.current_file
            
        except Exception as e:
            print(f"[Recorder ERROR]: Failed to save {self.current_file} -> {e}")
            return None
    
    def terminate(self):
        """Clean shutdown (called on app exit)"""
        if self.is_recording:
            self.stop_recording()
        print("[Recorder]: Terminated")
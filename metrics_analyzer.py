"""
Metrics Analyzer Module
Computes speaking metrics from transcripts and audio
"""

import re
import wave
from collections import Counter


class MetricsAnalyzer:
    """Analyzes speaking metrics from interview answers"""
    
    # Common filler words to detect
    FILLER_WORDS = [
        'um', 'uh', 'like', 'you know', 'sort of', 'kind of',
        'basically', 'actually', 'literally', 'so', 'well',
        'i mean', 'right', 'okay', 'yeah', 'er', 'ah'
    ]
    
    def __init__(self):
        """Initialize metrics analyzer"""
        pass
        
    def analyze(self, transcript, audio_file):
        """
        Analyze transcript and audio for metrics
        
        Args:
            transcript: Text transcript of the answer
            audio_file: Path to audio file
            
        Returns:
            dict: Metrics including WPM, filler count, duration, etc.
        """
        # Get audio duration
        duration = self._get_audio_duration(audio_file)
        
        # Count words
        word_count = self._count_words(transcript)
        
        # Calculate WPM (words per minute)
        wpm = (word_count / duration * 60) if duration > 0 else 0
        
        # Detect filler words
        filler_count, filler_details = self._detect_fillers(transcript)
        
        # Detect pauses (based on transcript punctuation)
        pause_count = self._detect_pauses(transcript)
        
        # Calculate speech rate category
        pace_category = self._categorize_pace(wpm)
        
        return {
            'duration': duration,
            'word_count': word_count,
            'wpm': wpm,
            'pace_category': pace_category,
            'filler_count': filler_count,
            'filler_details': filler_details,
            'pause_count': pause_count,
            'transcript_length': len(transcript)
        }
        
    def _get_audio_duration(self, audio_file):
        """
        Get duration of audio file in seconds
        
        Args:
            audio_file: Path to WAV file
            
        Returns:
            float: Duration in seconds
        """
        try:
            with wave.open(audio_file, 'rb') as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                duration = frames / float(rate)
                return duration
        except Exception as e:
            print(f"Error reading audio duration: {e}")
            return 0.0
            
    def _count_words(self, transcript):
        """
        Count words in transcript
        
        Args:
            transcript: Text transcript
            
        Returns:
            int: Word count
        """
        # Remove punctuation and split
        words = re.findall(r'\b\w+\b', transcript.lower())
        return len(words)
        
    def _detect_fillers(self, transcript):
        """
        Detect filler words in transcript
        
        Args:
            transcript: Text transcript
            
        Returns:
            tuple: (total_count, dict of filler_word: count)
        """
        transcript_lower = transcript.lower()
        filler_counts = {}
        total_count = 0
        
        for filler in self.FILLER_WORDS:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(filler) + r'\b'
            count = len(re.findall(pattern, transcript_lower))
            
            if count > 0:
                filler_counts[filler] = count
                total_count += count
                
        return total_count, filler_counts
        
    def _detect_pauses(self, transcript):
        """
        Estimate pause count from punctuation
        
        Args:
            transcript: Text transcript
            
        Returns:
            int: Estimated pause count
        """
        # Count sentence-ending punctuation and commas
        pauses = transcript.count('.') + transcript.count('?') + transcript.count('!')
        pauses += transcript.count(',')
        return pauses
        
    def _categorize_pace(self, wpm):
        """
        Categorize speaking pace
        
        Args:
            wpm: Words per minute
            
        Returns:
            str: Pace category
        """
        if wpm < 100:
            return "Very Slow"
        elif wpm < 120:
            return "Slow"
        elif wpm <= 150:
            return "Good"
        elif wpm <= 170:
            return "Fast"
        else:
            return "Very Fast"
            
    def generate_summary(self, all_answers_metrics):
        """
        Generate summary statistics across all answers
        
        Args:
            all_answers_metrics: List of metrics dicts
            
        Returns:
            dict: Summary statistics
        """
        if not all_answers_metrics:
            return {}
            
        total_duration = sum(m['duration'] for m in all_answers_metrics)
        total_words = sum(m['word_count'] for m in all_answers_metrics)
        total_fillers = sum(m['filler_count'] for m in all_answers_metrics)
        
        avg_wpm = sum(m['wpm'] for m in all_answers_metrics) / len(all_answers_metrics)
        
        # Collect all filler words
        all_fillers = {}
        for metrics in all_answers_metrics:
            for word, count in metrics['filler_details'].items():
                all_fillers[word] = all_fillers.get(word, 0) + count
                
        # Get most common fillers
        most_common_fillers = sorted(
            all_fillers.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        return {
            'total_duration': total_duration,
            'total_words': total_words,
            'total_fillers': total_fillers,
            'average_wpm': avg_wpm,
            'most_common_fillers': most_common_fillers,
            'num_answers': len(all_answers_metrics)
        }
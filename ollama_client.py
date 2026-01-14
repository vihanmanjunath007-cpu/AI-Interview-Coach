"""
Enhanced Ollama Client for Brutally Honest Feedback (Optimized for 10+ Questions)
"""

import requests
import json

class OllamaClient:
    def __init__(self, model="llama3:8b", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"

    def generate_feedback(self, interview_data, custom_prompt=None):
        """
        Generate brutally honest interview feedback safely for multiple questions
        
        Args:
            interview_data: Dictionary containing interview answers and metrics
            custom_prompt: Optional custom prompt to override default
            
        Returns:
            String containing full formatted feedback
        """
        full_feedback = ""

        # If custom prompt is given, generate as single block
        if custom_prompt:
            return self._call_ollama(custom_prompt, interview_data)

        # Default behavior: generate per question to avoid cutoff
        for idx, answer_data in enumerate(interview_data['answers'], start=1):
            question_prompt = f"""
You are a senior interviewer with 15 years of experience.

Analyze this single interview response and give BRUTALLY HONEST feedback like you're talking to a friend:

Question {idx}:
Transcript: {answer_data['transcript']}
Metrics: {answer_data['metrics']}

Provide feedback in this exact format:

═══════════════════════════════════════
OVERALL PERFORMANCE RATING
═══════════════════════════════════════
Grade: [A+ to F]
[One brutal sentence about overall performance]

═══════════════════════════════════════
THE GOOD
═══════════════════════════════════════
[List what was done well]

═══════════════════════════════════════
THE BAD
═══════════════════════════════════════
[List major issues, be brutally honest]

═══════════════════════════════════════
WHAT YOU SHOULD HAVE SAID
═══════════════════════════════════════
[Strong example answer]

═══════════════════════════════════════
SPEAKING METRICS
═══════════════════════════════════════
• Speed: [X WPM]
• Filler Words: [Count and harsh assessment]
• Clarity: [Rate and explain]

═══════════════════════════════════════
ACTION PLAN
═══════════════════════════════════════
1. [Immediate action]
2. [Immediate action]
3. [Immediate action]

═══════════════════════════════════════
FINAL VERDICT
═══════════════════════════════════════
[Would you hire this person? Yes/No and why]

IMPORTANT: Do NOT stop early. Generate complete feedback for this response only.
"""

            chunk_feedback = self._call_ollama(question_prompt, answer_data)
            full_feedback += f"Question {idx} Feedback:\n{chunk_feedback}\n\n"

        return full_feedback

    def _call_ollama(self, prompt, data=None):
        """Internal function to call Ollama API safely"""
        try:
            # Dynamically scale num_predict based on number of questions
            # Rough heuristic: 1 question ~ 1200 tokens, 10 questions ~ 9000
            num_predict = 1200
            if data and isinstance(data, dict) and 'total_questions' in data:
                num_predict = min(1200 * data['total_questions'], 9000)
            
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "top_k": 40,
                        "num_predict": num_predict,
                        "repeat_penalty": 1.15,
                        "stop": []  # disables accidental early stopping
                    }
                },
                timeout=180  # increased timeout for longer generation
            )
            
            response.raise_for_status()
            result = response.json()
            return result.get("response", "Error: No feedback generated")
        
        except requests.exceptions.ConnectionError:
            return """
═══════════════════════════════════════
ERROR: OLLAMA NOT RUNNING
═══════════════════════════════════════

Cannot connect to Ollama service. Please:

1. Make sure Ollama is installed
2. Start Ollama service: 'ollama serve'
3. Pull the model: 'ollama pull llama3'
4. Try again

For installation: https://ollama.ai
"""
        except requests.exceptions.Timeout:
            return """
═══════════════════════════════════════
ERROR: REQUEST TIMEOUT
═══════════════════════════════════════

The AI took too long to respond. This might mean:
- Your interview data is too large
- The model is still loading
- System is under heavy load

Try running the interview again with fewer questions.
"""
        except Exception as e:
            return f"""
═══════════════════════════════════════
ERROR: {type(e).__name__}
═══════════════════════════════════════

{str(e)}

Please check your Ollama installation and try again.
"""

    def test_connection(self):
        """Test if Ollama is running and accessible"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

"""
AI Interview Coach - Enhanced Professional UI
Modern, polished design with gamified feedback
"""

import os
import threading
import queue
from pathlib import Path
from datetime import datetime

import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap.widgets.scrolled import ScrolledText
from tkinter import END, messagebox, NSEW, EW, BOTH, W, LEFT, X, DISABLED, NORMAL
import tkinter as tk

# Custom modules
from audio_recorder import SmartRecorder
from deepgram_client import DeepgramClient
from ollama_client import OllamaClient
from metrics_analyzer import MetricsAnalyzer
from report_generator import ReportGenerator


class ModernCard(tb.Frame):
    """Custom card widget with shadow effect"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(relief="flat", borderwidth=2)


class InterviewCoachApp:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg="#1a1d29")

        # Core components
        self.recorder = SmartRecorder()
        self.deepgram = DeepgramClient()
        self.ollama = OllamaClient(model="llama3")
        self.analyzer = MetricsAnalyzer()
        self.report_gen = ReportGenerator()

        # State
        self.interview_active = False
        self.current_question = 0
        self.answers = []
        self.audio_files = []
        self.recording_animation_id = None

        self.output_dir = Path("interview_recordings")
        self.output_dir.mkdir(exist_ok=True)

        self.gui_queue = queue.Queue()
        self._configure_styles()
        self.setup_gui()
        self.process_queue()
        
    def _configure_styles(self):
        style = tb.Style()
        style.configure(
            "Secondary.Outline.TButton",
            foreground="#F5F7FA",
            bordercolor="#DADDE3",
            focuscolor="#DADDE3",
            lightcolor="#DADDE3",
            darkcolor="#DADDE3",
            padding=(22, 12),
            font=("Inter", 11, "bold")
        )
        
    def setup_gui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Main container
        main = tb.Frame(self.root, padding=0)
        main.grid(sticky=NSEW)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        # ========== HEADER SECTION ==========
        header = tb.Frame(main, bootstyle="primary")
        header.grid(row=0, column=0, sticky=EW)
        header.columnconfigure(0, weight=1)

        header_content = tb.Frame(header, padding=30)
        header_content.pack(fill=BOTH)

        # Title
        title_frame = tb.Frame(header_content)
        title_frame.pack(anchor=W)

        tb.Label(
            title_frame,
            text="AI INTERVIEW COACH : BETA",
            font=("Segoe UI", 32, "bold"),
            foreground="#ffffff"
        ).pack(side=LEFT)

        tb.Label(
            header_content,
            text="Practice with confidence  •  Get brutally honest AI feedback  •  Ace your next interview",
            font=("Segoe UI", 11),
            foreground="#e0e0e0"
        ).pack(anchor=W, pady=(5, 0))

        # Separator line
        separator = tb.Frame(header, height=3, bootstyle="warning")
        separator.pack(fill=X)

        # ========== BODY SECTION ==========
        body = tb.Frame(main, padding=30, bootstyle="dark")
        body.grid(row=1, column=0, sticky=NSEW)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        # ========== LEFT PANEL ==========
        left = tb.Frame(body)
        left.grid(row=0, column=0, sticky=NSEW, padx=(0, 20))
        left.rowconfigure(2, weight=1)

        # Control buttons card
        controls_card = ModernCard(left, padding=25, bootstyle="secondary")
        controls_card.pack(fill=X, pady=(0, 20))

        tb.Label(
            controls_card,
            text="INTERVIEW CONTROLS",
            font=("Segoe UI", 13, "bold"),
            bootstyle="inverse-secondary",
            foreground="#DADDE3"
        ).pack(anchor=W, pady=(0, 15))

        # Start button
        self.start_btn_frame = tb.Frame(controls_card)
        self.start_btn_frame.pack(fill=X, pady=8)

        self.start_btn = tb.Button(
            self.start_btn_frame,
            text="▶  START INTERVIEW",
            bootstyle="light-outline",
            command=self.start_interview,
            cursor="hand2"
        )
        self.start_btn.pack(fill=X, ipady=12)

        # Next question button
        self.next_btn = tb.Button(
            controls_card,
            text="NEXT QUESTION  →",
            bootstyle="info-outline",
            state=DISABLED,
            command=self.next_question,
            cursor="hand2"
        )
        self.next_btn.pack(fill=X, pady=8, ipady=12)

        # End button
        self.end_btn = tb.Button(
            controls_card,
            text="■  FINISH INTERVIEW",
            bootstyle="danger-outline",
            state=DISABLED,
            command=self.end_interview,
            cursor="hand2"
        )
        self.end_btn.pack(fill=X, pady=8, ipady=12)

        # Status card
        status_card = ModernCard(left, padding=25, bootstyle="secondary")
        status_card.pack(fill=BOTH, expand=True, pady=(0, 20))

        tb.Label(
            status_card,
            text="SESSION STATUS",
            font=("Segoe UI", 13, "bold"),
            bootstyle="inverse-secondary",
            foreground="#F5F7FA"
        ).pack(anchor=W, pady=(0, 15))

        # Status indicator
        status_frame = tb.Frame(status_card)
        status_frame.pack(fill=X, pady=5)

        self.status_indicator = tb.Label(
            status_frame,
            text="●",
            font=("Segoe UI", 20),
            foreground="#6c757d"
        )
        self.status_indicator.pack(side=LEFT, padx=(0, 10))

        self.status_var = tb.StringVar(value="Ready to start")
        tb.Label(
            status_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 11),
            bootstyle="inverse-secondary"
        ).pack(side=LEFT)

        # Question counter
        question_frame = tb.Frame(status_card)
        question_frame.pack(fill=X, pady=(10, 5))

        tb.Label(
            question_frame,
            text="Current Question:",
            font=("Segoe UI", 10),
            bootstyle="light"
        ).pack(side=LEFT, padx=(0, 10))

        self.question_num_label = tb.Label(
            question_frame,
            text="0",
            font=("Segoe UI", 24, "bold"),
            bootstyle="warning"
        )
        self.question_num_label.pack(side=LEFT)

        # Progress bar
        self.progress_bar = tb.Progressbar(
            status_card,
            mode="indeterminate",
            bootstyle="success-striped"
        )
        self.progress_bar.pack(fill=X, pady=(15, 5))

        # Stats card
        stats_card = ModernCard(left, padding=25, bootstyle="secondary")
        stats_card.pack(fill=BOTH, expand=True)

        tb.Label(
            stats_card,
            text="QUICK STATS",
            font=("Segoe UI", 13, "bold"),
            bootstyle="inverse-secondary",
            foreground="#4dabf7"
        ).pack(anchor=W, pady=(0, 15))

        self.stats_frame = tb.Frame(stats_card)
        self.stats_frame.pack(fill=BOTH, expand=True)

        self.create_stat_item("Total Questions", "0", "info")
        self.create_stat_item("Avg WPM", "—", "success")
        self.create_stat_item("Avg Fillers", "—", "warning")

        # ========== RIGHT PANEL ==========
        right = tb.Frame(body)
        right.grid(row=0, column=1, sticky=NSEW)

        # Feedback card
        feedback_card = ModernCard(right, padding=25, bootstyle="secondary")
        feedback_card.pack(fill=BOTH, expand=True)

        feedback_header = tb.Frame(feedback_card)
        feedback_header.pack(fill=X, pady=(0, 15))

        tb.Label(
            feedback_header,
            text="AI FEEDBACK & ANALYSIS",
            font=("Segoe UI", 20, "bold"),
            bootstyle="light",
            foreground="#C9A24D"
        ).pack(side=LEFT)

        # Clear button
        self.clear_btn = tb.Button(
            feedback_header,
            text="CLEAR",
            bootstyle="light-outline",
            command=self.clear_feedback,
            cursor="hand2"
        )
        self.clear_btn.pack(side=RIGHT)

        # Feedback text with custom styling
        text_frame = tb.Frame(feedback_card, bootstyle="dark")
        text_frame.pack(fill=BOTH, expand=True)

        self.feedback_text = ScrolledText(
            text_frame,
            font=("Segoe UI", 15),
            autohide=True,
            padding=15
        )
        self.feedback_text.pack(fill=BOTH, expand=True)

        # === PREMIUM TEXT STYLES (DARK UI) ===

        ACCENT = "#9BB6FF"        # platinum blue (single accent)
        TEXT_PRIMARY = "#F5F7FA"  # ivory
        TEXT_SECONDARY = "#B4BBC7"
        TEXT_MUTED = "#8A9099"

        self.feedback_text.text.tag_config(
            "title",
            font=("Segoe UI", 17, "bold"),
            foreground=TEXT_PRIMARY
        )

        self.feedback_text.text.tag_config(
            "section",
            font=("Segoe UI", 13, "bold"),
            foreground=ACCENT
        )

        self.feedback_text.text.tag_config(
            "subsection",
            font=("Segoe UI", 11, "bold"),
            foreground=TEXT_SECONDARY
        )

        self.feedback_text.text.tag_config(
            "metric",
            font=("Segoe UI", 10, "bold"),
            foreground=TEXT_PRIMARY
        )

        self.feedback_text.text.tag_config(
            "info",
            foreground=TEXT_SECONDARY
        )

        self.feedback_text.text.tag_config(
            "quote",
            font=("Segoe UI", 10, "italic"),
            foreground=TEXT_MUTED
        )

        self.feedback_text.text.tag_config(
            "success",
            foreground=TEXT_SECONDARY
        )

        self.feedback_text.text.tag_config(
            "warning",
            foreground="#C9A24D"   # muted gold, not yellow
        )

        self.feedback_text.text.tag_config(
            "error",
            foreground="#C46A6A"   # muted red, not alarm red
        )

        self.feedback_text.text.tag_config(
            "medal",
            font=("Segoe UI", 14),
            foreground=ACCENT
        )

        # Welcome message
        self.show_welcome_message()

        # ========== FOOTER SECTION ==========
        footer = tb.Frame(main, padding=20, bootstyle="dark")
        footer.grid(row=2, column=0, sticky=EW)
        footer.columnconfigure(1, weight=1)

        # Export buttons
        export_frame = tb.Frame(footer)
        export_frame.pack(side=LEFT)

        self.export_html_btn = tb.Button(
            export_frame,
            text="EXPORT HTML REPORT",
            bootstyle="primary-outline",
            state=DISABLED,
            command=self.export_html,
            cursor="hand2"
        )
        self.export_html_btn.pack(side=LEFT, padx=5, ipady=8, ipadx=10)

        self.export_pdf_btn = tb.Button(
            export_frame,
            text="EXPORT PDF REPORT",
            bootstyle="primary-outline",
            state=DISABLED,
            command=self.export_pdf,
            cursor="hand2"
        )
        self.export_pdf_btn.pack(side=LEFT, padx=5, ipady=8, ipadx=10)

        # Credits
        tb.Label(
            footer,
            text="Built by Vihan Manjunath",
            font=("Segoe UI", 9),
            bootstyle="secondary"
        ).pack(side=RIGHT, padx=10)

    def create_stat_item(self, label, value, color):
        """Create a stat display item"""
        frame = tb.Frame(self.stats_frame)
        frame.pack(fill=X, pady=8)

        tb.Label(
            frame,
            text=label,
            font=("Segoe UI", 10),
            bootstyle="secondary"
        ).pack(anchor=W)

        stat_label = tb.Label(
            frame,
            text=value,
            font=("Segoe UI", 20, "bold"),
            bootstyle=color
        )
        stat_label.pack(anchor=W)

        setattr(self, f"{label.lower().replace(' ', '_')}_label", stat_label)

    def show_welcome_message(self):
        """Display welcome message"""
        self.feedback_text.insert(END, "\n")
        self.feedback_text.insert(
            END,
            "WELCOME TO AI INTERVIEW COACH\n",
            "title"
        )
        self.feedback_text.insert(
            END,
            "────────────────────────────────────────────\n",
            "divider"
        )
        self.feedback_text.tag_configure(
            "title",
            font=("TkDefaultFont", 20, "bold"),
            foreground="white"
        )

        self.feedback_text.tag_configure(
            "divider",
            foreground="#888888"
        )

        self.feedback_text.insert(END, "\n")

        self.feedback_text.insert(
            END,
            "Your personal AI-powered interview trainer starts now.\n",
            "section"
        )
        self.feedback_text.insert(
            END,
            "Practice smarter. Speak sharper. Perform with confidence.\n",
            "section"
        )
        self.feedback_text.insert(END, "\n")

        self.feedback_text.insert(END, "HOW IT WORKS\n", "subsection")
        self.feedback_text.insert(END, "────────────────────────────────────────────\n", "subsection")

        self.feedback_text.insert(END, "  1. Click ", "info")
        self.feedback_text.insert(END, "START INTERVIEW", "success")
        self.feedback_text.insert(
            END,
            " to begin recording your response\n",
            "info"
        )

        self.feedback_text.insert(
            END,
            "  2. Answer naturally, clearly, and with confidence\n",
            "info"
        )

        self.feedback_text.insert(END, "  3. Click ", "info")
        self.feedback_text.insert(END, "NEXT QUESTION", "warning")
        self.feedback_text.insert(
            END,
            " to continue the interview flow\n",
            "info"
        )

        self.feedback_text.insert(END, "  4. Click ", "info")
        self.feedback_text.insert(END, "FINISH", "error")
        self.feedback_text.insert(
            END,
            " to complete your session\n",
            "info"
        )

        self.feedback_text.insert(
            END,
            "  5. Receive detailed AI feedback with performance ratings\n",
            "info"
        )
        self.feedback_text.insert(END, "\n")

        self.feedback_text.insert(END, "PRO TIPS FROM THE AI COACH\n", "subsection")
        self.feedback_text.insert(END, "────────────────────────────────────────────\n", "subsection")

        self.feedback_text.insert(
            END,
            "  • Speak at a steady, natural pace (140–160 WPM is ideal)\n"
        )
        self.feedback_text.insert(
            END,
            "  • Reduce filler words like \"um\", \"uh\", and \"like\" — we track them\n"
        )
        self.feedback_text.insert(
            END,
            "  • Practice in a quiet environment for maximum accuracy\n"
        )
        self.feedback_text.insert(
            END,
            "  • Be authentic — confidence beats memorized answers\n"
        )
        self.feedback_text.insert(END, "\n")

        self.feedback_text.insert(
            END,
            "You're not just practicing.\nYou're training to win.\n",
            "success"
        )
        self.feedback_text.insert(
            END,
            "Let's crush this interview. 💪\n",
            "success"
        )

    def clear_feedback(self):
        """Clear feedback text"""
        self.feedback_text.delete(1.0, END)
        self.show_welcome_message()

    def animate_recording_indicator(self):
        """Animate the recording status indicator"""
        if self.interview_active and self.status_indicator.winfo_exists():
            current_color = self.status_indicator.cget("foreground")
            new_color = "#ef5350" if current_color == "#d32f2f" else "#d32f2f"
            self.status_indicator.configure(foreground=new_color)
            self.recording_animation_id = self.root.after(500, self.animate_recording_indicator)

    def start_interview(self):
        self.interview_active = True
        self.current_question = 1
        self.answers.clear()
        self.audio_files.clear()

        # Update UI
        self.start_btn.config(state=DISABLED)
        self.next_btn.config(state=NORMAL)
        self.end_btn.config(state=NORMAL)

        self.status_var.set("Recording in progress...")
        self.status_indicator.configure(foreground="#d32f2f")
        self.animate_recording_indicator()

        self.question_num_label.config(text=str(self.current_question))
        self.feedback_text.delete(1.0, END)
        self.feedback_text.insert(END, "\n")
        self.feedback_text.insert(END, "● Recording started - speak naturally!\n\n", "success")

        # Update stats
        self.total_questions_label.config(text=str(self.current_question))

        filename = self.output_dir / f"answer_{self.current_question}.wav"
        self.recorder.start_recording(str(filename))

    def next_question(self):
        self.status_var.set("Processing answer...")
        self.status_indicator.configure(foreground="#ffa726")
        self.progress_bar.start()

        # Confirm immediately
        self.gui_queue.put(("captured", self.current_question))

        audio = self.recorder.stop_recording()
        if audio:
            self.audio_files.append(audio)
            threading.Thread(
                target=self.process_answer,
                args=(audio, self.current_question),
                daemon=True
            ).start()

        # Move to next question
        self.current_question += 1
        self.question_num_label.config(text=str(self.current_question))
        self.total_questions_label.config(text=str(self.current_question))

        filename = self.output_dir / f"answer_{self.current_question}.wav"
        self.recorder.start_recording(str(filename))

        self.status_var.set("Recording in progress...")
        self.status_indicator.configure(foreground="#d32f2f")

    def end_interview(self):
        self.interview_active = False
        if self.recording_animation_id:
            self.root.after_cancel(self.recording_animation_id)

        self.status_var.set("Finalizing interview...")
        self.status_indicator.configure(foreground="#ffa726")
        self.progress_bar.start()

        audio = self.recorder.stop_recording()
        if audio:
            self.audio_files.append(audio)
            threading.Thread(
                target=self.process_answer,
                args=(audio, self.current_question, True),
                daemon=True
            ).start()
        else:
            # If no final audio, go straight to feedback
            self.gui_queue.put(("final", None))

        # Disable controls
        self.next_btn.config(state=DISABLED)
        self.end_btn.config(state=DISABLED)

    def process_answer(self, audio, q_num, final=False):
        try:
            transcript = self.deepgram.transcribe(audio)
            metrics = self.analyzer.analyze(transcript, audio)

            data = {
                "question_num": q_num,
                "audio_file": audio,
                "transcript": transcript,
                "metrics": metrics
            }
            self.answers.append(data)

            if final:
                self.gui_queue.put(("final", None))

        except Exception as e:
            self.gui_queue.put(("error", str(e)))
        finally:
            self.gui_queue.put(("stop", None))

    def generate_feedback(self, chunk_size=5):
        """
        Generate brutally honest AI feedback in a fail-proof manner.
        Splits questions into chunks to avoid Ollama cutting off.
        """
        try:
            total_questions = len(self.answers)
            if total_questions == 0:
                self.gui_queue.put(("feedback", "No answers captured. Cannot generate feedback."))
                return

            all_feedback = []

            for start in range(0, total_questions, chunk_size):
                chunk = self.answers[start:start + chunk_size]

                # Prepare the prompt for this chunk
                prompt = f"""
You are a Senior Engineering Mentor with a focus on technical excellence and career growth. 
Your goal is to provide a high-fidelity technical audit of the candidate's responses.

You are firm and have very high standards, but your goal is to build a better engineer, not to be insulting. 
Avoid personal attacks; instead, focus on the gaps between their current answer and an industry-standard answer.

Interview Data (Questions {start + 1} to {start + len(chunk)}):
{{
    "total_questions": {len(chunk)},
    "answers": {chunk}
}}

GUIDELINES:
- Focus on Technical Correctness and Depth: If an answer is surface-level, explain why it's insufficient for a senior role.
- Identify "Yellow Flags": Point out vague language (e.g., "I just fixed it") and explain the professional alternative (e.g., "Identified the root cause through stack trace analysis").
- Be Objective: If something is wrong, state it clearly. If something is good, acknowledge it.
- No Fluff: Do not analyze "confidence" or "pacing"—focus purely on the engineering content.

Provide feedback in this EXACT format:

═══════════════════════════════════════
TECHNICAL AUDIT SUMMARY
═══════════════════════════════════════
[A professional summary of the technical maturity shown in these answers.]

═══════════════════════════════════════
STRENGTHS
═══════════════════════════════════════
[What did the candidate get right? Identify specific technical concepts they grasped well.]

═══════════════════════════════════════
TECHNICAL GAPS & MISCONCEPTIONS
═══════════════════════════════════════
[Identify specific areas where the candidate lacked depth, used incorrect terminology, or suggested a sub-optimal approach. Explain the "why" behind the critique.]

═══════════════════════════════════════
THE "SENIOR-LEVEL" PERSPECTIVE
═══════════════════════════════════════
[Rewrite the core of their answer as a Lead Engineer would explain it. Use industry-standard terminology and best practices.]

═══════════════════════════════════════
PROFESSIONAL DEVELOPMENT PLAN
═══════════════════════════════════════
1. [Specific topic to research or master]
2. [Specific technical habit to change]
3. [A challenge to deepen their understanding of a specific concept]

═══════════════════════════════════════
FINAL RECOMMENDATION
═══════════════════════════════════════
[A realistic assessment of their current technical level (Junior, Mid, Senior) and what is holding them back from the next tier.]

Complete ALL sections.
"""

                # Send chunk to Ollama
                feedback_chunk = self.ollama.generate_feedback(
                    {"total_questions": len(chunk), "answers": chunk},
                    custom_prompt=prompt
                )

                all_feedback.append(feedback_chunk)
                # Optional: insert a small separator between chunks
                all_feedback.append("\n═══════════════════════════════════════\n")

            # Combine all chunks into final feedback
            final_feedback = "\n".join(all_feedback)
            self.gui_queue.put(("feedback", final_feedback))
            
        except Exception as e:
            self.gui_queue.put(("error", f"Failed to generate feedback: {str(e)}"))

    def format_feedback_display(self, feedback):
        """Format feedback with colors and styling"""
        self.feedback_text.delete(1.0, END)
        self.feedback_text.insert(END, "\n")
        
        lines = feedback.split('\n')
        for line in lines:
            if '═══════════' in line:
                self.feedback_text.insert(END, line + '\n', "info")
            elif line.startswith('OVERALL PERFORMANCE') or line.startswith('THE GOOD') or \
                 line.startswith('THE BAD') or line.startswith('WHAT YOU SHOULD') or \
                 line.startswith('SPEAKING METRICS') or line.startswith('ACTION PLAN') or \
                 line.startswith('FINAL VERDICT'):
                self.feedback_text.insert(END, line + '\n', "section")
            elif '★' in line:
                self.feedback_text.insert(END, line + '\n', "medal")
            elif line.startswith('Grade:'):
                self.feedback_text.insert(END, line + '\n', "warning")
            elif line.startswith('•') or line.startswith('-'):
                if 'Excellent' in line or 'Perfect' in line or 'Good' in line:
                    self.feedback_text.insert(END, line + '\n', "success")
                elif 'Terrible' in line or 'Needs Work' in line or 'Unacceptable' in line:
                    self.feedback_text.insert(END, line + '\n', "error")
                else:
                    self.feedback_text.insert(END, line + '\n', "warning")
            elif line.startswith(('1.', '2.', '3.', '4.', '5.')):
                self.feedback_text.insert(END, line + '\n', "subsection")
            else:
                self.feedback_text.insert(END, line + '\n')
        
        self.feedback_text.see(1.0)

    def update_stats(self):
        """Update statistics display"""
        if not self.answers:
            return

        total_wpm = sum(a["metrics"].get("wpm", 0) for a in self.answers)
        avg_wpm = total_wpm / len(self.answers)
        
        total_fillers = sum(a["metrics"].get("filler_count", 0) for a in self.answers)
        avg_fillers = total_fillers / len(self.answers)

        self.avg_wpm_label.config(text=f"{avg_wpm:.0f}")
        self.avg_fillers_label.config(text=f"{avg_fillers:.1f}")

    def get_performance_rating(self, wpm, filler_count):
        """Get performance indicators"""
        rating = ""
        # Add your rating logic here
        return rating

    def process_queue(self):
        try:
            while True:
                msg, data = self.gui_queue.get_nowait()

                # Question capture confirmation
                if msg == "captured":
                    self.feedback_text.insert(
                        END,
                        f"✅ Question captured successfully.\n",
                        "success"
                    )
                    self.feedback_text.insert(
                        END,
                        "→ Moving to next question… Speak when ready.\n\n",
                        "info"
                    )
                    self.feedback_text.see(END)

                # Final analysis
                elif msg == "final":
                    print("DEBUG: Starting final analysis")  # Debug
                    self.feedback_text.insert(
                        END,
                        "✅ Question captured successfully.\n",
                        "info"
                    )
                    self.feedback_text.insert(END, "\n")
                    self.feedback_text.insert(
                        END,
                        "AI ANALYSIS IN PROGRESS\n",
                        "section"
                    )
                    self.feedback_text.insert(
                        END,
                        "────────────────────────────────────────────\n",
                        "info"
                    )
                    self.feedback_text.insert(
                        END,
                        "Reviewing all your answers holistically…\n",
                        "info"
                    )
                    self.feedback_text.insert(
                        END,
                        "Evaluating clarity, structure, and confidence…\n",
                        "info"
                    )
                    self.feedback_text.insert(
                        END,
                        "Generating brutally honest feedback…\n\n",
                        "info"
                    )
                    self.feedback_text.insert(
                        END,
                        "Hang tight — this might take a bit…\n\n",
                        "info"
                    )
                    self.feedback_text.see(END)
                    
                    print(f"DEBUG: Total answers collected: {len(self.answers)}")  # Debug

                    threading.Thread(
                        target=self.generate_feedback,
                        daemon=True
                    ).start()

                # Final feedback
                elif msg == "feedback":
                    print(f"DEBUG: Received feedback of length {len(data)}")  # Debug
                    self.format_feedback_display(data)
                    self.update_stats()  # Update statistics

                    self.export_html_btn.config(state=NORMAL)
                    self.export_pdf_btn.config(state=NORMAL)
                    self.start_btn.config(state=NORMAL)

                    self.status_var.set("Interview complete!")
                    self.status_indicator.configure(foreground="#66bb6a")
                    self.progress_bar.stop()

                # Errors
                elif msg == "error":
                    messagebox.showerror("Error", data)
                    self.status_var.set("Error occurred")
                    self.status_indicator.configure(foreground="#ef5350")

                # Stop progress bar
                elif msg == "stop":
                    self.progress_bar.stop()

        except queue.Empty:
            pass

        self.root.after(100, self.process_queue)

    def export_html(self):
        file = self.report_gen.generate_html(
            self.feedback_text.get(1.0, END),
            self.answers
        )
        messagebox.showinfo("Success", f"Report exported to:\n{file}")

    def export_pdf(self):
        file = self.report_gen.generate_pdf(
            self.feedback_text.get(1.0, END),
            self.answers
        )
        messagebox.showinfo("Success", f"Report exported to:\n{file}")


def main():
    root = tb.Window(
        title="AI Interview Coach - Professional Edition",
        themename="darkly",
        size=(1400, 900),
        resizable=(True, True)
    )
    
    # Center window
    root.place_window_center()
    
    InterviewCoachApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()


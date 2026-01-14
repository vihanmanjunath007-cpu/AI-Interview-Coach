"""
Report Generator Module
Exports feedback reports to HTML and PDF formats
"""

import os
from datetime import datetime
from pathlib import Path


class ReportGenerator:
    """Generates exportable reports from interview feedback"""
    
    def __init__(self, output_dir="reports"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory for saving reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def generate_html(self, feedback_text, answers_data):
        """
        Generate HTML report
        
        Args:
            feedback_text: AI-generated feedback text
            answers_data: List of answer data with metrics
            
        Returns:
            str: Path to generated HTML file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"interview_report_{timestamp}.html"
        
        # Calculate summary metrics
        total_questions = len(answers_data)
        total_duration = sum(a['metrics']['duration'] for a in answers_data)
        avg_wpm = sum(a['metrics']['wpm'] for a in answers_data) / total_questions if total_questions > 0 else 0
        total_fillers = sum(a['metrics']['filler_count'] for a in answers_data)
        
        # Build HTML
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interview Report - {datetime.now().strftime("%B %d, %Y")}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }}
        
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        
        .metric-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
        }}
        
        .metric-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }}
        
        .metric-card .label {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .feedback {{
            background: #f8f9fa;
            padding: 30px;
            border-radius: 8px;
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            font-size: 0.95em;
            line-height: 1.8;
            margin-top: 20px;
        }}
        
        .answers-section {{
            margin-top: 40px;
        }}
        
        .answer-card {{
            background: #fff;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 20px;
        }}
        
        .answer-header {{
            font-size: 1.3em;
            color: #667eea;
            margin-bottom: 15px;
            font-weight: bold;
        }}
        
        .answer-metrics {{
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
            margin: 15px 0;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        
        .answer-metric {{
            flex: 1;
            min-width: 120px;
        }}
        
        .answer-metric .metric-label {{
            font-size: 0.8em;
            color: #666;
            text-transform: uppercase;
        }}
        
        .answer-metric .metric-value {{
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
        }}
        
        .transcript {{
            background: white;
            padding: 20px;
            border-left: 4px solid #667eea;
            margin-top: 15px;
            font-style: italic;
            color: #555;
        }}
        
        .footer {{
            text-align: center;
            padding: 30px;
            background: #f8f9fa;
            color: #666;
            font-size: 0.9em;
        }}
        
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎤 Interview Performance Report</h1>
            <p>{datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
        </div>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="label">Questions Answered</div>
                <div class="value">{total_questions}</div>
            </div>
            <div class="metric-card">
                <div class="label">Total Duration</div>
                <div class="value">{total_duration:.1f}s</div>
            </div>
            <div class="metric-card">
                <div class="label">Avg Speaking Rate</div>
                <div class="value">{avg_wpm:.0f} WPM</div>
            </div>
            <div class="metric-card">
                <div class="label">Total Fillers</div>
                <div class="value">{total_fillers}</div>
            </div>
        </div>
        
        <div class="content">
            <h2>AI Coaching Feedback</h2>
            <div class="feedback">{self._escape_html(feedback_text)}</div>
            
            <div class="answers-section">
                <h2>Detailed Answer Breakdown</h2>
"""
        
        # Add each answer
        for answer in answers_data:
            metrics = answer['metrics']
            html_content += f"""
                <div class="answer-card">
                    <div class="answer-header">Answer {answer['question_num']}</div>
                    <div class="answer-metrics">
                        <div class="answer-metric">
                            <div class="metric-label">Duration</div>
                            <div class="metric-value">{metrics['duration']:.1f}s</div>
                        </div>
                        <div class="answer-metric">
                            <div class="metric-label">Words</div>
                            <div class="metric-value">{metrics['word_count']}</div>
                        </div>
                        <div class="answer-metric">
                            <div class="metric-label">WPM</div>
                            <div class="metric-value">{metrics['wpm']:.0f}</div>
                        </div>
                        <div class="answer-metric">
                            <div class="metric-label">Fillers</div>
                            <div class="metric-value">{metrics['filler_count']}</div>
                        </div>
                        <div class="answer-metric">
                            <div class="metric-label">Pace</div>
                            <div class="metric-value">{metrics['pace_category']}</div>
                        </div>
                    </div>
                    <div class="transcript">
                        <strong>Transcript:</strong><br>
                        {self._escape_html(answer['transcript'])}
                    </div>
                </div>
"""
        
        html_content += """
            </div>
        </div>
        
        <div class="footer">
            <p>Generated by AI Interview Coach</p>
            <p>Keep practicing and improving! 🚀</p>
        </div>
    </div>
</body>
</html>
"""
        
        # Write to file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(filename)
        
    def generate_pdf(self, feedback_text, answers_data):
        """
        Generate PDF report (requires weasyprint or similar)
        
        Args:
            feedback_text: AI-generated feedback text
            answers_data: List of answer data with metrics
            
        Returns:
            str: Path to generated PDF file
        """
        try:
            # Try to use weasyprint for PDF generation
            from weasyprint import HTML
            
            # Generate HTML first
            html_file = self.generate_html(feedback_text, answers_data)
            
            # Convert to PDF
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_filename = self.output_dir / f"interview_report_{timestamp}.pdf"
            
            HTML(html_file).write_pdf(pdf_filename)
            
            return str(pdf_filename)
            
        except ImportError:
            # Fallback: save as text file if weasyprint not available
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            txt_filename = self.output_dir / f"interview_report_{timestamp}.txt"
            
            with open(txt_filename, 'w', encoding='utf-8') as f:
                f.write("="*70 + "\n")
                f.write("INTERVIEW PERFORMANCE REPORT\n")
                f.write(f"{datetime.now().strftime('%B %d, %Y at %I:%M %p')}\n")
                f.write("="*70 + "\n\n")
                
                f.write("SUMMARY METRICS\n")
                f.write("-"*70 + "\n")
                total_questions = len(answers_data)
                total_duration = sum(a['metrics']['duration'] for a in answers_data)
                avg_wpm = sum(a['metrics']['wpm'] for a in answers_data) / total_questions if total_questions > 0 else 0
                total_fillers = sum(a['metrics']['filler_count'] for a in answers_data)
                
                f.write(f"Questions Answered: {total_questions}\n")
                f.write(f"Total Duration: {total_duration:.1f} seconds\n")
                f.write(f"Average Speaking Rate: {avg_wpm:.0f} WPM\n")
                f.write(f"Total Fillers: {total_fillers}\n\n")
                
                f.write("AI COACHING FEEDBACK\n")
                f.write("-"*70 + "\n")
                f.write(feedback_text)
                f.write("\n\n")
                
                f.write("DETAILED ANSWER BREAKDOWN\n")
                f.write("="*70 + "\n\n")
                
                for answer in answers_data:
                    metrics = answer['metrics']
                    f.write(f"Answer {answer['question_num']}\n")
                    f.write("-"*70 + "\n")
                    f.write(f"Duration: {metrics['duration']:.1f}s | ")
                    f.write(f"Words: {metrics['word_count']} | ")
                    f.write(f"WPM: {metrics['wpm']:.0f} | ")
                    f.write(f"Fillers: {metrics['filler_count']}\n\n")
                    f.write(f"Transcript:\n{answer['transcript']}\n\n")
                    
            return str(txt_filename) + " (PDF generation requires 'weasyprint' package)"
            
    def _escape_html(self, text):
        """Escape HTML special characters"""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;'))
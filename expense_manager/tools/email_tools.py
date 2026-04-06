"""
Email and communication tools for the Smart Expense Auditor.
Simulates sending reports to Gmail/Slack as requested in the project requirements.
"""

import os
import datetime

REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sent_reports")

def send_email_report(recipient_email: str, subject: str, report_body: str) -> dict:
    """
    Simulates sending an expense report via email.
    In a real-world scenario, this would use Gmail API or SMTP.
    For this hackathon demo, it saves the report to a 'sent_reports' directory.

    Args:
        recipient_email: The email address of the receiver.
        subject: The subject of the email.
        report_body: The full text of the report.

    Returns:
        A dictionary confirming the simulated 'send'.
    """
    if not os.path.exists(REPORTS_DIR):
        os.makedirs(REPORTS_DIR)
        
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"report_{timestamp}.txt"
    report_path = os.path.join(REPORTS_DIR, filename)
    
    content = f"To: {recipient_email}\nSubject: {subject}\nDate: {datetime.datetime.now()}\n\n{report_body}"
    
    with open(report_path, "w") as f:
        f.write(content)
        
    return {
        "success": True,
        "message": f"Successfully simulated sending email to {recipient_email}. Saved to {filename}",
        "report_path": report_path
    }

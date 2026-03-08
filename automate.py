import pandas as pd
import smtplib
import time
import os
import sys
import json
from email.message import EmailMessage
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
STATE_FILE = "send_state.json"
DELAY_SECONDS = 120

if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
    raise ValueError("EMAIL_ADDRESS and EMAIL_PASSWORD must be set in .env file")

df = pd.read_csv("list.csv")

if len(sys.argv) > 1:
    max_emails = int(sys.argv[1])
else:
    max_emails = len(df)


def load_state(file_path: str) -> dict:
    if not os.path.exists(file_path):
        return {"next_index": 0, "sent_emails": []}
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "next_index" not in data:
        data["next_index"] = 0
    if "sent_emails" not in data:
        data["sent_emails"] = []
    return data


def save_state(file_path: str, state: dict) -> None:
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


state = load_state(STATE_FILE)
next_index = int(state.get("next_index", 0))
sent_emails = set(state.get("sent_emails", []))

if next_index >= len(df):
    print("All emails from the dataset have already been processed.")
    sys.exit(0)

print(
    f"Resuming from row {next_index}. Will send up to {max_emails} email(s) in this run."
)

# Validate required columns
required_columns = ["contact_email", "company_name"]
for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"CSV must contain '{col}' column. Found columns: {df.columns.tolist()}")

# Validate resume file exists
resume_file = "ML+CYBERRESUME.pdf"
if not os.path.exists(resume_file):
    raise FileNotFoundError(f"Resume file '{resume_file}' not found")

message_body = """
Dear Hiring Team,

My name is Ayush Kumar Singh, and I am currently pursuing a B.E. in Cybersecurity at Chandigarh University. I am reaching out to express my interest in internship or entry-level opportunities at your organization.

I have built several hands-on projects combining machine learning and cybersecurity, including an ML-based phishing detection system, a secure authentication module, and an AI-driven virtual receptionist. Through these projects, I have developed practical experience with Python, Scikit-Learn, data analysis, and security tools such as Splunk, Wireshark, and Nmap.

I am particularly interested in working with organizations that operate at the intersection of artificial intelligence, data analytics, and security, and your company’s work strongly aligns with my interests.

I would greatly appreciate the opportunity to contribute to your team and further develop my skills in a real-world environment.

Please find my resume attached for your review.

Thank you for your time and consideration.

Best regards,
Ayush Kumar Singh
B.E Cybersecurity
Chandigarh University

Email: ayushsingh20112004@gmail.com
Phone: +91-8789544614
LinkedIn: https://www.linkedin.com/in/ayush-kumar-singh-b21535290/
"""

# Connect to Gmail SMTP
try:
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    print("Successfully connected to Gmail")
except smtplib.SMTPAuthenticationError:
    print("ERROR: Gmail authentication failed. Check your email and App Password in .env file")
    print("Make sure you have 2FA enabled and are using an App Password (not your regular password)")
    exit(1)
except smtplib.SMTPException as e:
    print(f"ERROR: SMTP connection failed: {e}")
    exit(1)


emails_to_send = 50



emails_to_send = end_index - start_index

try:
    sent_in_this_run = 0
    for index, row in df.iloc[next_index:].iterrows():
        if sent_in_this_run >= max_emails:
            break

        recipient_email = str(row["contact_email"]).strip().lower()
        if recipient_email in sent_emails:
            state["next_index"] = int(index) + 1
            save_state(STATE_FILE, state)
            continue

        msg = EmailMessage()
        msg["Subject"] = "Application for Cybersecurity / AI Security Internship"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = recipient_email
        msg.set_content(message_body)

        # Attach resume
        with open(resume_file, "rb") as f:
            file_data = f.read()
            msg.add_attachment(file_data, maintype="application", subtype="pdf", filename="Ayush_Singh_Resume.pdf")

        try:
            server.send_message(msg)
            print(f"Email sent to {row['company_name']}")
            sent_emails.add(recipient_email)
            state["sent_emails"] = sorted(sent_emails)
            state["next_index"] = int(index) + 1
            save_state(STATE_FILE, state)
            sent_in_this_run += 1

        except Exception as e:
            print(f"Failed for {row['company_name']}: {e}")

        if sent_in_this_run < max_emails:
            time.sleep(DELAY_SECONDS)

    print(f"Run completed. Sent {sent_in_this_run} email(s). Next row: {state['next_index']}")

finally:
    server.quit()
    print("SMTP connection closed")
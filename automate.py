import pandas as pd
import smtplib
import time
import os
import sys
from email.message import EmailMessage
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
    raise ValueError("EMAIL_ADDRESS and EMAIL_PASSWORD must be set in .env file")

df = pd.read_csv("list.csv")

# Command-line arguments for selective email sending
# Usage: python automate.py 10      (sends first 10 emails)
# Usage: python automate.py 5 15    (sends emails from row 5 to 15)
if len(sys.argv) > 1:
    start_index = int(sys.argv[1])
    end_index = int(sys.argv[2]) if len(sys.argv) > 2 else start_index + 1
else:
    start_index = 0
    end_index = len(df)

print(f"Sending emails from row {start_index} to {end_index-1} (Total: {end_index - start_index})")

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
    for index, row in df.iterrows():
        # Skip rows outside the specified range
        if index < start_index or index >= end_index:
            continue
        msg = EmailMessage()
        msg["Subject"] = "Application for Cybersecurity / AI Security Internship"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = row["contact_email"]
        msg.set_content(message_body)

        # Attach resume
        with open(resume_file, "rb") as f:
            file_data = f.read()
            msg.add_attachment(file_data, maintype="application", subtype="pdf", filename="Ayush_Singh_Resume.pdf")

        try:
            server.send_message(msg)
            print(f"Email sent to {row['company_name']}")

        except Exception as e:
            print(f"Failed for {row['company_name']}: {e}")

        time.sleep(120)

finally:
    server.quit()
    print("SMTP connection closed")
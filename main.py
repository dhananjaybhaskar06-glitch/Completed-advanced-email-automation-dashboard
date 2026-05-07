import pandas as pd
import smtplib
import schedule
import time
import logging
import os

from datetime import datetime
from email.message import EmailMessage
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

DRY_RUN = True  # Change to False for real email sending

# Configure logging
logging.basicConfig(
    filename='logs/automation.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Read CSV files
contacts_df = pd.read_csv('data/contacts.csv')
reminders_df = pd.read_csv('data/reminders.csv')

# Load email template
with open('templates/email_template.txt', 'r') as file:
    email_template = file.read()

# Store reports
sent_reports = []
failed_reports = []


def send_email(to_email, subject, message_body):

    try:
        if DRY_RUN:
            print(f"[DRY RUN] Email to {to_email}")
            print(message_body)
            return True

        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = to_email

        msg.set_content(message_body)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)

        return True

    except Exception as e:
        logging.error(f"Failed to send email to {to_email}: {e}")
        return False


def process_reminders():

    print("Processing reminders...")

    for _, reminder in reminders_df.iterrows():

        email = reminder['email']
        reminder_type = reminder['reminder_type']
        reminder_date = reminder['date']

        contact = contacts_df[contacts_df['email'] == email]

        if contact.empty:
            logging.warning(f"Contact not found for {email}")
            continue

        name = contact.iloc[0]['name']

        personalized_message = email_template.format(
            name=name,
            reminder_type=reminder_type,
            reminder_date=reminder_date
        )

        success = send_email(
            to_email=email,
            subject=f"{reminder_type} Reminder",
            message_body=personalized_message
        )

        report_data = {
            'email': email,
            'reminder_type': reminder_type,
            'date': reminder_date,
            'status': 'SUCCESS' if success else 'FAILED',
            'timestamp': datetime.now()
        }

        if success:
            sent_reports.append(report_data)
            logging.info(f"Email sent to {email}")

        else:
            failed_reports.append(report_data)
            logging.error(f"Email failed for {email}")

    generate_reports()


def generate_reports():

    if sent_reports:
        pd.DataFrame(sent_reports).to_csv(
            'outputs/sent_report.csv',
            index=False
        )

    if failed_reports:
        pd.DataFrame(failed_reports).to_csv(
            'outputs/failed_report.csv',
            index=False
        )

    print("Reports generated successfully.")


# Schedule reminder every 1 minute
schedule.every(1).minutes.do(process_reminders)

print("Email Automation System Started...")

while True:
    schedule.run_pending()
    time.sleep(1)
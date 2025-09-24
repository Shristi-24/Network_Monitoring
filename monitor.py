import json
import logging
import time
import schedule
from ping3 import ping
import smtplib
from email.mime.text import MIMEText
import os

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

# Load config
with open("config.json") as f:
    config = json.load(f)

devices = config["devices"]
interval = config["check_interval"]

EMAIL_SENDER = config["email"]["sender"]
EMAIL_PASS = config["email"]["password"]
EMAIL_RECEIVER = config["email"]["receiver"]

# Logging setup
logging.basicConfig(
    filename="logs/network_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

def send_email_alert(device):
    msg = MIMEText(f"⚠️ Alert! {device} is DOWN.")
    msg["Subject"] = "Network Alert"
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASS)
            server.send_message(msg)
        print(f"Email alert sent for {device}")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")

def monitor():
    for device in devices:
        response = ping(device, timeout=2)
        if response:
            status = f"{device} is UP ({round(response, 4)}s)"
            print(status)
            logging.info(status)
        else:
            status = f"{device} is DOWN"
            print(status)
            logging.warning(status)
            send_email_alert(device)

# Run immediately once
monitor()

# Schedule recurring runs (use .minutes for real-world use, .seconds for testing)
schedule.every(interval).seconds.do(monitor)

print("🚀 Network Monitoring started...")

try:
    while True:
        schedule.run_pending()
        time.sleep(1)
except KeyboardInterrupt:
    print("\n🛑 Monitoring stopped by user.")
    logging.info("Monitoring stopped by user.")

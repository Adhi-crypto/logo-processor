import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

load_dotenv()


def send_processed_images(output_paths: dict) -> str:
    """
    Send all 3 processed images as email attachments via Gmail SMTP.
    Reads credentials and recipient from environment variables.
    Returns 'sent' on success, raises exception on failure.
    """
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_APP_PASSWORD")  # Gmail App Password
    recipient_email = os.getenv("RECIPIENT_EMAIL")

    if not all([sender_email, sender_password, recipient_email]):
        raise ValueError(
            "Missing email config. Set SENDER_EMAIL, SENDER_APP_PASSWORD, RECIPIENT_EMAIL in .env"
        )

    # Build email
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = "Processed Logo Output Results"

    body = (
        "Hello,\n\n"
        "Your logo has been processed successfully.\n"
        "Please find the 3 output files attached:\n\n"
        "  1. silhouette.png  — Solid filled shape\n"
        "  2. border.png      — Edge / outline only\n"
        "  3. grayscale.png   — Grayscale version\n\n"
        "Regards,\nLogo Processor Service"
    )
    msg.attach(MIMEText(body, "plain"))

    # Attach each output file
    for label, file_path in output_paths.items():
        filename = os.path.basename(file_path)
        with open(file_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={filename}")
        msg.attach(part)

    # Send via Gmail SMTP
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())

    return "sent"

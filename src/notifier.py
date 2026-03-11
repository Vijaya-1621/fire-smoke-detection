import os
import smtplib
from email.message import EmailMessage

EMAIL_ADDRESS = "vijaya.firealert@gmail.com"
EMAIL_PASSWORD = "hjxh qigk suim fqun"

TO_EMAILS = [
    "vijayathotakura16@gmail.com",
    "vijayash2116@gmail.com",
    "bujjithotakura5256@gmail.com"
]


def send_alert(video_path, accuracy, location_text):

    try:

        msg = EmailMessage()

        msg["Subject"] = "🔥 FIRE EMERGENCY ALERT"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = TO_EMAILS

        body = f"""
Fire detected by CCTV monitoring system.

Confidence: {accuracy:.2f}%
Location: {location_text}

Please respond immediately.
"""

        msg.set_content(body)

        # --------------------------
        # Attach video
        # --------------------------

        with open(video_path, "rb") as f:

            file_data = f.read()
            file_name = os.path.basename(video_path)

        msg.add_attachment(
            file_data,
            maintype="video",
            subtype="avi",
            filename=file_name
        )

        # --------------------------
        # Send email
        # --------------------------

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:

            smtp.starttls()

            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

            smtp.send_message(msg)

        print("📧 Email alert sent successfully")

    except Exception as e:

        print("❌ Email failed:", e)
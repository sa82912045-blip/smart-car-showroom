import os
import json
import urllib.request
import urllib.error
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env", override=True)


def send_notification_email(subject: str, message: str) -> dict:
    api_key = os.getenv("RESEND_API_KEY")
    recipient = os.getenv("NOTIFICATION_EMAIL")

    if not api_key:
        return {"sent": False, "error": "RESEND_API_KEY missing"}

    if not recipient:
        return {"sent": False, "error": "NOTIFICATION_EMAIL missing"}

    payload = {
        "from": "Car Showroom <onboarding@resend.dev>",
        "to": [recipient],
        "subject": subject,
        "text": message
    }

    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "CarShowroom-EmailService/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
            return {"sent": True, "email_id": result.get("id")}

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8")
        return {
            "sent": False,
            "error": f"Resend HTTP {error.code}: {details}"
        }

    except Exception as error:
        return {"sent": False, "error": str(error)}
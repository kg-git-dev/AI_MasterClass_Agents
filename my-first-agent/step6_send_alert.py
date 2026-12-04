"""
STEP 6 - Send yourself an alert   (the agent's ACT part)
Sends a test message to your phone using ntfy (free) or Twilio (real SMS).

Run it:   Windows:  python step6_send_alert.py
          Mac:      python3 step6_send_alert.py
"""
import base64
import urllib.error
import urllib.parse
import urllib.request

import settings


def send_alert(text):
    if settings.ALERT_METHOD == "twilio":
        if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN,
                    settings.TWILIO_FROM_NUMBER, settings.MY_CELL_NUMBER]):
            raise SystemExit("Fill in the Twilio settings (real keys and both phone numbers) in settings.py first.")
        # Twilio: one web request to their "Messages" address = one text message.
        url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
        login = base64.b64encode(f"{settings.TWILIO_ACCOUNT_SID}:{settings.TWILIO_AUTH_TOKEN}".encode()).decode()
        form = urllib.parse.urlencode({"From": settings.TWILIO_FROM_NUMBER, "To": settings.MY_CELL_NUMBER,
                                       "Body": text[:600]}).encode()
        request = urllib.request.Request(url, data=form, headers={"Authorization": "Basic " + login})
    else:
        # ntfy: post a message to your topic; every phone subscribed to it buzzes.
        if not settings.NTFY_TOPIC:
            raise SystemExit("Fill in NTFY_TOPIC in settings.py first.")
        request = urllib.request.Request("https://ntfy.sh/" + urllib.parse.quote(settings.NTFY_TOPIC),
                                         data=text.encode("utf-8"), headers={"Title": "AI Email Agent"})
    urllib.request.urlopen(request, timeout=30).read()


if __name__ == "__main__":
    print(f"\nSending a test alert using {settings.ALERT_METHOD} ...")
    try:
        send_alert("Hello from your AI agent! If you can read this, Step 6 works.")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"The service said no ({e.code}): {e.read().decode()[:300]}")
    print("Sent! Check your phone.\n")

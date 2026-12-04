"""
STEP 6 - Send yourself an alert   (the agent's ACT part)
Sends a test message to your phone using ntfy (free app) or WhatsApp (through Twilio, see Step 10).

Run it:   Windows:  python step6_send_alert.py
          Mac:      python3 step6_send_alert.py
"""
import base64
import json
import urllib.error
import urllib.parse
import urllib.request

import settings

TWILIO_API = "https://api.twilio.com/2010-04-01"


def whatsapp_number(number):
    """Twilio wants WhatsApp numbers written as  whatsapp:+13185551234"""
    number = number.replace("whatsapp:", "").replace(" ", "").replace("-", "").strip()
    return "whatsapp:" + number


def send_whatsapp(text):
    """One web request to Twilio = one WhatsApp message. Returns Twilio's reply (a dict)."""
    missing = [name for name in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "WHATSAPP_FROM", "MY_WHATSAPP_NUMBER")
               if not getattr(settings, name, "")]
    if missing:
        raise SystemExit(f"Fill in {', '.join(missing)} in settings.py first (see Step 10).")
    url = f"{TWILIO_API}/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
    login = base64.b64encode(f"{settings.TWILIO_ACCOUNT_SID}:{settings.TWILIO_AUTH_TOKEN}".encode()).decode()
    form = urllib.parse.urlencode({"From": whatsapp_number(settings.WHATSAPP_FROM),
                                   "To": whatsapp_number(settings.MY_WHATSAPP_NUMBER),
                                   "Body": text[:1500]}).encode()
    request = urllib.request.Request(url, data=form, headers={"Authorization": "Basic " + login})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as e:
        try:
            reply = json.loads(e.read())
        except ValueError:
            reply = {}
        hint = {20003: "the Account SID or Auth Token is wrong",
                21211: "MY_WHATSAPP_NUMBER isn't a valid number (write it like +13185551234)",
                63007: "WHATSAPP_FROM isn't your sandbox number"}.get(reply.get("code"), "")
        raise RuntimeError(f"Twilio said no ({e.code}, error {reply.get('code')}): {reply.get('message')}"
                           + (f"\n  Likely cause: {hint}" if hint else ""))


def send_alert(text):
    if settings.ALERT_METHOD == "whatsapp":
        send_whatsapp(text)
        return
    # ntfy: post a message to your topic; every phone subscribed to it buzzes.
    if not settings.NTFY_TOPIC:
        raise SystemExit("Fill in NTFY_TOPIC in settings.py first.")
    request = urllib.request.Request("https://ntfy.sh/" + urllib.parse.quote(settings.NTFY_TOPIC),
                                     data=text.encode("utf-8"), headers={"Title": "AI Email Agent"})
    urllib.request.urlopen(request, timeout=30).read()


def format_alert(email, decision):
    """Turn the AI's decision into the message you'll read on your phone."""
    return (f"*AI Email Agent* - {str(decision.get('urgency', '')).upper()} urgency\n"
            f"{decision.get('summary')}\n\n"
            f"From: {email['from']}\n"
            f"Subject: {email['subject']}\n"
            f"Why: {decision.get('reason')}")


if __name__ == "__main__":
    print(f"\nSending a test alert using {settings.ALERT_METHOD} ...")
    try:
        send_alert("Hello from your AI agent! If you can read this, Step 6 works.")
    except (RuntimeError, urllib.error.URLError) as problem:
        raise SystemExit(f"Problem: {problem}")
    print("Sent! Check your phone.")
    if settings.ALERT_METHOD == "whatsapp":
        print("(Nothing on WhatsApp? Run Step 10 - it tracks the message and explains why.)")
    print()

"""
STEP 10 (BONUS) - Your agent, now on WhatsApp
The same agent as Step 7: it watches your inbox, the AI judges every new email against your
rules, and when one matters it sends the alert to your WhatsApp (through Twilio) instead of ntfy.

Before running: join the Twilio WhatsApp Sandbox from your phone and fill in the STEP 10
section of settings.py (the guide shows how).

Run it:   Windows:  python step10_whatsapp_agent.py
          Mac:      python3 step10_whatsapp_agent.py
Stop it:  press Ctrl + C
"""
import base64
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import settings
from step4_judge_email import judge                                   # THINK
from step5_read_inbox import emails_after, newest_uid                 # PERCEIVE
from step6_send_alert import TWILIO_API, format_alert, send_whatsapp, whatsapp_number   # ACT (WhatsApp)

MEMORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_memory.json")

WHY_IT_FAILED = {
    63015: "your phone isn't in the sandbox any more (3 days passed?). Send your join code to the sandbox again.",
    63016: "more than 24 hours since you last messaged the sandbox. Send 'hi' to the sandbox on WhatsApp.",
    63007: "WHATSAPP_FROM in settings.py isn't your sandbox number.",
    63003: "MY_WHATSAPP_NUMBER doesn't seem to have WhatsApp.",
}


# ------------------------------------------------------------ memory (same as Step 7)
def remember(last_uid):                                               # REMEMBER
    with open(MEMORY_FILE, "w") as f:
        json.dump({"last_uid": last_uid}, f)


def recall():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE) as f:
            return json.load(f)["last_uid"]
    return None


def log(text):
    print(f"[{datetime.now():%H:%M:%S}] {text}", flush=True)


# ------------------------------------------------------------ asking Twilio questions (GET)
def twilio_get(path, params=None):
    url = f"{TWILIO_API}/Accounts/{settings.TWILIO_ACCOUNT_SID}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    login = base64.b64encode(f"{settings.TWILIO_ACCOUNT_SID}:{settings.TWILIO_AUTH_TOKEN}".encode()).decode()
    request = urllib.request.Request(url, headers={"Authorization": "Basic " + login})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def hours_since_you_messaged_the_sandbox():
    """WhatsApp only lets the agent message you within 24 hours of YOUR last message to the sandbox."""
    reply = twilio_get("Messages.json", {"From": whatsapp_number(settings.MY_WHATSAPP_NUMBER),
                                         "To": whatsapp_number(settings.WHATSAPP_FROM), "PageSize": 1})
    messages = reply.get("messages", [])
    if not messages or not messages[0].get("date_sent"):
        return None
    return (datetime.now(timezone.utc) - parsedate_to_datetime(messages[0]["date_sent"])).total_seconds() / 3600


def delivery_result(sid):
    """Follow a message for up to ~20 seconds. Returns 'delivered', a reason it failed, or 'on its way'."""
    for _ in range(10):
        msg = twilio_get(f"Messages/{sid}.json")
        if msg["status"] in ("delivered", "read"):
            return "delivered"
        if msg["status"] in ("failed", "undelivered"):
            code = msg.get("error_code")
            return f"NOT delivered (error {code}): " + WHY_IT_FAILED.get(code, f"see twilio.com/docs/errors/{code}")
        time.sleep(2)
    return "on its way"


# ------------------------------------------------------------ start-up checks
missing = [n for n in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "WHATSAPP_FROM", "MY_WHATSAPP_NUMBER")
           if not getattr(settings, n, "")]
if missing:
    raise SystemExit(f"Fill in {', '.join(missing)} in settings.py first (Step 10, part D in the guide).")

try:
    hours = hours_since_you_messaged_the_sandbox()
except urllib.error.HTTPError as e:
    raise SystemExit(f"Twilio said no ({e.code}). If it's 401, the Account SID or Auth Token is wrong.")
if hours is None:
    raise SystemExit("No message from your phone to the sandbox yet. On WhatsApp, send your join code to "
                     f"{settings.WHATSAPP_FROM} first.")
if hours >= 24:
    log(f"WARNING: you last messaged the sandbox {hours:.0f} hours ago, so WhatsApp will block alerts.")
    log(f"         Send 'hi' to {settings.WHATSAPP_FROM} on WhatsApp now. The agent keeps running.")
else:
    log(f"WhatsApp window open for {24 - hours:.1f} more hours (send the sandbox 'hi' to reset it to 24).")

last_uid = recall()
if last_uid is None:
    last_uid = newest_uid()   # first run: skip old emails, only watch new ones
    remember(last_uid)

log(f"Agent started. Brain: {settings.MODEL}. Watching {settings.EMAIL_ADDRESS}. Alerts go to WhatsApp.")
log(f"Checking every {settings.CHECK_EVERY_SECONDS} seconds. Send yourself an email to test! (Ctrl+C to stop)")

# ------------------------------------------------------------ the agent loop
while True:
    try:
        for e in emails_after(last_uid):                              # 1. PERCEIVE - any new email?
            decision = judge(e)                                       # 2. THINK    - does it match my rules?
            if decision["alert"]:                                     # 3. ACT      - message my WhatsApp
                reply = send_whatsapp(format_alert(e, decision))
                log(f"WHATSAPP SENT  \"{e['subject']}\" - {decision.get('reason')}")
                log(f"               {delivery_result(reply['sid'])}")
            else:
                log(f"ignored        \"{e['subject']}\" - {decision.get('reason')}")
            last_uid = e["uid"]
            remember(last_uid)                                        # 4. REMEMBER - don't check it twice
    except KeyboardInterrupt:
        break
    except Exception as problem:
        log(f"Problem: {problem}  (will try again)")
    try:
        time.sleep(settings.CHECK_EVERY_SECONDS)                      # wait, then repeat
    except KeyboardInterrupt:
        break

log("Agent stopped. Bye!")

"""
STEP 7 - Put it together: YOUR AGENT
Perceive (step 5) -> Think (step 4) -> Act (step 6) -> Remember -> wait -> repeat.

Run it:   Windows:  python step7_agent.py
          Mac:      python3 step7_agent.py
Stop it:  press Ctrl + C
"""
import json
import os
import time
from datetime import datetime

import settings
from step4_judge_email import judge          # THINK
from step5_read_inbox import emails_after, newest_uid   # PERCEIVE
from step6_send_alert import send_alert      # ACT

MEMORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_memory.json")


def remember(last_uid):                     # REMEMBER
    with open(MEMORY_FILE, "w") as f:
        json.dump({"last_uid": last_uid}, f)


def recall():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE) as f:
            return json.load(f)["last_uid"]
    return None


def log(text):
    print(f"[{datetime.now():%H:%M:%S}] {text}", flush=True)


last_uid = recall()
if last_uid is None:
    last_uid = newest_uid()   # first run: skip old emails, only watch new ones
    remember(last_uid)

log(f"Agent started. Brain: {settings.MODEL}. Watching {settings.EMAIL_ADDRESS}.")
log(f"Checking every {settings.CHECK_EVERY_SECONDS} seconds. Send yourself an email to test! (Ctrl+C to stop)")

while True:
    try:
        for e in emails_after(last_uid):                                  # 1. PERCEIVE
            decision = judge(e)                                           # 2. THINK
            if decision["alert"]:                                         # 3. ACT
                send_alert(f"[{decision.get('urgency', '').upper()}] {decision.get('summary')}\n"
                           f"From: {e['from']}\nSubject: {e['subject']}")
                log(f"ALERT SENT  \"{e['subject']}\" - {decision.get('reason')}")
            else:
                log(f"ignored     \"{e['subject']}\" - {decision.get('reason')}")
            last_uid = e["uid"]
            remember(last_uid)                                            # 4. REMEMBER
    except KeyboardInterrupt:
        break
    except Exception as problem:
        log(f"Problem: {problem}  (will try again)")
    try:
        time.sleep(settings.CHECK_EVERY_SECONDS)                          # wait, then repeat
    except KeyboardInterrupt:
        break

log("Agent stopped. Bye!")

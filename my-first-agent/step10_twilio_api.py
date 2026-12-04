"""
STEP 10 (BONUS) - Talk to a real API: Twilio
An API is how one program asks another program to do something over the internet.
This little explorer shows you every request we send to Twilio and every reply we get back.

Run it:   Windows:  python step10_twilio_api.py
          Mac:      python3 step10_twilio_api.py
"""
import base64
import json
import time
import urllib.error
import urllib.parse
import urllib.request

import settings

API = "https://api.twilio.com/2010-04-01"   # the date is Twilio's API version - unchanged since 2010!
MAGIC_FROM = "+15005550006"                 # Twilio's pretend "From" number for test credentials

MEANING = {200: "OK - here is what you asked for", 201: "Created - your message was accepted",
           400: "Bad Request - something in what you sent is wrong", 401: "Unauthorized - wrong ID or password",
           403: "Forbidden - these keys aren't allowed to do that", 404: "Not Found - no such thing",
           429: "Too Many Requests - slow down", 500: "Server Error - Twilio's problem, try again"}

last_sid = None


def call_api(method, path, sid, token, fields=None, show=True):
    """Send ONE request to Twilio and print exactly what went out and what came back."""
    url = f"{API}/Accounts/{sid}/{path}"
    data = urllib.parse.urlencode(fields).encode() if fields else None
    key = base64.b64encode(f"{sid}:{token}".encode()).decode()
    request = urllib.request.Request(url, data=data, method=method, headers={"Authorization": "Basic " + key})

    if show:
        print("\n----------------------------- REQUEST (what we send) -----------------------------")
        print(f"  {method} {url}")
        print(f"  Login   : {sid[:6]}...  + your secret token (sent scrambled, over HTTPS)")
        for k, v in (fields or {}).items():
            print(f"  {k:<8}: {v}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status, body = response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as e:
        status = e.code
        try:
            body = json.loads(e.read() or b"{}")
        except ValueError:
            body = {}
    if show:
        print("----------------------------- RESPONSE (what comes back) -------------------------")
        print(f"  Status code: {status}  ({MEANING.get(status, 'see a list of HTTP status codes')})")
        if status < 300:
            for k in ("sid", "status", "from", "to", "body", "price", "price_unit", "error_code"):
                if k in body:
                    print(f"  {k:<11}: {body[k]}")
        else:
            print(f"  Twilio error code : {body.get('code')}")
            print(f"  Message           : {body.get('message')}")
            if body.get("more_info"):
                print(f"  Learn more        : {body.get('more_info')}")
        print("-----------------------------------------------------------------------------------")
    return status, body


def need(*names):
    missing = [n for n in names if not getattr(settings, n, "")]
    if missing:
        print(f"\n  First fill in {', '.join(missing)} in settings.py (and save it).")
        return False
    return True


def show_curl():
    if not need("TWILIO_TEST_ACCOUNT_SID", "TWILIO_TEST_AUTH_TOKEN"):
        return
    sid, token = settings.TWILIO_TEST_ACCOUNT_SID, settings.TWILIO_TEST_AUTH_TOKEN
    print("\nCopy this whole line, then press q to quit, paste it, and press Enter:\n")
    print(f'curl -X POST {API}/Accounts/{sid}/Messages.json '
          f'--data-urlencode "From={MAGIC_FROM}" --data-urlencode "To=+13185551234" '
          f'--data-urlencode "Body=Hello from curl" -u {sid}:{token}')
    print("\n(On Windows, select it with the mouse and press Enter to copy. On a Mac, select it and press Cmd+C.)")


def practice_send():
    if need("TWILIO_TEST_ACCOUNT_SID", "TWILIO_TEST_AUTH_TOKEN"):
        call_api("POST", "Messages.json", settings.TWILIO_TEST_ACCOUNT_SID, settings.TWILIO_TEST_AUTH_TOKEN,
                 {"From": MAGIC_FROM, "To": "+13185551234", "Body": "Practice text - nothing is really sent"})
        print("  Test keys pretend to send. A real send would now travel to the phone company.")


def practice_errors():
    if not need("TWILIO_TEST_ACCOUNT_SID", "TWILIO_TEST_AUTH_TOKEN"):
        return
    print("\nTwilio's 'magic' test numbers always produce the same error - perfect for learning:")
    cases = [("+15005550001", "an invalid phone number"),
             ("+15005550002", "a number Twilio can't route to"),
             ("+15005550009", "a number that can't receive texts (e.g. a landline)")]
    for to, what in cases:
        status, body = call_api("POST", "Messages.json", settings.TWILIO_TEST_ACCOUNT_SID,
                                settings.TWILIO_TEST_AUTH_TOKEN,
                                {"From": MAGIC_FROM, "To": to, "Body": "test"}, show=False)
        print(f"\n  Texting {what} ({to})")
        print(f"     -> status {status}, Twilio error {body.get('code')}: {body.get('message')}")
    print("\n  Every error has a code. Look any code up at  twilio.com/docs/errors")


def wrong_password():
    sid = settings.TWILIO_TEST_ACCOUNT_SID or settings.TWILIO_ACCOUNT_SID
    if not sid:
        print("\n  Fill in TWILIO_TEST_ACCOUNT_SID in settings.py first.")
        return
    print("\nSending a request with the RIGHT account ID but a WRONG secret token...")
    call_api("POST", "Messages.json", sid, "this-is-not-my-token",
             {"From": MAGIC_FROM, "To": "+13185551234", "Body": "hi"})
    print("  The 'bouncer' checked the key and refused. That's how APIs protect your account.")


def real_send():
    global last_sid
    if not need("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER", "MY_CELL_NUMBER"):
        return
    status, body = call_api("POST", "Messages.json", settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN,
                            {"From": settings.TWILIO_FROM_NUMBER, "To": settings.MY_CELL_NUMBER,
                             "Body": "Hello! This text came from YOUR code, through the Twilio API."})
    if status < 300:
        last_sid = body["sid"]
        print(f"\n  Twilio gave your message an ID: {last_sid}")
        print("  Now we'll ask Twilio 'how is my message doing?' a few times...")
        track(last_sid)


def track(sid_of_message):
    for _ in range(5):
        time.sleep(3)
        status, body = call_api("GET", f"Messages/{sid_of_message}.json", settings.TWILIO_ACCOUNT_SID,
                                settings.TWILIO_AUTH_TOKEN, show=False)
        if status >= 300:
            print(f"  Could not check: {body.get('message')}")
            return
        print(f"  GET .../Messages/{sid_of_message[:10]}...   ->   status: {body.get('status')}"
              f"   price: {body.get('price')} {body.get('price_unit') or ''}")
        if body.get("status") in ("delivered", "undelivered", "failed"):
            if body.get("error_code"):
                print(f"  Error code {body['error_code']} - look it up at twilio.com/docs/errors")
            return
    print("  (Still on its way - run option 5 again in a moment.)")


def check_message():
    if not need("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN"):
        return
    sid_of_message = input(f"\n  Message ID (press Enter for {last_sid}): ").strip() or last_sid
    if sid_of_message:
        call_api("GET", f"Messages/{sid_of_message}.json", settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)


MENU = """
================  TWILIO API EXPLORER  ================
 PRACTICE (test keys - free, nothing is really sent)
   c   Show me a curl command to run by hand
   1   Send a practice text from Python
   2   Make it fail on purpose (magic numbers)
   3   Use a wrong password on purpose
 REAL (trial keys - your phone buzzes)
   4   Send a real text and watch its status change
   5   Check on a message by its ID
   q   Quit
======================================================="""

if __name__ == "__main__":
    actions = {"c": show_curl, "1": practice_send, "2": practice_errors, "3": wrong_password,
               "4": real_send, "5": check_message}
    while True:
        print(MENU)
        choice = input("Choose: ").strip().lower()
        if choice == "q":
            break
        if choice in actions:
            try:
                actions[choice]()
            except urllib.error.URLError as e:
                print(f"\n  Could not reach Twilio - check your internet. ({e.reason})")
        input("\n(press Enter for the menu)")

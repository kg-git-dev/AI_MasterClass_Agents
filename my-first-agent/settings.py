# =============================================================================
#  settings.py - THE ONLY FILE YOU NEED TO EDIT
#
#  Fill in each section when the guide tells you to. Keep the quote marks "  ".
#  Save the file (Ctrl+S on Windows, Cmd+S on Mac) after every change.
# =============================================================================


# ---------------------------------------------------------------- STEP 3
# Which AI "brain" to use. Step 1 tells you which one fits your computer.
# Options: "llama3.2:3b" (most people)   "llama3.1:8b" (strong computers)   "llama3.2:1b" (last resort)
MODEL = "llama3.2:3b"


# ---------------------------------------------------------------- STEP 4
# Your rules, in plain English. This is the agent's "job description".
RULES = """
Text me when:
- A customer is very upset, angry, threatens to leave, or asks for a refund.
- I receive an invoice or bill for MORE than $500.
Do NOT text me for:
- Mild suggestions, thank-you notes, newsletters, or promotions.
"""

# Write your own test email here. Step 4 checks it against your rules.
MY_TEST_EMAIL = {
    "from": "Pat Jones <pat@example.com>",
    "subject": "Where is my order??",
    "body": "I paid for express shipping two weeks ago and still have nothing. "
            "This is ridiculous. Refund me or I'm disputing the charge.",
}


# ---------------------------------------------------------------- STEP 5
# The inbox your agent watches. Use a Gmail APP PASSWORD (16 letters), not your normal password.
EMAIL_ADDRESS = ""          # e.g. "mybakery.alerts@gmail.com"
EMAIL_APP_PASSWORD = ""     # e.g. "abcd efgh ijkl mnop"
IMAP_SERVER = "imap.gmail.com"   # Yahoo: "imap.mail.yahoo.com"   iCloud: "imap.mail.me.com"


# ---------------------------------------------------------------- STEP 6
# How the agent reaches you: "ntfy" (free phone app) or "twilio" (real SMS - see Step 10 below).
ALERT_METHOD = "ntfy"

NTFY_TOPIC = ""             # the hard-to-guess topic name you subscribed to in the ntfy app


# ---------------------------------------------------------------- STEP 7
CHECK_EVERY_SECONDS = 60    # how often the agent looks for new email


# ---------------------------------------------------------------- STEP 10 (BONUS) - Twilio
# Practice keys: free, nothing is really sent. Twilio Console: Admin > Account management >
# API keys & tokens > Test credentials.
TWILIO_TEST_ACCOUNT_SID = ""    # starts with AC...
TWILIO_TEST_AUTH_TOKEN = ""

# Real keys (free trial works): shown on your Twilio Console home page.
TWILIO_ACCOUNT_SID = ""     # starts with AC...
TWILIO_AUTH_TOKEN = ""
TWILIO_FROM_NUMBER = ""     # your Twilio number, e.g. "+13185550000"
MY_CELL_NUMBER = ""         # your phone, e.g. "+13185551234" (must be verified on a trial account)

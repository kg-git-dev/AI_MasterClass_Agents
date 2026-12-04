"""
STEP 3 - Talk to the brain from code
Your code sends a question to the AI running on your laptop, and prints the answer
plus how fast your computer "wrote" it.

Run it:   Windows:  python step3_ask_the_model.py
          Mac:      python3 step3_ask_the_model.py
"""
import json
import urllib.request

import settings

# Ollama runs a tiny private website on your own computer at this address.
# Our code talks to the AI the same way your browser talks to a website.
OLLAMA = "http://127.0.0.1:11434/api/chat"


def ask(question, system_message="You are a helpful assistant. Keep answers short.", json_only=False):
    """Send one question to the AI and return (answer_text, stats)."""
    request = {
        "model": settings.MODEL,
        "messages": [
            {"role": "system", "content": system_message},   # the AI's standing instructions
            {"role": "user", "content": question},           # what we are asking right now
        ],
        "stream": False,
        "options": {"temperature": 0},   # 0 = no "creativity": same question, same answer
    }
    if json_only:
        request["format"] = "json"       # force the answer into a fixed, machine-readable shape

    data = json.dumps(request).encode()
    http = urllib.request.Request(OLLAMA, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(http, timeout=600) as response:
        reply = json.loads(response.read())
    return reply["message"]["content"], reply


if __name__ == "__main__":
    print(f"\nYour AI brain: {settings.MODEL}")
    question = input("Ask it anything (or just press Enter for a sample question): ").strip()
    if not question:
        question = "Give me 3 short tips for keeping customers happy at a small bakery."

    print("\nThinking...\n")
    try:
        answer, stats = ask(question)
    except Exception as e:
        print("Could not reach the AI:", e)
        print("Is Ollama running? Did you download this model in Step 2?  (ollama pull " + settings.MODEL + ")")
        raise SystemExit(1)

    print(answer)

    # ---- Speed report (Ollama measures time in nanoseconds = billionths of a second)
    load = stats.get("load_duration", 0) / 1e9
    words = stats.get("eval_count", 0)
    secs = stats.get("eval_duration", 1) / 1e9
    print("\n--------------------------------------------------")
    print(f"  Loading the brain into memory : {load:.1f} seconds  (much faster the 2nd time!)")
    print(f"  Writing speed                 : {words / secs:.0f} tokens per second")
    print(f"                                  (a token is about 3/4 of a word; people read about 5 words/sec)")
    print("--------------------------------------------------\n")

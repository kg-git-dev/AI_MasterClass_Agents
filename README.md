# v2: Follow-along version (build it step by step)

The `email-agent` folder (v1) is the finished app. **v2 teaches the same agent one piece at a time.** Each step is a small script that works on its own. Step 0 is a no-code warm-up: install Ollama and chat with `gemma3:1b` (0.8 GB, runs on almost any computer). By step 7 the pieces snap together into the agent. Step 9 hands participants over to v1, and bonus step 10 connects Twilio in detail (in class if there's time, otherwise at home).

## What to share with participants
| File | How to share |
|---|---|
| `guide.html` | The step-by-step guide. Send the file, or share the published link. It opens in any browser and remembers each person's progress and Windows/Mac choice. |
| `my-first-agent.zip` | The scripts they run (the guide is included inside it too). Share it by Drive/OneDrive link or USB stick. |

## What's inside `my-first-agent/`
| File | Step | Agent part |
|---|---|---|
| `settings.py` | all | The only file participants edit: model, rules, email, alerts |
| `step1_check_computer.py` | 1 | Identifies the computer type (NVIDIA/AMD/Intel graphics, Apple M-chip, Intel Mac, Snapdragon, low memory, 32-bit) and suggests llama3.2:3b (most people), llama3.1:8b (strong machines) or llama3.2:1b (last resort); warns about low free memory or disk |
| (Ollama commands in the guide) | 0, 2 | Step 0: install Ollama, `ollama run gemma3:1b`. Step 2: `ollama pull` the brain Step 1 picked, compare it with gemma3:1b |
| `step3_ask_the_model.py` | 3 | Asks the model a question from code and reports speed |
| `step4_judge_email.py` | 4 | **Think**: rules plus email in, alert decision out |
| `step5_read_inbox.py` | 5 | **Perceive**: read-only inbox, lists the 5 newest emails |
| `step6_send_alert.py` | 6 | **Act**: ntfy push or Twilio SMS |
| `step7_agent.py` | 7 | **Remember + loop**: imports steps 4–6 and runs forever |
| `step10_twilio_api.py` | 10 (bonus) | Menu-driven Twilio API explorer: prints a ready curl command, practice sends with free test keys, deliberate errors (magic numbers, wrong token), a real send with status tracking |

No extra packages are needed. Everything uses Python's built-in libraries plus Ollama.

## Timeline (4 hours)
**First half (instructor drives):** welcome and live demo, Step 0 chatbot, then Steps 1–8 on the projector. **Second half (hands-on):** participants install Ollama and Python, run Step 0 and Step 1, download their recommended brain, and work forward at their own pace while you help one-on-one. Bonus Step 10 (Twilio, about 40 min) in class if time allows; it's written in full for doing at home. The guide no longer shows a timeline to participants.

## Before class
- Edit `guide.html` or any script, then run `python v2/make_zip.py` to rebuild the zip. It refuses to build if a password is filled in `settings.py`.
- The pre-class email in `Instructor/02_Prep_Checklist_and_PreClass_Email.md` still applies. For v2, ask people to do **Step 0 and Step 2's download** at home.

## Tested (Windows, 2026-12-02)
Steps 1, 3 and 4 ran against local Ollama: all 6 judgments were correct, including the sneaky email. Steps 5 and 7 ran against a simulated mailbox: old mail was skipped, the angry email alerted, the mild one was ignored, and the memory file was saved. Step 10's explorer was checked with one real call to Twilio (fake account → 401 / error 20003, parsed correctly), and its other options against a simulated server. Not yet tested: a real Gmail login, real ntfy sends, a real Twilio send with your test and trial keys, and running on a Mac.

**Twilio prep:** sign up for a trial yourself, try every menu option in `step10_twilio_api.py`, and ask participants who want the bonus to create a Twilio account before class.

## Model choices (tested 2026-12-02)
Each model judged the 10 sample emails against two rule sets (20 decisions). The speed is with 4 processor cores and no graphics card, roughly a laptop.

| Model | Download | Correct | Sec/email, no graphics card | Verdict |
|---|---|---|---|---|
| gemma3:1b | 0.8 GB | 7/20 | ~3 | Not for the agent (alerts on almost everything), but it's the Step 0 chatbot: fluent, ~39 tokens/sec on 4 CPU cores |
| llama3.2:1b | 1.3 GB | 13/20 | ~3 | Last resort only (under 6 GB of memory) |
| **llama3.2:3b** | 2.0 GB | 19/20 | ~3 | **Default for most laptops** |
| gemma3:4b | 3.3 GB | 18/20 | ~8 | Rejected: fell for the prompt-injection email, slower than 3b |
| **llama3.1:8b** | 4.9 GB | 20/20 | ~9 | **NVIDIA 6 GB+ or Apple M-chip 16 GB+** |
| gemma3:12b | 8.1 GB | 20/20 | ~28 | Rejected: too big and slow for class |

Note: the v1 app (`email-agent/app/hardware.py`) still uses its original menu (including 1b and gemma3:12b). It was left untouched on purpose.

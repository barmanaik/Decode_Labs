# Password Strength Analyzer

**DecodeLabs Industrial Training Kit — Cyber Security, Project 1 (Batch 2026)**

A Flask web app that classifies a password as **weak / medium / strong**
using pure string-handling and conditional logic — no hashing, no
network calls, no external APIs. It's the "defensive logic" milestone
that precedes the hashing & encryption track (Project 2).

## Features

- **Baseline policy check** — length, uppercase, lowercase, digit, symbol.
- **Pattern detection** — repeated runs (`aaa`), sequences (`abcd`,
  `1234`), and keyboard walks (`qwerty`, `asdf`).
- **Dictionary word detection** — flags plain-word passwords.
- **Known-leaked password detection** — checked with a constant-time
  comparison (`hmac.compare_digest`) so the check itself doesn't
  introduce a timing side-channel.
- **Entropy estimate** — pool-size based Shannon entropy in bits, plus a
  human-readable estimated offline crack time.
- **Actionable recommendations** — ordered by security impact.
- **Live, single-page UI** — no page reloads; results update as you type.
- **No plaintext persistence** — logs and saved reports only ever see a
  masked preview of the password (e.g. `T***********Q`).

## Project structure

```
app/
├── security/        # policy, pattern, dictionary, and leak checks
├── services/         # entropy, scoring, recommendations, reporting, orchestration
├── utils/             # logging, masking, cached file loading
├── templates/        # index.html
└── static/            # css/js for the UI
docs/                  # architecture, threat model, secure-coding notes
tests/                 # pytest suite for policy, entropy, scoring, and the API
```

See `docs/architecture.md` for the full module map and the IPO
(Input → Process → Output) model this codebase follows.

## Getting started

```bash
# 1. Create and activate a virtual environment (optional but recommended)
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy the environment template
cp .env.example .env

# 4. Run the app
python run.py
```

Then open **http://127.0.0.1:5000** and start typing a password.

## Running tests

```bash
pip install pytest   # already in requirements.txt
pytest tests/ -v
```

The suite covers:
- `test_policy.py` — length and character-class rules.
- `test_entropy.py` — entropy scales correctly with length and pool size.
- `test_scoring.py` — end-to-end strength classification, including the
  leaked-password force-fail path.
- `test_api.py` — the Flask HTTP layer (`/`, `/api/health`, `/api/analyze`).

## API

### `POST /api/analyze`

```json
// Request
{ "password": "Tr@ck-Zephyr-91!Q" }
```

```json
// Response (200)
{
  "strength": "strong",
  "score": 80.0,
  "policy": { "length_ok": true, "has_upper": true, "...": "..." },
  "pattern": { "has_repeated_run": false, "...": "..." },
  "dictionary": { "contains_dictionary_word": false, "...": "..." },
  "leak": { "is_leaked": false, "matched_entry": null },
  "entropy": { "bits": 111.69, "pool_size": 95, "estimated_crack_time": "..." },
  "recommendations": ["Great work -- no weaknesses detected in this password."]
}
```

Passwords over 128 characters or non-string payloads return `400`.

### `GET /api/health`

Returns `{"status": "ok"}` — useful for uptime checks.

## Design notes

The UI borrows its visual language directly from this project's own
training deck: a dark "blueprint" aesthetic, corner crosshair marks on
each panel, and a monospace type system (JetBrains Mono) for anything
that reads as data or a label, paired with Inter for body copy.

## Security posture

Read `docs/threat_model.md` before extending this project — it lists
what's explicitly in scope (weak-password detection, timing-safe
comparisons, no plaintext logging) and what's deliberately deferred to
Project 2 (hashing, storage, transport security).

## Contact

📞 +91 89330 06408 · ✉ decodelabs.tech@gmail.com
🌐 www.decodelabs.tech · 📍 Greater Lucknow, India

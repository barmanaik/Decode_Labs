# Threat Model

This document lists the threats this analyzer is designed to resist —
and the ones it deliberately does **not** try to solve, because Project 1
is validation logic, not storage or transport security (that's Project 2).

## In scope

### 1. Weak / guessable passwords reaching storage
The core purpose of this tool. Mitigated by:
- Baseline policy (`password_policy.py`) — length + character variety.
- Pattern detection (`pattern_checker.py`) — keyboard walks, runs, sequences.
- Dictionary detection (`dictionary_checker.py`) — plain words.
- Leak detection (`leak_checker.py`) — known-breached credential matching.

Verizon's DBIR figure quoted in the training deck — the large majority
of hacking-related breaches trace back to weak or stolen credentials —
is the entire justification for this project existing.

### 2. Timing side-channels during comparison
Any code path that compares a candidate string against a secret
byte-by-byte can leak information through response latency: a
mismatch on character 1 returns faster than a mismatch on character 10,
and an attacker who can measure that difference can reconstruct the
secret one character at a time.

Mitigation: `leak_checker.py` uses `hmac.compare_digest` for the final
equality check, which runs in constant time regardless of where the
strings diverge. This matters more once Project 2 introduces hashed
credential storage and constant-time verification becomes load-bearing,
but the habit starts here.

### 3. Plaintext leaking into logs or reports
Mitigation: `utils/helpers.mask_password` is the only approved way a
password touches a log line (see `services/analysis_service.py`, which
masks before every log call) or a persisted report
(`services/report_service.py` never stores the raw string).

## Explicitly out of scope for Project 1

### Data lingering in RAM
Python strings are immutable — `password = password.replace(...)` does
not overwrite the original memory, it allocates a new string and leaves
the old one for the garbage collector. That means a plaintext password
can persist in the process's heap for an unpredictable amount of time
after use, which is exactly the mechanism RAM-scraping malware (e.g.
BlackPOS-style attacks referenced in the training deck) targets.

This analyzer does not attempt to solve that — doing so properly needs
either a language with explicit memory zeroing or careful use of
mutable byte buffers, and it's a distraction from the string-handling
and conditional-logic goals of Project 1. It's flagged here so the next
milestone (hashing & encryption) inherits the awareness, not the
problem.

### Transport security
This is a local Flask app for a training exercise. It does not set up
TLS, CSRF tokens, or rate limiting. A production deployment of anything
resembling this analyzer would need all three.

### Storage security
Project 1 never hashes or stores a password anywhere. That's the
explicit boundary the deck draws for Project 2: "You cannot hash what
is weak. Filter entropy before Argon2id." Validate first, encrypt
second — never the other way around.

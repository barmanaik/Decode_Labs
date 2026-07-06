# Secure Coding Notes

## The Gatekeeper Rule

> Validation before encryption. You cannot hash what is weak.

This project is the gate, not the vault. Nothing here computes a hash
or writes credentials to durable storage — that's explicitly deferred
to Project 2. The job here is to refuse weak input *before* it's ever
worth protecting cryptographically. Doing it in the other order (hash
first, judge quality later) means you've already spent the expensive
cryptographic work on a password that should have been rejected.

## Pythonic elegance over manual loops

Prefer built-ins that short-circuit and run in optimized C over
hand-rolled `for` loops with a `found` flag:

```python
# Avoid — verbose, and doesn't short-circuit as clearly
found = False
for char in password:
    if char.isdigit():
        found = True
        break

# Prefer — same result, short-circuits on first match,
# and reads as a single intent rather than a state machine
has_digit = any(char.isdigit() for char in password)
```

Every character-class check in `password_policy.py` follows this
pattern.

## Constant-time comparison for secret-adjacent checks

Whenever a comparison's *timing* could reveal something about a secret
value, use `hmac.compare_digest` instead of `==`. See
`leak_checker.py` and `utils/helpers.constant_time_equals`.

## Never log or persist raw passwords

Every log call and every persisted report in this codebase goes through
`utils/helpers.mask_password` first. If you add a new log statement
that touches the password variable directly, that's a bug — mask it.

## Fail closed, not open

`ScoringService` treats a leaked-password match as an automatic score
of zero, regardless of how "complex" the string otherwise looks. A
password that's on a breach list is unsafe by definition; no amount of
accidental character variety changes that.

## What's next: Project 2

The next milestone in the DecodeLabs track moves from validation to
storage: hashing accepted passwords with a memory-hard algorithm
(Argon2id), never storing plaintext, and applying the same
constant-time discipline to verification. This project's `PolicyResult`
/ score gate is designed to be the pre-check that runs immediately
before that hashing step.

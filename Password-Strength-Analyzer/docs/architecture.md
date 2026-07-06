# Architecture — The Logic Skeleton

## IPO model

Every password analysis follows the same three-stage pipeline the
training deck calls the "Logic Skeleton":

```
INPUT                    PROCESS                       OUTPUT
-----                    -------                       ------
raw password string  ->  security/ + services/ layer -> risk classification
                          (policy, pattern, dictionary,   (weak / medium / strong)
                           leak, entropy, scoring)        + score + recommendations
```

The whole pipeline is a linear scan over the input string — **O(n)** —
never quadratic or worse. No stage re-reads the password more times
than necessary, and none of them call out to a network service.

## Module map

```
app/
├── security/            # pure validation — no state, no I/O beyond
│   │                      read-only reference files
│   ├── constants.py         shared thresholds & weights
│   ├── password_policy.py   length + character-class rules
│   ├── pattern_checker.py   repeats / sequences / keyboard walks
│   ├── dictionary_checker.py plain-word detection
│   └── leak_checker.py      known-breached password lookup
│
├── services/            # orchestration & derived metrics
│   ├── entropy_service.py       pool-size based entropy + crack time
│   ├── scoring_service.py       combines everything into one score
│   ├── recommendation_service.py human-readable fix-it list
│   ├── report_service.py        assembles + optionally persists a report
│   └── analysis_service.py      the single entry point routes.py calls
│
├── utils/               # cross-cutting helpers
│   ├── file_loader.py    cached reads of static reference data
│   ├── helpers.py        masking, constant-time compare, clamp
│   └── logger.py         rotating file logger (never logs plaintext)
│
├── routes.py            # thin Flask HTTP layer
├── templates/index.html # single-page analyzer UI
└── static/               # css/js for the UI
```

## Why this split

`security/` never imports from `services/` — the low-level checks don't
know or care how they'll be combined into a score. `services/` composes
those checks. `routes.py` only knows about `AnalysisService.analyze()`.
That means each layer is testable in isolation (see `tests/`), and
swapping the scoring formula, or adding a Project-2 hashing step,
doesn't require touching the validation logic at all.

## Complexity budget

| Stage                | Complexity | Notes                                   |
|-----------------------|-----------|------------------------------------------|
| Policy checks         | O(n)      | 4 independent single-pass scans          |
| Pattern checks        | O(n · k)  | k = size of the small pattern reference set (bounded, effectively O(n)) |
| Dictionary checks     | O(n · w)  | w = wordlist size (bounded, small)       |
| Leak lookup           | O(n · m)  | constant-time comparison against m known-leaked entries |
| Entropy calculation   | O(n)      | single pass to determine pool size       |

Validation time grows linearly with password length, never
exponentially — the constraint the deck's IPO-model slide calls out
explicitly.

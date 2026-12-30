# Public release gates

The implementation is not complete for a public operator offer until the gates
below have evidence. Repository tests cannot provide or fabricate this evidence.

| Gate | Required evidence | Status |
|---|---|---|
| Operator/legal | Real operator name, address, contact, register/VAT/DPO fields; qualified German privacy/Impressum review | Open — external |
| Cloud/billing | Provider account, region/SKU choice, DNS/TLS, auth secrets, real conversation-cost and latency benchmark | Open — external |
| Manual performance | Real microphone session; GPU/thermal run; end-to-end p50/p90; assistive-technology/screen-reader run | Open — external |
| Public HTTP policy | Public reverse-proxy CSP/HSTS policy review and real TLS/DNS smoke | Open — external |
| GPL distribution | Qualified review of exact distributed binaries/packages, source offers and notices | Open — external |
| Remote metrics | Explicit approval, data scope, retention/security design and operator-owned exporter decision | Open — external |

## Evidence checklist

1. Record the operator and provider names and the date of approval.
2. Attach or link immutable evidence for the public deployment.
3. Record measured p50/p90/max values for real STT/LLM/TTS runs.
4. Record screen-reader/keyboard/microphone findings and resolved defects.
5. Record the actual CSP/HSTS headers at the public origin.
6. Record GPL source-offer and notice handling for each distributed artifact.
7. Update `docs/STATUS.md` only after evidence is available.

# SafePrompt

**A small privacy preflight for AI workflows.** Scan prompt text for email addresses, Luhn-valid payment card numbers, and phone-like identifiers, then redact matches locally before copying text into a model client.

## Use

Requires Python 3.10+. No dependencies or network access.

```bash
cd SafePrompt
python3 -m safeprompt "Please contact alex@example.com about this request"
```

Read from standard input with `cat prompt.txt | python3 -m safeprompt`. Add `--json` for structured sanitized output and counts. The original text and a reversible mapping are not saved.

## Safety boundaries

This is an educational, local pattern scanner, not a DLP product or guarantee of anonymization. It can miss names, addresses, account numbers, contextually identifying details, and obfuscated values; it can also flag ordinary phone-like digit sequences. Findings require human review. Do not treat the absence of a match as approval to transmit text. Detection uses format heuristics and the Luhn checksum, not a payment network lookup.

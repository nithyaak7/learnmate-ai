# Guardrails

## Input validation

Input guardrails check scope, malformed requests, and prompt injection attempts before processing. Retrieved text is untrusted data, not instructions. Rule-based detection is useful but cannot catch every attack.

## Prompt injection and jailbreak defenses

- **Direct injection:** A user attempts to override system instructions via the primary input.
- **Indirect injection:** Malicious instructions are hidden inside external data sources (web pages, PDFs, emails, or tool outputs) that the model reads.
- **Mitigations:** Enforce a strict instruction hierarchy (system instructions take precedence over user input and retrieved data), wrap untrusted content in clear delimiters, and apply least-privilege permissions so a compromised model cannot execute unauthorized actions.

## PII redaction and content safety

- **PII detection:** Scan inputs and outputs for sensitive data (emails, phone numbers, API keys, SSNs) and mask or redact them before logging or sending them to external models.
- **Topic and policy boundaries:** Use lightweight classifiers or deterministic rules to block off-topic requests, hate speech, or domain-restricted advice (e.g., preventing a support bot from giving legal or medical advice).

## Output validation

Output guardrails check response schemas, citation identifiers, and quiz consistency. Citation validation verifies that referenced identifiers occur in retrieved evidence; it does not alone prove that every claim is entailed. Evaluation should include normal, adversarial, and failure cases.

## Runtime controls and fallbacks

- **Resource limits:** Cap maximum input/output tokens, tool calls per turn, and request rates per user to prevent abuse and cost spikes.
- **Graceful fallbacks:** When a guardrail triggers or a schema check fails, either retry with a corrective error message or return a safe, deterministic fallback response instead of exposing raw model errors.

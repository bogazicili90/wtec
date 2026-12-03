# Data fields

Each row in `data/` records one condition for a synthetic associative-retrieval trial.

- `trial_index`, `semantic_seed`, `filler_language`, `target_chat_tokens` identify paired observations.
- `factorial_code`: `CC`, `CE`, `FC`, `FE` (four-condition design).
- `geometry_code`: `CC`, `CQ`, `CE`, `FC`, `FQ`, `FE` (localization design).
- `gold_logit_margin`: correct-answer logit minus the strongest distractor logit.
- `gold_digit`, `predicted_digit`, `correct`: forced-choice retrieval accuracy and response distribution.
- `realized_full_tokens`: actual chat-token length for each condition (used in Table 4).
- `ids_hash`, `position_hash`: token-ID and positional audit fingerprints.
- `factorial_config_hash`, `engineering_audit_sha256`, `qualification_audit_sha256`, `runtime_fingerprint`: recorded configuration and execution provenance, where applicable.

No participant records or personal data were collected; all prompts are synthetic.

# Plant Chemistry Prototype

This workstream contains plant profiles, extraction-model code, and application-protocol generation. Its numeric outputs are model drafts, not laboratory measurements, registered product labels, clinical guidance, or validated agronomic recommendations.

## Safety boundary

- Human-use protocol generation is disabled in both the system facade and application generator.
- A `ToxicityLevel` enum is not proof of safety, dose, efficacy, or suitability for a person.
- Garden protocol output is experimental and must not be treated as an approved product label or application direction.
- Qualified domain and regulatory review, suitable experiments, and jurisdiction-specific requirements are outside this codebase's current evidence.

## Current verification

The active Python files parse. Focused tests cover the safety boundary and a corrected garden-protocol call:

```bash
python -m unittest -v tests.test_safety
```

The tests do not validate chemistry, extraction yield, efficacy, exposure, or biological outcomes.
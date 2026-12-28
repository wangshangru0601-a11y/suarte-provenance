# Method, limitations and roadmap

## Research intent

Fine-art catalogues often repeat composition names, reuse translated descriptions, summarize earlier publications or give approximate dimensions. Provenance Lab separates a physical-object identification hypothesis from simple descriptive resemblance. This is a deterministic assistant for disciplined evidence recording, not an AI model and not a substitute for scholarly judgment.

### Evidence hierarchy

1. Shared namespace-qualified identifier: possible anchor only; the same number can be copied or reused.
2. Comparable sheet/image/frame measurements or exact inventory/collector markings on a known side: corroboration, not a certificate.
3. Creator, title, medium, support, date or matching party: context.
4. Distinct identifier in the same namespace or divergent comparable measurements: conflict requiring examination; not conclusive non-identity.
5. Overlapping explicitly exclusive ownership events: possible conflict, requiring precise dates and legal review.
6. No match or omitted field: unknown; not negative evidence.

Two different declared source families are required for an affirmative candidate, not enough to prove independence. Same-family copies cannot raise confidence. Title or artist agreement alone never returns `possible_same_object`. This intentionally favors abstention where available information is limited.

### Verification

The synthetic records are authored solely for software tests. They exercise same-object candidates, different sheets, measurement unit conversion, orientation reversal, incomparable dimension scope, source dependence, missing evidence, and ownership conflicts. These tests are software correctness tests; there is no real-world research accuracy statistic yet.

### Roadmap

- [ ] Collect a rights-cleared public benchmark of historical catalogue pairs, with expert-reviewed labels and explicit uncertainty.
- [ ] Add independent-source relationship graph and structured citations for each individual attribute.
- [ ] Add common inscription/measurement formats with explicit precision.
- [ ] Build optional public museum catalogue adapters with source terms, rate limits, exact-object review and cache provenance, without accessing private collections.
- [ ] Add internationalization and accessibility reviews.
- [ ] Evaluate against held-out records, publish false-match and abstention rates only when actually measured.

None of these roadmap items are claims of an existing integration or completed work. To preserve confidentiality, do not add real private sources or collectors' data to the repository.

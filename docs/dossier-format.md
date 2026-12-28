# Dossier format · version 1

A dossier is a UTF-8 JSON object containing `schema_version: 1`, optional `title`, `sources`, and `records`. Use [synthetic.json](../examples/synthetic.json) as a template; no real client material is included.

## Source

Each source needs a unique `id`, readable `label`, and `family` describing the underlying source of evidence. A dealer repeating an earlier catalogue belongs to that catalogue's family. The tool does not verify independence. An optional `url` must be a complete HTTP(S) URL.

## Record

Each record has a unique `id`, `label`, `source_id` referring to the source register, and a `locator` (e.g. catalogue page/lot/folio or other precise reference). One record represents one observation or source description, not a confirmed physical object. Add another record for another source.

Optional fields:

- `creator`, `title`, `medium`, `support`: transcribe or summarize the source, preserving differences; do not silently assign an artist.
- `dimensions`: object with positive `height`, `width`, `unit` (`mm`, `cm`, `m`, `in`) and `scope` (`sheet`, `image`, `frame`, `unknown`; explicit sheet is recommended).
- `creation_date`: year integer/string, ISO YYYY-MM-DD or an inclusive range object such as `{"from": 1805, "to": 1810}`. Never turn circa dates into exact days.
- `identifiers`: array of namespace/value pairs. Include the institution, catalogue or inventory scheme in the namespace; an unqualified lot number should not be used. The same number in different catalogues is not necessarily the same work.
- `inscriptions`: array with `side` (`recto`, `verso`, `unknown`), `kind` (`signature`, `collector_mark`, `inventory`, `annotation`, `other`) and `text`. Transcribe what is actually stated; wording must match after folding to count.
- `events`: array with `type` (`ownership`, `sale`, `exhibition`, `publication`, `other`), `party`, `date`, `source_id`, `locator` and optional boolean `exclusive`. Use exclusive ownership only when explicitly supported; two overlapping uncertain years are a **review prompt**, not proof of wrongful ownership.

Unknown fields may be omitted. Do not assign new evidence merely to pass validation. For a new source claim, add a separate record or a cited timeline event rather than consolidating incompatible observations.

## Output

The JSON report lists comparison verdicts, rule-level evidence with status and source references, declared source families, ordered chronology, and limitations. Markdown provides a human-readable report. The output intentionally does not produce probabilities or a valuation.

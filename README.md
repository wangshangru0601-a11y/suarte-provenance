# SUARTE Provenance Lab

**Evidence-first, local-first software for historical art research.**

Provenance Lab compares independently described catalogue records to help a researcher distinguish a possible match of the *same physical object* from a related composition, a copy, a repeated title or conflicting evidence. It does not authenticate or value artworks and it does not infer a complete ownership chain from a fragmentary chronology.


## Quick start

Requires Python 3.10+ and no runtime dependencies. Clone/download this repository, then from its root:

```bash
python -m suarte_provenance.web
```

Open **http://127.0.0.1:8765** in your browser. The workspace starts with a wholly fictitious demonstration. You can import your own dossier JSON, edit source records, review evidence, and save the review as Markdown or JSON. All analysis is on the computer running the tool; it does not send catalogue records to third parties.

For the command line:

```bash
python -m suarte_provenance examples/synthetic.json
python -m suarte_provenance examples/synthetic.json --format json -o review.json
python -m suarte_provenance examples/synthetic.json --tolerance-mm 1.5
python -m unittest discover -s tests -v
```

Optional package installation:

```bash
python -m pip install .
suarte-provenance examples/synthetic.json
```

## What it does

- A small source register records the exact citation or catalogue locator and a declared **source family**. A copy of a catalogue is not independent confirmation.
- Compare ordered height × width in mm, cm, m or inches and distinguish sheet, image and frame measurements; warn on reversed orientation instead of silently swapping dimensions.
- Normalize accents, case, punctuation and a limited vocabulary of common media across English, French, Italian and German. Titles are **not** translated automatically.
- Treat shared namespaced identifiers as potential anchors. Compare stated inscriptions without mistaking a signature or collector mark for proof of authorship.
- Flag material measurement/identifier conflicts and possible overlapping exclusive ownership for manual review.
- Preserve uncertainty for missing evidence and approximate dates. Export a source-linked, chronological list of individual assertions; it is **not a merged or verified ownership history**.
- Run locally with a browser interface and a reproducible CLI.

## Conservative outcomes

| Outcome | Meaning |
| --- | --- |
| `possible_same_object` | Different declared source families, at least one shared namespaced identifier and corroborating dimensions or a physical mark, with no flagged material conflicts. Check the original evidence. |
| `conflicting_evidence` | A material identifier/dimension discrepancy or possible exclusive ownership overlap. Resolve the discrepancy rather than merging records. |
| `related_candidate_only` | Descriptive resemblance is present, but not enough evidence for the same object. |
| `insufficient_evidence` | Available fields do not support a meaningful comparison. |

The logic is a **deterministic triage heuristic**, not a trained classifier, confidence probability, automatic catalogue raisonné, or an authentication service. Different declared families are not proof of actual source independence. Identifiers may be copied, measurements rounded, objects trimmed, and titles translated. Always consult high-resolution images, primary documents, specialists and conservation evidence.

See [the dossier format](docs/dossier-format.md), [method and roadmap](docs/method.md) and [contribution guidance](CONTRIBUTING.md). The bundled example deliberately uses invented names and records. There are no private collection data, auction account credentials, client records or copyrighted source scans in this repository.

## Development

The project is at an initial public MVP (0.1.0), not a claim of broad adoption, benchmarking against real objects, or institutional endorsement. Issue reports and small improvements are welcome, especially multilingual terminology, measurement conventions, and citation ergonomics.

## 中文简介

SUARTE Provenance Lab 是一款古典艺术品来源研究的本地工具，用于比对不同拍卖目录、馆藏或文献记录中的尺寸、编号、题名、材质和题记，并整理带来源标记的时间线。它能提示可能对应同一实体作品、存在矛盾、仅题材相关或证据不足，但不能自动鉴定真伪，也不等同于权威来源证明。

运行 `python -m suarte_provenance.web` 后打开上述本地网址即可使用。示例均为虚构，不包含实际藏品或客户资料。欢迎按照 MIT 许可证贡献。

## License

MIT. See [LICENSE](LICENSE).

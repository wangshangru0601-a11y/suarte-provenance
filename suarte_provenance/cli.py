from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .engine import review

def markdown(report: dict) -> str:
    lines=[f"# Evidence review: {report['title']}", "", "Human review required. This is not authentication.", "",
           f"Dimension tolerance: {report['tolerance_mm']:g} mm", "", "## Pair comparisons", ""]
    for pair in report["comparisons"]:
        lines += [f"### {' ↔ '.join(pair['records'])}: `{pair['verdict']}`",""]
        for e in pair["evidence"]:
            refs="; ".join(f"{r['source_id']} ({r['locator']})" for r in e["references"])
            lines.append(f"- **{e['status'].upper()}** · {e['code']}: {e['detail']} [{refs}]")
        lines.append("")
    lines += ["## Recorded chronology (not a merged chain)",""]
    for e in report["timeline"]:
        lines.append(f"- {e['earliest']} – {e['latest']} · {e['record_id']} · {e['type']} · {e['party']} [{e['source_id']} ({e['locator']})]")
    lines += ["", "## Sources", ""]
    for s in report["sources"]:
        lines.append(f"- {s['id']}: {s['label']} — family: {s['family']} — {s.get('url','No public link supplied')}")
    lines += ["","## Limitations", ""]+["- "+v for v in report["limitations"]]
    return "\n".join(lines)+"\n"

def main(argv=None) -> int:
    p=argparse.ArgumentParser(description="Review catalogue evidence and chronology locally.")
    p.add_argument("input",type=Path,help="JSON dossier")
    p.add_argument("--format",choices=("json","markdown"),default="markdown")
    p.add_argument("--tolerance-mm",type=float,default=2)
    p.add_argument("-o","--output",type=Path)
    args=p.parse_args(argv)
    try:
        doc=json.loads(args.input.read_text(encoding="utf-8"))
        report=review(doc,args.tolerance_mm)
        result=markdown(report) if args.format=="markdown" else json.dumps(report,indent=2,ensure_ascii=False)+"\n"
        if args.output:
            args.output.write_text(result,encoding="utf-8")
        else:
            sys.stdout.write(result)
    except (OSError,ValueError,TypeError,KeyError) as err:
        print(f"Error: {err}",file=sys.stderr)
        return 2
    return 0

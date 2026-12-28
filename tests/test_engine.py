import copy, json, unittest, tempfile
from pathlib import Path
from suarte_provenance.engine import review, compare, dimensions_mm, date_interval, validate_document
from suarte_provenance.cli import main, markdown
FIX=Path(__file__).resolve().parents[1]/"examples"/"synthetic.json"
def fixture():
    return json.loads(FIX.read_text())
class EvidenceTests(unittest.TestCase):
    def test_synthetic_pairs(self):
        r=review(fixture())
        self.assertEqual([x["verdict"] for x in r["comparisons"]],
                         ["possible_same_object","conflicting_evidence","conflicting_evidence"])
        self.assertEqual(len(r["timeline"]),3)
        self.assertEqual(r["timeline"][0]["earliest"],"1910-01-01")
    def test_same_family_abstains(self):
        d=fixture(); d["sources"][1]["family"]=d["sources"][0]["family"]
        self.assertEqual(review(d)["comparisons"][0]["verdict"],"related_candidate_only")
    def test_only_title_not_match(self):
        d=fixture()
        for rec in d["records"][:2]:
            rec.pop("dimensions");rec.pop("identifiers");rec.pop("inscriptions")
        self.assertEqual(review(d)["comparisons"][0]["verdict"],"related_candidate_only")
    def test_conflict_overrides_identifier(self):
        d=fixture(); d["records"][1]["dimensions"]["width"]=500
        self.assertEqual(review(d)["comparisons"][0]["verdict"],"conflicting_evidence")
    def test_frame_and_sheet_not_conflict(self):
        d=fixture(); d["records"][1]["dimensions"]["scope"]="frame"
        d["records"][1]["dimensions"]["width"]=500; d["records"][1].pop("inscriptions")
        q=review(d)["comparisons"][0]
        self.assertEqual(q["verdict"],"related_candidate_only")
        self.assertEqual(next(x for x in q["evidence"] if x["code"]=="dimensions")["status"],"unknown")
    def test_reversed_dimensions_review(self):
        d=fixture(); d["records"][1]["dimensions"]={"height":302,"width":205,"unit":"mm"}
        d["records"][1].pop("inscriptions")
        q=review(d)["comparisons"][0]
        self.assertEqual(q["verdict"],"related_candidate_only")
        self.assertEqual(next(x for x in q["evidence"] if x["code"]=="dimensions")["status"],"review")
    def test_missing_locator(self):
        d=fixture(); d["records"][0].pop("locator")
        with self.assertRaises(ValueError): validate_document(d)
    def test_unknown_source(self):
        d=fixture(); d["records"][0]["source_id"]="missing"
        with self.assertRaises(ValueError): validate_document(d)
    def test_duplicate_record(self):
        d=fixture(); d["records"].append(copy.deepcopy(d["records"][0]))
        with self.assertRaises(ValueError): validate_document(d)
    def test_units(self):
        self.assertAlmostEqual(dimensions_mm({"height":2,"width":1,"unit":"in"})[0],50.8)
        with self.assertRaises(ValueError): dimensions_mm({"height":-1,"width":1,"unit":"cm"})
    def test_date_precision(self):
        self.assertEqual(date_interval(1900)[0].isoformat(),"1900-01-01")
        self.assertEqual(date_interval("1900-06-03")[1].isoformat(),"1900-06-03")
        with self.assertRaises(ValueError): date_interval({"from":1950,"to":1900})
    def test_timeline_preserves_attributions(self):
        d=fixture(); report=review(d); t=report["timeline"][0]
        self.assertEqual(t["record_id"],"inventory-17");self.assertEqual(t["source_id"],"A")
    def test_conflicting_custody_is_review(self):
        d=fixture(); d["records"][1]["events"].append({"type":"ownership","party":"Other Collection","date":1910,"source_id":"B","locator":"p 1","exclusive":True})
        self.assertEqual(review(d)["comparisons"][0]["verdict"],"conflicting_evidence")
    def test_cli_writes_report(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"r.json"
            self.assertEqual(main([str(FIX),"--format","json","-o",str(out)]),0)
            self.assertIn("possible_same_object",out.read_text())
    def test_markdown_has_references(self):
        self.assertIn("fictitious folio 8",markdown(review(fixture())))
    def test_no_probability(self):
        self.assertNotIn("probability_score",json.dumps(review(fixture())))
if __name__=="__main__":
    unittest.main()

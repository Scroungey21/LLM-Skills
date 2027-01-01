"""Fictional fixtures only. External services and owner files are unnecessary."""
import argparse
import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "compare_themes.py"
if not SCRIPT.is_file():
    SCRIPT = HERE.parent / "scripts" / "compare_themes.py"
spec = importlib.util.spec_from_file_location("compare_themes", SCRIPT)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
HEADER = "video,theme,match,channel,game,format,days,traffic,seconds,stayed_pct,shown_in_feed\n"
ROWS = """mock1,diary,a,fictional,demo,short,7,shorts_feed,20,51,1200
mock2,challenge,a,fictional,demo,short,7,shorts_feed,21,57,980
mock3,diary,b,fictional,demo,short,7,shorts_feed,18,63,1510
mock4,challenge,b,fictional,demo,short,7,shorts_feed,18,67,1220
mock5,diary,c,fictional,demo,short,7,shorts_feed,23,48,890
mock6,challenge,c,fictional,demo,short,7,shorts_feed,22,53,925
"""


class Comparison(unittest.TestCase):
    def evaluate(self, text=HEADER+ROWS, **flags):
        opts = dict(goal="hook", theme=["diary", "challenge"], min_count=100, suggest_above=3)
        opts.update(flags)
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            path = None
            if text is not None:
                path = Path(tmp) / "fictional.csv"
                path.write_text(text, encoding="utf-8-sig")
            return helper.report(argparse.Namespace(csv=path, **opts))

    def test_no_data(self):
        for data in [None, "", HEADER]:
            result = self.evaluate(data)
            self.assertIn("Interview", result)
            self.assertIn("Test plan", result)
            self.assertNotIn("Retest ", result)

    def test_paired_median_and_sensitivity(self):
        result = self.evaluate()
        self.assertIn("paired median +5 pp", result)
        self.assertIn("+4.5 to +5.5 pp", result)
        self.assertIn("3/0/0", result)
        self.assertIn("Retest challenge", result)
        self.assertNotIn("mock1", result)
        self.assertIn("paired median -5 pp", self.evaluate(theme=["challenge", "diary"]))

    def test_owner_controls(self):
        self.assertNotIn("Retest ", self.evaluate(suggest_above=None))
        self.assertNotIn("Retest ", self.evaluate(suggest_above=4.5))
        self.assertNotIn("Retest ", self.evaluate(theme=["diary"]))
        self.assertIn("No matched comparison", self.evaluate(theme=["diary", "untried"]))
        extra = "mock7,excluded,a,fictional,demo,short,7,shorts_feed,20,100,999999\n"
        self.assertNotIn("excluded", self.evaluate(HEADER+ROWS+extra))
        self.assertIn("No directional", self.evaluate(HEADER+ROWS+extra, theme=None))

    def test_viral_upload_cannot_dominate(self):
        data = ROWS.replace("57,980", "100,99999999").replace("67,1220", "63,1220")
        result = self.evaluate(HEADER+data)
        self.assertIn("paired median +5 pp", result)
        self.assertIn("2/1/0", result)
        self.assertNotIn("Retest ", result)

    def test_low_counts_and_one_pair(self):
        for data in [ROWS.replace("980", "3"), "\n".join(ROWS.splitlines()[:2])]:
            result = self.evaluate(HEADER+data)
            self.assertIn("Thin evidence", result)
            self.assertNotIn("Retest ", result)

    def test_exclusions_disclosed(self):
        for data in [ROWS.replace(",51,", ",,"), ROWS.replace(",1200", ",0"),
                     ROWS.replace(",20,", ",50,"), ROWS.split("\n", 1)[1]]:
            result = self.evaluate(HEADER+data)
            self.assertIn("Excluded matches", result)
            self.assertIn("Complete matched sets = 2", result)
            self.assertNotIn("Retest ", result)

    def test_metric_semantics(self):
        apv = HEADER.replace("stayed_pct,shown_in_feed", "apv_pct,engaged_views")
        result = self.evaluate(apv+ROWS.replace(",51,", ",121,"), goal="retention")
        self.assertIn("121%", result)
        ctr = HEADER.replace("stayed_pct,shown_in_feed", "ctr_pct,impressions")
        data = ROWS.replace(",short,", ",video,").replace("shorts_feed", "browse")
        self.assertIn("Thumbnail impressions CTR", self.evaluate(ctr+data, goal="click"))
        with self.assertRaises(ValueError):
            self.evaluate(goal="retention")

    def test_mismatched_or_invalid(self):
        for old, new in [("fictional", "other"), ("demo", "other"), ("short,", "video,"),
                         (",7,", ",28,"), ("shorts_feed", "external"), ("mock1", "mock2"),
                         ("diary", "challenge"), (",51,", ",101,"), (",51,", ",nan,"),
                         (",20,", ",0,"), (",1200", ",-4"), (",1200", ",1,200")]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                self.evaluate(HEADER+ROWS.replace(old, new, 1))

    def devlog(self, primary=(6, 4, 5), secondary=(3, 6, 4), **flags):
        data = [HEADER.strip() + ",apv_pct,engaged_views"]
        for i, line in enumerate(ROWS.splitlines()):
            fields = line.split(",")
            if i % 2:
                fields[-2] = str([51, 63, 48][i//2] + primary[i//2])
            apv = [72, 69, 90][i//2] + (secondary[i//2] if i % 2 else 0)
            data.append(",".join(fields+[str(apv), "420"]))
        return self.evaluate("\n".join(data), goal="devlog", suggest_above=None, **flags)

    def test_agreement_and_neutral_secondary(self):
        result = self.devlog()
        self.assertIn("Retest challenge", result)
        self.assertIn("paired median +5 pp", result)
        self.assertIn("paired median +4 pp", result)
        self.assertIn("Retest diary", self.devlog((-5,-7,-4), (0,1,-1)))
        self.assertNotIn("Retest challenge", self.devlog(evidence_only=True))

    def test_depth_cannot_overrule_the_opening(self):
        for openings in [(4, 6, 5), (-4, 7, 3)]:
            result = self.devlog(openings, (-25,-27,-30))
            self.assertIn("No objective winner", result)
            self.assertNotIn("Retest diary", result)
        result = self.devlog((0,1,-1), (-8,-12,-5))
        self.assertIn("viewing depth only", result)
        self.assertIn("Retest diary", result)

    def test_identical_uploads_even_with_missing_metrics(self):
        header = HEADER.strip()+",apv_pct,engaged_views\n"
        lines = [line+",82,450" for line in ROWS.splitlines()]
        lines[0] = lines[0].replace(",82,450", ",,450")
        lines[2] = lines[2].replace(",63,", ",,")
        result = self.evaluate(header+"\n".join(lines), goal="devlog")
        self.assertIn("Complete matched sets = 1", result)
        self.assertEqual(result.count(" | 1 upload,"), 4)
        self.assertIn("paired median +5 pp", result)
        self.assertIn("paired median +0 pp", result)
        self.assertIn("No objective winner", result)
        lines[5] = lines[5].replace(",82,450", ",82,")
        self.assertIn("No matched comparison", self.evaluate(header+"\n".join(lines), goal="devlog"))

    def test_missing_columns_and_unranked_topics(self):
        for data in [None, HEADER+ROWS]:
            result = self.evaluate(data, goal="devlog", detail=["a shifting ledge", "the returning rope"])
            self.assertIn("No objective winner", result)
            self.assertIn("Two unranked ideas", result)
            self.assertIn("a shifting ledge", result)
            self.assertIn("the returning rope", result)
            self.assertNotIn("paired median", result)

    def test_secondary_exposure_and_unresolved_primary(self):
        self.assertIn("No objective winner", self.devlog(min_count=500))
        self.assertIn("No objective winner", self.devlog((1,1,10), (9,10,9)))
        self.assertIn("No objective winner", self.devlog((0,1,0), (1,-1,0)))


if __name__ == "__main__":
    unittest.main()


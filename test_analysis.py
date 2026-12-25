"""Offline snapshot regression and data validation tests."""
import csv
from decimal import Decimal
import json
from pathlib import Path
from statistics import median
import tempfile
import unittest
import analysis

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "data" / "weo_2015_2024.csv"

class FiscalTests(unittest.TestCase):
    def setUp(self):
        with CSV.open(newline="") as f:
            self.raw = {(r["iso3"], int(r["year"])): r for r in csv.DictReader(f)}
        self.df, self.coverage = analysis.read_data(CSV)
        self.data, self.latest = analysis.derive(self.df)
        self.source = json.loads((ROOT / "data/sources.json").read_text())
        self.result = analysis.summarize(self.data, self.latest, self.coverage, self.source)

    def test_snapshot_coverage(self):
        self.assertEqual(len(self.raw), 40)
        self.assertEqual(self.coverage["rows"], 40)
        self.assertEqual(self.coverage["indicator_cells"], 120)
        self.assertEqual(self.coverage["missing_indicator_cells"], 0)
        self.assertEqual(self.coverage["duplicate_keys"], 0)
        self.assertEqual(self.coverage["annual_coverage"], {k: 10 for k in analysis.COUNTRIES})

    def test_source_and_derived_metrics(self):
        for field, expected in zip(analysis.FIELDS, ("17.3", "-1.7", "17.7")):
            self.assertEqual(Decimal(self.raw["COD",2024][field]), Decimal(expected))
            self.assertEqual(Decimal(str(self.result["drc_2024"][field])), Decimal(expected))
        self.assertEqual(self.result["drc_debt_2015_2024_change_pp"], 7.1)
        self.assertEqual(self.result["drc_inflation_2023_2024_change_pp"], -2.2)
        for field in analysis.FIELDS:
            vals = [Decimal(self.raw[c,2024][field]) for c in ("KEN", "RWA", "ZMB")]
            self.assertEqual(Decimal(str(self.result["peer_median_2024"][field])), median(vals))
        for row in self.data.itertuples():
            for field in analysis.FIELDS:
                self.assertAlmostEqual(getattr(row, field), float(self.raw[row.iso3,int(row.year)][field]))
                if row.year > 2015:
                    delta = Decimal(self.raw[row.iso3,row.year][field])-Decimal(self.raw[row.iso3,row.year-1][field])
                    self.assertAlmostEqual(getattr(row, field+"_change_pp"), float(delta))

    def test_results_persisted(self):
        self.assertEqual(self.result, json.loads((ROOT/"results.json").read_text()))

    def test_rejects_duplicate_and_missing_observations(self):
        import pandas as pd
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"broken.csv"
            pd.concat([self.df,self.df.iloc[:1]]).to_csv(p,index=False)
            with self.assertRaises(ValueError): analysis.read_data(p)
            self.df.iloc[:-1].to_csv(p,index=False)
            with self.assertRaises(ValueError): analysis.read_data(p)

    def test_figure_assets(self):
        from PIL import Image
        import xml.etree.ElementTree as ET
        for stem in ("fiscal-trends","fiscal-2024-comparison"):
            with Image.open(ROOT/"figures"/(stem+".png")) as im:
                self.assertGreater(im.width, 1500)
                self.assertGreater(im.height, 850)
                im.verify()
            self.assertTrue(ET.parse(ROOT/"figures"/(stem+".svg")).getroot().tag.endswith("svg"))

if __name__ == "__main__":
    unittest.main()

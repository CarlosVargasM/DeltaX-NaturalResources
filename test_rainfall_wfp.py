import unittest
from datetime import date
from rainfall_wfp import monthly_summary, asset_url
class RainTests(unittest.TestCase):
    def test_asset(self):
        self.assertTrue(asset_url(date(2026,1,2)).endswith("/2026/01/02/chirps-v3.0.rnl.2026.01.02.tif"))
    def test_complete(self):
        rows=[{"date":f"2024-02-{i:02d}","rain_mm":2} for i in range(1,30)]
        self.assertEqual(monthly_summary(2024,2,rows,date(2024,3,1))["monthly_total_mm"],58)
    def test_partial_and_zero(self):
        rows=[{"date":"2026-12-01","rain_mm":0},{"date":"2026-12-02","rain_mm":-9999}]
        r=monthly_summary(2026,12,rows,date(2026,12,6))
        self.assertEqual(r["partial_sum_mm"],0)
        self.assertEqual(r["missing_elapsed_days"],5)
        self.assertIsNone(r["monthly_total_mm"])
    def test_duplicate(self):
        row={"date":"2026-12-01","rain_mm":1}
        with self.assertRaises(ValueError):
            monthly_summary(2026,12,[row,row],date(2026,12,6))

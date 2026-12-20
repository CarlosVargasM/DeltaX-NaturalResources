import unittest
from streamflow_qc import audit_daily
class TestQC(unittest.TestCase):
    def test_gap_negative_zero_and_rain_context(self):
        rows=[{"date":"2026-12-01","flow_m3_s":0},{"date":"2026-12-02","flow_m3_s":10,"rain_mm":0},{"date":"2026-12-04","flow_m3_s":-1}]
        r=audit_daily(rows)
        self.assertEqual(r[0]["flow_m3_s"],0)
        self.assertEqual(r[1]["flags"],["abrupt_change","rise_low_same_day_rain"])
        self.assertEqual(r[2]["flags"],["missing_flow"])
        self.assertEqual(r[3]["flags"],["negative_flow"])
        self.assertIsNone(r[3]["flow_m3_s"])
    def test_no_inference_across_gap(self):
        self.assertEqual(audit_daily([{"date":"2026-12-01","flow_m3_s":1},{"date":"2026-12-03","flow_m3_s":100}])[-1]["flags"],[])
    def test_limit(self):
        with self.assertRaises(ValueError): audit_daily([{"date":"2026-01-01"},{"date":"2026-04-01"}])
if __name__=="__main__":unittest.main()

import unittest
from trihydra_adapter import prepare_daily
class TestTriHydrAAdapter(unittest.TestCase):
    def test_negative_preserved(self):
        r=prepare_daily([{"date":"2026-12-01","flow_m3_s":-1},{"date":"2026-12-02","flow_m3_s":None}])
        self.assertEqual(list(r.values()),[-1,None])
    def test_duplicate(self):
        with self.assertRaises(ValueError):prepare_daily([{"date":"2026-12-01"},{"date":"2026-12-01"}])
    def test_max_days(self):
        with self.assertRaises(ValueError):prepare_daily([{"date":"2026-01-01"},{"date":"2026-04-01"}])
if __name__=="__main__":unittest.main()

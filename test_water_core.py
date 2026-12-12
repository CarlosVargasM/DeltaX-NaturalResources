import unittest
from water_core import irrigation_budget, wtf_recharge_mm

class WaterTests(unittest.TestCase):
    def test_budget(self):
        r=irrigation_budget(10,120,1,40,efficiency=.8,verified_supply_m3=6000)
        self.assertEqual(r["gross_irrigation_m3"],10000)
        self.assertEqual(r["unmet_m3"],4000)
    def test_unknown_supply(self):
        self.assertIsNone(irrigation_budget(10,100,1,0)["unmet_m3"])
    def test_no_deficit(self):
        self.assertEqual(irrigation_budget(10,100,1,150)["gross_irrigation_m3"],0)
    def test_invalid_efficiency(self):
        with self.assertRaises(ValueError):
            irrigation_budget(10,100,1,0,efficiency=0)
    def test_wtf(self):
        self.assertAlmostEqual(wtf_recharge_mm(.1,.5,unconfined=True,recharge_attribution_verified=True),50)
        self.assertIsNone(wtf_recharge_mm(.1,.5,unconfined=False,recharge_attribution_verified=True))

if __name__=="__main__":
    unittest.main()

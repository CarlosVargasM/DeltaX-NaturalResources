import unittest
from soilgrids_gee import normalize, validate

class SoilTests(unittest.TestCase):
    def test_units(self):
        self.assertEqual(normalize("phh2o",65),6.5)
        self.assertEqual(normalize("soc",240),24)
        self.assertEqual(normalize("sand",450),45)
        self.assertEqual(normalize("bdod",130),1.3)
        self.assertEqual(normalize("cec",123),12.3)
        self.assertIsNone(normalize("cec",None))
        self.assertIsNone(normalize("soc",None))
    def test_invalid(self):
        with self.assertRaises(ValueError): normalize("phh2o",150)
        with self.assertRaises(ValueError): normalize("cec",-1)
        with self.assertRaises(ValueError): validate("Perú",181,0)

import os
import unittest
from PIL import ImageFont, ImageChops
from timing_trial import frame, SHEET, check


class Timing(unittest.TestCase):
    def test_columns_and_control(self):
        fonts={i:ImageFont.truetype(os.environ.get("TRIAL_FONT","arialbd.ttf"),i) for i in (26,36,44)}
        self.assertEqual(check(SHEET),11000)
        def sample(i,hook="answer"):
            return frame(i,hook,fonts)
        self.assertTrue(ImageChops.difference(sample(15),sample(15,"question")).getbbox())
        for i in (60,120,176,292):
            image=sample(i)
            self.assertIsNone(ImageChops.difference(image,sample(i,"question")).getbbox())
            for x in (192,528):
                for y in (376,822,874):
                    pixels=image.crop((x-110,y-20,x+110,y+20))
                    self.assertGreater(max(pixels.convert("L").getextrema()),80)

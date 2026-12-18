import os
import unittest
from PIL import ImageFont, ImageChops, ImageDraw
from timing_trial import frame, SHEET, check


class Timing(unittest.TestCase):
    def assert_columns(self, image):
        for y in (376,822,874):
            for x in (192,528):
                pixels=image.crop((x-110,y-20,x+110,y+20))
                self.assertGreater(pixels.convert("L").getextrema()[1],80, (x,y))
            # Reserve the middle of the gap between the two 260px label slots.
            gap=image.crop((338,y-25,382,y+25))
            self.assertLessEqual(gap.convert("L").getextrema()[1],80, f"occupied gap at {y}")

    def test_columns_and_control(self):
        fonts={i:ImageFont.truetype(os.environ.get("TRIAL_FONT","arialbd.ttf"),i) for i in (26,36,44)}
        self.assertEqual(check(SHEET),11000)
        def sample(i,hook="answer"):
            return frame(i,hook,fonts)
        self.assertTrue(ImageChops.difference(sample(15),sample(15,"question")).getbbox())
        for i in (60,61,75,120,151,176,195,292):
            image=sample(i)
            self.assertIsNone(ImageChops.difference(image,sample(i,"question")).getbbox())
            self.assert_columns(image)
        for y in (376,822,874):
            broken=sample(61)
            ImageDraw.Draw(broken).text((360,y),"Charging",font=fonts[36],fill="white",anchor="mm")
            with self.assertRaisesRegex(AssertionError, f"occupied gap at {y}"):
                self.assert_columns(broken)

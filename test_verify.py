import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import verify


class EditSheetTests(unittest.TestCase):
    def test_conflicting_end_times_cannot_hide_a_gap(self):
        with TemporaryDirectory() as folder:
            sheet = Path(folder) / "cut.json"
            sheet.write_text(
                '[{"id":"a","start_ms":0,"end_ms":900,"end_ms":1000},'
                '{"id":"b","start_ms":1000,"end_ms":2000}]',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicate field end_ms"):
                verify.main(sheet)

    def test_subscription_fields_must_be_unambiguous(self):
        example = verify.ROOT / "example.json"
        source = (verify.ROOT / ".heaven/toolbox-subscriptions.json").read_text("utf-8")
        with TemporaryDirectory() as folder, patch.object(verify, "ROOT", Path(folder)):
            config = Path(folder) / ".heaven/toolbox-subscriptions.json"
            config.parent.mkdir()
            config.write_text(source.replace("{", '{"capabilities":["extra"],', 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate field capabilities"):
                verify.main(example)
            settings = json.loads(source)
            settings["toolboxRevision"] = 10**39
            config.write_text(json.dumps(settings), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "reviewed revision"):
                verify.main(example)

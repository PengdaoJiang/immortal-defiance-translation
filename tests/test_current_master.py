"""The public edition is reproducible from this checkout, not a historical byte lock."""
import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import restore_master as master


DIRECTORY = "translation/en/master"
ENGLISH = f"{DIRECTORY}/immortal-defiance.en.txt"
BILINGUAL = f"{DIRECTORY}/immortal-defiance.bilingual.jsonl"
MANIFEST = f"{DIRECTORY}/manifest.json"


def files(english):
    outputs = {
        ENGLISH: (english + "\n").encode(),
        BILINGUAL: (json.dumps({"en": english}, ensure_ascii=False) + "\n").encode(),
    }
    manifest = {"files": [{"path": name, "sha256": sha256(raw).hexdigest().upper()}
                          for name, raw in outputs.items()]}
    outputs[MANIFEST] = (json.dumps(manifest) + "\n").encode()
    return outputs


class CurrentMasterTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def contents(self):
        return {p.relative_to(self.root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.root.rglob("*") if p.is_file()}

    def test_check_reports_missing_without_creating_files(self):
        with self.assertRaises(ValueError):
            master.synchronize(self.root, files("A line."), check=True)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_check_never_repairs_or_overwrites_a_stale_partial_edition(self):
        expected = files("A line.")
        master.synchronize(self.root, expected, check=False)
        (self.root / BILINGUAL).unlink()
        (self.root / ENGLISH).write_bytes(b"unexpected draft")
        before = self.contents()
        with self.assertRaises(ValueError):
            master.synchronize(self.root, expected, check=True)
        self.assertEqual(before, self.contents())

    def test_refresh_replaces_stale_outputs_and_preserves_matching_files(self):
        old = files("The first translation.")
        new = files("The revised translation.")
        master.synchronize(self.root, old, check=False)
        # A partial manual refresh must not prevent the remaining outputs being corrected.
        (self.root / ENGLISH).write_bytes(new[ENGLISH])
        (self.root / MANIFEST).unlink()
        kept = (self.root / ENGLISH).stat().st_mtime_ns
        master.synchronize(self.root, new, check=False)
        self.assertEqual({p: (self.root / p).read_bytes() for p in new}, new)
        self.assertEqual((self.root / ENGLISH).stat().st_mtime_ns, kept)
        before = self.contents()
        master.synchronize(self.root, new, check=True)
        master.synchronize(self.root, new, check=False)
        self.assertEqual(before, self.contents())
        self.assertFalse((self.root / "build").exists())
        self.assertFalse((self.root / ".git").exists())

    def test_cli_compares_or_publishes_a_new_render_each_time(self):
        old = files("Yesterday.")
        new = files("Today.")
        # No checkout, receipt, frozen outputs or archived renderer is present.
        with (patch.object(master, "render_current", side_effect=[(bundle, lambda: None)
                     for bundle in (old, new, new, new)]) as render,
              redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO())):
            args = ["--repository", str(self.root)]
            self.assertEqual(master.main(args), 0)
            before = self.contents()
            self.assertNotEqual(master.main(args + ["--check"]), 0)
            self.assertEqual(before, self.contents())
            self.assertEqual(master.main(args), 0)
            self.assertEqual(master.main(args + ["--check"]), 0)
            self.assertEqual((self.root / ENGLISH).read_bytes(), new[ENGLISH])
            self.assertEqual(render.call_count, 4)

    def test_foreign_output_and_changed_inputs_cannot_be_overwritten(self):
        old = files("Yesterday.")
        new = files("Today.")
        master.synchronize(self.root, old, check=False)
        foreign = self.root / DIRECTORY / "personal-notes.txt"
        foreign.write_bytes(b"keep me")
        before = self.contents()
        with self.assertRaises(ValueError):
            master.synchronize(self.root, new, check=False)
        self.assertEqual(self.contents(), before)
        foreign.unlink()  # Only this disposable fixture.
        before = self.contents()
        calls = []

        def change_during_staging():
            calls.append(1)
            if len(calls) == 2:
                raise ValueError("input changed during staging")

        with self.assertRaisesRegex(ValueError, "during staging"):
            master.synchronize(self.root, new, check=False, boundary=change_during_staging)
        self.assertEqual(self.contents(), before)

    @unittest.skipUnless(os.environ.get("IMMORTAL_CURRENT_READ_INTEGRATION") == "1",
                         "opt-in regeneration against the whole working edition")
    def test_current_repository_reader_files_are_up_to_date(self):
        root = Path(__file__).resolve().parents[1]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(master.main(["--repository", str(root), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()

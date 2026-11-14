"""Render-origin witness tests only; no literary scope or approval is created."""
import copy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

import check_current as a


class RenderWitnessTests(unittest.TestCase):
    def fixture(self, folder):
        root = Path(folder).resolve(strict=True)
        names = ("scripts/master_note_text.py", "scripts/read_master_chapter.py",
                 "data/editorial/m7/witness-a.json", "data/editorial/m7/witness-b.json")
        values = (b"isolated semantic-script fixture A", b"isolated reader-script fixture B",
                  b'{"note":"first paragraph"}', b'{"note":"second paragraph"}')
        for name, raw in zip(names, values):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        guard = a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=a.p.PipelineError))
        guard.record_units()
        refs = [{"path": name, "sha256": hashlib.sha256(raw).hexdigest(), "pointer": "/note"}
                for name, raw in zip(names[2:], values[2:])]
        row = {"target_id": "SU-000001-T0001", "source_ids": ["SU-000001-P0001"],
               "en_sha256": "1" * 64, "reader_sha256": "2" * 64, "position": "adjacent"}
        return root, guard, names, refs, row

    def test_single_source_and_semantic_scripts_are_watched(self):
        with TemporaryDirectory(prefix="m7-witness-single-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            row["source"] = refs[0]
            a.watch_selection_origins(guard, {"placements": [row]})
            self.assertEqual(set(guard.files), set(names[:3]))
            guard.verify()

    def test_each_ordered_part_has_its_exact_origin(self):
        with TemporaryDirectory(prefix="m7-witness-parts-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            row["parts"] = [{"source": ref, "reader_sha256": str(n) * 64} for n, ref in enumerate(refs, 3)]
            before = copy.deepcopy(row)
            a.watch_selection_origins(guard, {"placements": [row]})
            self.assertEqual(set(guard.files), set(names))
            self.assertEqual(row, before)
            guard.verify()

    def test_wrong_later_part_hash_refuses(self):
        with TemporaryDirectory(prefix="m7-witness-part-drift-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            refs[1]["sha256"] = "0" * 64
            row["parts"] = [{"source": ref, "reader_sha256": str(n) * 64} for n, ref in enumerate(refs, 3)]
            with self.assertRaises(a.p.PipelineError):
                a.watch_selection_origins(guard, {"placements": [row]})

    def test_invalid_parts_match_exporter_shape_refusal(self):
        with TemporaryDirectory(prefix="m7-witness-part-shape-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            row["parts"] = [{"source": refs[0], "reader_sha256": "3" * 64}]
            with self.assertRaisesRegex(a.p.PipelineError, "ordered reader-note parts"):
                a.watch_selection_origins(guard, {"placements": [row]})

    def test_origin_marker_false_does_not_add_an_origin_or_rewrite_row(self):
        with TemporaryDirectory(prefix="m7-witness-no-marker-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            row.update(source=refs[0], position="after-segment", origin_marker=False,
                       after={"target_id": "SU-000001-T0002", "source_ids": ["SU-000001-P0002"], "en_sha256": "4" * 64})
            before = copy.deepcopy(row)
            a.watch_selection_origins(guard, {"placements": [row]})
            self.assertEqual(set(guard.files), set(names[:3]))
            self.assertEqual(row, before)

    def test_shared_semantic_script_drift_is_detected(self):
        with TemporaryDirectory(prefix="m7-witness-semantic-drift-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            a.watch_selection_origins(guard, {"placements": []})
            (root / names[0]).write_bytes(b"changed isolated fixture")
            with self.assertRaisesRegex(a.p.PipelineError, "watched input drifted"):
                guard.verify()

    def test_lookup_only_original_is_watched_and_file_drift_refuses(self):
        with TemporaryDirectory(prefix="m7-witness-lookup-original-") as folder:
            root, guard, names, refs, row = self.fixture(folder)
            row.update(source=refs[0], position="after-segment", origin_marker=False,
                       after={"target_id": "SU-000001-T0002", "source_ids": ["SU-000001-P0002"], "en_sha256": "4" * 64},
                       original={"source": refs[1], "reader_sha256": "5" * 64})
            before = copy.deepcopy(row)
            a.watch_selection_origins(guard, {"placements": [row]})
            self.assertEqual(set(guard.files), set(names))
            self.assertEqual(row, before)
            guard.verify()
            (root / refs[1]["path"]).write_bytes(b'{"note":"changed lookup-only original"}')
            with self.assertRaisesRegex(a.p.PipelineError, "watched input drifted"):
                guard.verify()


if __name__ == "__main__":
    unittest.main()

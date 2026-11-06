"""Exact source statistics regression; no selected-QA or experiment dependency."""
import random
import tempfile
import types
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests import reference_source_statistics as reference


class SourceStatisticsEquivalenceTests(unittest.TestCase):
    def test_every_unicode_code_point_and_range_boundary_matches_findall(self):
        text = "".join(chr(value) for value in range(0x110000))
        self.assertEqual(len(p.HAN_RE.findall(text)), p.HAN_RE.subn("", text)[1])
        expected = (0x4DBF - 0x3400 + 1) + (0x9FFF - 0x4E00 + 1) + (0xFAFF - 0xF900 + 1)
        self.assertEqual(expected, p.HAN_RE.subn("", text)[1])
        for start, end in ((0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF)):
            for value in (start - 1, start, end, end + 1):
                self.assertEqual(int(start <= value <= end), p.HAN_RE.subn("", chr(value))[1])

    def test_random_unicode_combining_non_bmp_and_empty_strings(self):
        rng = random.Random(20261107)
        for text in ("", "王林王林", "e\u0301🙂é\U00020000", "\r\n\t\0",
                     *("".join(chr(rng.randrange(0x110000)) for _ in range(2000)) for _ in range(30))):
            self.assertEqual(len(p.HAN_RE.findall(text)), p.HAN_RE.subn("", text)[1])

    def test_complete_source_stats_and_returned_bytes_text_lines_match_reference(self):
        with tempfile.TemporaryDirectory(prefix="source-stats-") as directory, mock.patch.object(p, "ROOT", p.Path(directory)):
            text = "A王林\u3400\u4dbf\u4e00\u9fff\uf900\ufaff🙂\U00020000e\u0301\r\n\r\nend\r\n"
            raw = text.encode("utf-8")
            (p.ROOT / "source.txt").write_bytes(raw)
            config = {"source_path": "source.txt", "expected_source": {
                "sha256": p.sha256_bytes(raw), "bytes": len(raw), "crlf_count": 3}}
            old = types.FunctionType(reference.reference_read_and_validate_baseline.__code__, vars(p))
            self.assertEqual(old(config), p.read_and_validate_baseline(config))


if __name__ == "__main__":
    unittest.main()

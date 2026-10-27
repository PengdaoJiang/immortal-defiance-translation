"""Read-only command wiring; exact-chain file tests live in test_editorial_delta."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class EditorialRevisionCommandTests(unittest.TestCase):
    def test_command_checks_chain_without_build_or_publish(self):
        report = {"chain_accepted": True, "formal_acceptance": False,
                  "publishable": False, "errors": []}
        output = io.StringIO()
        with mock.patch.object(delta, "validate_revision_chain", return_value=report) as check, \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "_atomic_replace_file_set", side_effect=AssertionError("must not install")), \
                contextlib.redirect_stdout(output):
            code = pipeline.main(["editorial-revision-check", "build/revision.json"])
        self.assertEqual(code, 0)
        check.assert_called_once_with(pipeline.ROOT, Path("build/revision.json"))
        self.assertEqual(json.loads(output.getvalue()), report)

    def test_unaccepted_chain_returns_failure(self):
        report = {"chain_accepted": False, "formal_acceptance": False,
                  "publishable": False, "errors": ["missing counter-review"]}
        with mock.patch.object(delta, "validate_revision_chain", return_value=report), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pipeline.main(["editorial-revision-check", "build/revision.json"]), 2)

    def test_bad_input_is_reported_without_traceback(self):
        output = io.StringIO()
        with mock.patch.object(delta, "validate_revision_chain", side_effect=delta.EditorialDeltaError("wrong before")), \
                contextlib.redirect_stderr(output):
            self.assertEqual(pipeline.main(["editorial-revision-check", "build/revision.json"]), 2)
        self.assertIn("wrong before", output.getvalue())


if __name__ == "__main__":
    unittest.main()

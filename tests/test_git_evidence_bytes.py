"""Git byte-preservation checks in disposable repositories only."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class GitEvidenceByteTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="literary-git-bytes-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.root = self.directory / "source"
        self.root.mkdir()
        self.environment = {key: value for key, value in os.environ.items()
                            if not key.upper().startswith("GIT_")}
        self.git(self.root, "init", "-q")
        self.git(self.root, "config", "core.autocrlf", "true")
        self.git(self.root, "config", "core.safecrlf", "false")
        self.write(".gitattributes", (Path(__file__).resolve().parents[1] / ".gitattributes").read_bytes())

    def git(self, root, *arguments):
        return subprocess.run(["git", "--no-optional-locks", "-C", str(root), *arguments],
            env=self.environment, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

    def write(self, relative, raw):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def test_domain_and_source_originals_roundtrip_without_newline_conversion(self):
        payloads = {
            "仙逆.txt": "第一行\r\n第二行\n".encode(),
            "source-cleaning-log.md": b"original provenance\r\nunchanged\n",
            "project.json": b'{"locked_configuration": true}\r\n',
            "schemas/pilot-approval.schema.json": b'{"locked_schema": true}\r\n',
            "data/nomenclature/batches/attempts/local/producer.json": b'{"locked": true}\r\n',
            "data/nomenclature/items.tsv": b"item\tname\r\n1\tvalue\n",
            "data/research/experiment/original.py": b"original_code = True\r\n",
            "docs/research/result.md": b"signed readable finding\r\nlimit\n",
            "translation/en/units/SU-000001.json": b'{"draft": true}\r\n',
            "scripts/novel_pipeline.py": b"locked_current_code = True\r\n",
            "scripts/m2_recovery_successor.py": b"locked_current_helper = True\r\n",
        }
        for name, raw in payloads.items():
            self.write(name, raw)
        self.git(self.root, "add", "--", ".gitattributes", *payloads)
        for name, raw in payloads.items():
            with self.subTest(stage=name):
                self.assertEqual(self.git(self.root, "show", ":" + name), raw)
        self.git(self.root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "byte-preserved literary originals")
        clone = self.directory / "clone"
        self.git(self.directory, "-c", "core.autocrlf=true", "clone", "--no-hardlinks", "-q", str(self.root), str(clone))
        for name, raw in payloads.items():
            with self.subTest(checkout=name):
                self.assertEqual((clone / name).read_bytes(), raw)

    def test_normal_code_keeps_lf_policy_and_retired_build_rules_are_absent(self):
        self.write("scripts/ordinary.py", b"print('normal code')\r\n")
        self.git(self.root, "add", "--", ".gitattributes", "scripts/ordinary.py")
        self.assertEqual(self.git(self.root, "show", ":scripts/ordinary.py"), b"print('normal code')\n")
        attributes = (self.root / ".gitattributes").read_text()
        self.assertFalse(any(line.startswith("/build/") for line in attributes.splitlines()))


if __name__ == "__main__":
    unittest.main()

class AuthorizedM5CulturalRulesTests(unittest.TestCase):
    """Exact current route + accepted operation 2, not a generic current waiver."""

    @classmethod
    def setUpClass(cls):
        import subprocess

        cls.base = subprocess.run(
            ["git", "show", "5331bf188c111c2c5f731dbe54a7e522887b2ed8:AGENTS.md"],
            cwd=pipeline.ROOT, check=True, capture_output=True,
        ).stdout
        if pipeline.sha256_bytes(cls.base) != "BA0C2ADEC5B97B7E117DE69FF13FD537B9F92A804ED4C5DFE3153928B8BDD930":
            raise AssertionError("authorized M5 predecessor bytes differ")
        evidence = pipeline.load_json(pipeline.ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json")
        transition = next(row for row in evidence["file_transitions"] if row["path"] == "AGENTS.md")
        cls.reviewed = (pipeline.ROOT / transition["candidate_copy"]).read_bytes()
        path = pipeline.ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-exact-deltas.json"
        if pipeline.sha256_bytes(path.read_bytes()) != "405B78ABE14AF8D2149DF670629DB45C58E1172219E6746EE010B05C1D1280D7":
            raise AssertionError("accepted operation bytes differ")
        operations = pipeline.load_json(path)["operations"]
        cls.operation1, operation2 = operations[:2]
        if cls.operation1["path"] != "AGENTS.md" or operation2["path"] != "AGENTS.md":
            raise AssertionError("AGENTS operation positions differ")
        old, new = operation2["before"].encode(), operation2["after"].encode()
        if cls.base.count(old) != 1 or new in cls.base:
            raise AssertionError("operation 2 exact before is not unique")
        cls.accepted = cls.base.replace(old, new, 1)
        if pipeline.sha256_bytes(cls.accepted) != "4F7C7677616F395B6A268CCD30A958CD4582DE78BCD12061C70C69D91613CFB5":
            raise AssertionError("M5 plus operation 2 complete bytes differ")

    def test_exact_m5_predecessor_and_cultural_successor(self):
        for version in (self.base, self.accepted):
            with self.subTest(sha=pipeline.sha256_bytes(version)):
                self.assertTrue(successor_module._legacy_live_target_matches("AGENTS.md", self.reviewed, version))

    def test_extra_or_unreviewed_permission_rejected(self):
        for changed in (
            self.accepted + b"\n",
            self.accepted + b" ",
            self.accepted.replace(b"Never edit", b"May edit"),
            self.accepted.replace(b"remain unauthorized.", b"are authorized."),
            self.accepted.replace(b"not permission for unreviewed global replacement", b"permission for unreviewed global replacement"),
        ):
            with self.subTest(sha=pipeline.sha256_bytes(changed)):
                self.assertNotEqual(changed, self.accepted)
                self.assertFalse(successor_module._legacy_live_target_matches("AGENTS.md", self.reviewed, changed))

    def test_obsolete_operation1_route_not_installed(self):
        route = next(line for line in self.accepted.splitlines() if line.startswith(b"Construction main task "))
        changed = self.accepted.replace(route, self.operation1["after"].encode(), 1)
        self.assertNotEqual(changed, self.accepted)
        self.assertFalse(successor_module._legacy_live_target_matches("AGENTS.md", self.reviewed, changed))

    def test_wrong_paths_and_predecessors_rejected(self):
        for path in ("docs/editorial/codex-governance.md", "data/editorial/milestones.json", "agents.md", "../AGENTS.md"):
            with self.subTest(path=path):
                self.assertFalse(successor_module._legacy_live_target_matches(path, self.reviewed, self.accepted))
        for reviewed in (self.reviewed + b"\n", b"not the reviewed dispatch predecessor"):
            with self.subTest(predecessor=pipeline.sha256_bytes(reviewed)):
                self.assertFalse(successor_module._legacy_live_target_matches("AGENTS.md", reviewed, self.accepted))

    def test_dispatch_digest_boundary_retained(self):
        altered = self.reviewed.replace(
            successor_module._LEGACY_AUTHORIZED_AGENTS_DISPATCH_OLD,
            successor_module._LEGACY_AUTHORIZED_AGENTS_DISPATCH_OLD + b" ", 1,
        )
        self.assertNotEqual(altered, self.reviewed)
        self.assertIsNotNone(successor_module._legacy_authorized_agents_dispatch_successor(altered))
        self.assertFalse(successor_module._legacy_live_target_matches("AGENTS.md", altered, self.accepted))

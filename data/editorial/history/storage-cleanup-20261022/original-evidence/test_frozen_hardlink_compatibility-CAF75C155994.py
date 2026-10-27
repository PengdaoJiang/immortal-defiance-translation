"""Tiny disposable filesystem witness; never links project evidence or outputs."""
from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from scripts.editorial_delta import PinnedEditorialView, _inside, _sha

HISTORICAL = ROOT / "build/native-construction/m3-final-combination-astra-20261013/prepare_use_association.py"
HISTORICAL_SHA = "FCF9EA0E31D19F0ED01D91AEBEEB30A05BF80584F262260341E79870828F039D"
REAL_LOCKS = (
    ("all-scopes-v4", "A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C", 53),
    ("all-scopes-v5", "D9AABF1E437243450C4B68C1AB142C715CB8C4D54BD42DF5B504BFDBB4325A95", 52),
    ("all-scopes-v6", "E24A0364EAD57B7ACD79EC0E48C325AAA46A77F9A4C63AC38079CF8CCE3787DC", 60),
)


def original_verify(root):
    raw = HISTORICAL.read_bytes()
    assert _sha(raw) == HISTORICAL_SHA, "historical verifier changed"
    tree = ast.parse(raw.decode("utf-8"))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in {"sha", "js", "rel", "verify"}]
    assert len(functions) == 4
    namespace = {"Path": Path, "ROOT": root, "hashlib": hashlib, "json": json}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(HISTORICAL), "exec"), namespace)
    return namespace["verify"]


class FrozenHardlinkCompatibilityTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="hardlink-fixture-", dir=HERE)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.a = self.root / "history-a" / "report.md"
        self.b = self.root / "history-b" / "report.md"
        self.a.parent.mkdir()
        self.b.parent.mkdir()
        self.raw = b"# Isolated byte fixture\r\nNo literary acceptance.\r\n"
        self.a.write_bytes(self.raw)
        os.link(self.a, self.b)

    def test_distinct_paths_share_storage_and_existing_exact_reader_still_passes(self):
        self.assertTrue(os.path.samefile(self.a, self.b))
        self.assertGreaterEqual(self.a.stat().st_nlink, 2)
        rows = []
        for path in (self.a, self.b):
            self.assertFalse(path.is_symlink())
            self.assertFalse(getattr(path, "is_junction", lambda: False)())
            self.assertEqual(_inside(self.root, path), path)
            name = path.relative_to(self.root).as_posix()
            rows.append({"path": name, "storage_path": name, "sha256": _sha(self.raw)})
        view = PinnedEditorialView(self.root, rows)
        self.assertEqual(len(view.paths), 2)
        for path in view.paths:
            self.assertEqual(view.read_bytes(path), self.raw)
        view.verify()

    def test_legacy_copytree_reads_normally_but_creates_new_physical_copy(self):
        target = self.root / "legacy-copy-output"
        shutil.copytree(self.a.parent, target)
        copied = target / self.a.name
        self.assertEqual(copied.read_bytes(), self.raw)
        self.assertFalse(os.path.samefile(copied, self.a))

    def test_actual_historical_verify_function_accepts_fixture_hardlinked_old_paths(self):
        lock = self.root / "fixture-output-locks.json"
        lock.write_text(json.dumps({"files": [
            {"path": path.relative_to(self.root).as_posix(),
             "sha256": _sha(self.raw), "bytes": len(self.raw)} for path in (self.a, self.b)
        ]}), encoding="utf-8")
        result = original_verify(self.root)(lock, _sha(lock.read_bytes()))
        self.assertEqual(len(result["files"]), 2)
        self.assertTrue(os.path.samefile(self.a, self.b))

    def test_native_long_path_readonly_keeper_and_atomic_replacement(self):
        executor = (HERE / "share-frozen-payloads.ps1").read_text(encoding="utf-8")
        native = re.search(r"Add-Type -TypeDefinition @'\n(.*?)\n'@", executor, re.S)
        self.assertIsNotNone(native)
        directory = self.root
        for index in range(4):
            directory /= str(index) + "-" + "frozen-history-" * 4
        directory.mkdir(parents=True)
        keeper, target = directory / "keeper.dat", directory / "target.dat"
        keeper.write_bytes(self.raw)
        target.write_bytes(self.raw)
        self.assertGreater(len(str(keeper)), 300)
        arguments = json.dumps({"root": str(self.root), "keeper": str(keeper), "target": str(target)})
        script = "$ErrorActionPreference = 'Stop'\nAdd-Type -TypeDefinition @'\n" + native.group(1) + "\n'@\n"
        script += "$p = '" + arguments.replace("'", "''") + "' | ConvertFrom-Json\n"
        script += r'''
foreach ($name in @($p.keeper, $p.target)) {
    $resolved = [IO.Path]::GetFullPath($name)
    if (-not $resolved.StartsWith($p.root + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Fixture path escaped.' }
    $node = Get-Item -LiteralPath $resolved -Force
    while ($node -and $node.FullName -ne $p.root) {
        if ($node.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Fixture reparse point.' }
        if ($node.PSIsContainer) { $node = $node.Parent } else { $node = $node.Directory }
    }
    $streams = @(Get-Item -LiteralPath ([FrozenPayloadFileInfo]::Native($resolved)) -Stream *)
    if ($streams.Count -ne 1 -or $streams[0].Stream -ne ':$DATA') { throw 'Unexpected stream.' }
}
$keeper = $p.keeper
$target = $p.target
$keeperId = [FrozenPayloadFileInfo]::Identity($keeper)
$oldTargetId = [FrozenPayloadFileInfo]::Identity($target)
if ($keeperId -eq $oldTargetId) { throw 'Fixture was already shared.' }
$keeperAcl = (Get-Acl -LiteralPath ([FrozenPayloadFileInfo]::Native($keeper))).Sddl
if ((Get-Acl -LiteralPath ([FrozenPayloadFileInfo]::Native($target))).Sddl -ne $keeperAcl) { throw 'Fixture ACL differs.' }
$pending = Join-Path ([IO.Path]::GetDirectoryName($target)) '.storage-dedup-pending'
$attrs = (Get-Item -LiteralPath $keeper -Force).Attributes
[IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($keeper), ($attrs -bor [IO.FileAttributes]::ReadOnly))
$handle = $null
try {
    $handle = [IO.File]::Open([FrozenPayloadFileInfo]::Native($keeper), [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    $null = New-Item -ItemType HardLink -Path ([FrozenPayloadFileInfo]::Native($pending)) -Target ([FrozenPayloadFileInfo]::Native($keeper)) -ErrorAction Stop
    if ([FrozenPayloadFileInfo]::Identity($pending) -ne $keeperId) { throw 'Pending alias not keeper.' }
    [FrozenPayloadFileInfo]::Replace($pending, $target)
    if ([FrozenPayloadFileInfo]::Identity($target) -ne $keeperId -or [FrozenPayloadFileInfo]::Links($keeper) -ne 2) { throw 'Long-path replacement did not share storage.' }
    if (-not ((Get-Item -LiteralPath $target -Force).Attributes -band [IO.FileAttributes]::ReadOnly)) { throw 'Keeper protection lost.' }
    if ((Get-FileHash -LiteralPath $target).Hash -ne (Get-FileHash -LiteralPath $keeper).Hash) { throw 'Byte identity changed.' }
    [pscustomobject]@{keeper_length=$keeper.Length;target_length=$target.Length;links=2;protected_readonly=$true;atomic_replace=$true;allocated=[FrozenPayloadFileInfo]::Allocated($keeper)} | ConvertTo-Json -Compress
} finally {
    if ($handle) { $handle.Dispose() }
    # This restores only the tiny disposable fixture for TemporaryDirectory cleanup.
    [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($keeper), $attrs)
}
'''
        result = subprocess.run([shutil.which("pwsh"), "-NoProfile", "-NonInteractive", "-Command", script],
                                capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertGreater(report["keeper_length"], 300)
        self.assertTrue(report["protected_readonly"] and report["atomic_replace"])
        self.assertGreaterEqual(report["allocated"], 0)
        self.assertTrue(os.path.samefile(keeper, target))
        self.assertEqual(target.read_bytes(), self.raw)

    def test_inplace_write_changes_every_alias_so_writable_outputs_are_excluded(self):
        changed = self.raw + b"fixture demonstrates shared write danger\n"
        self.b.write_bytes(changed)
        self.assertEqual(self.a.read_bytes(), changed)
        self.assertTrue(os.path.samefile(self.a, self.b))

    def test_movefileex_refuses_protected_old_inode_and_restores_readonly(self):
        executor = (HERE / "share-frozen-payloads.ps1").read_text(encoding="utf-8")
        native = re.search(r"Add-Type -TypeDefinition @'\n(.*?)\n'@", executor, re.S)
        keeper = self.root / "independent-keeper.dat"
        keeper.write_bytes(self.raw)
        arguments = json.dumps({"keeper": str(keeper), "a": str(self.a), "b": str(self.b)})
        script = "$ErrorActionPreference = 'Stop'\nAdd-Type -TypeDefinition @'\n" + native.group(1) + "\n'@\n"
        script += "$p = '" + arguments.replace("'", "''") + "' | ConvertFrom-Json\n"
        script += r'''
$keeperId = [FrozenPayloadFileInfo]::Identity($p.keeper)
$oldId = [FrozenPayloadFileInfo]::Identity($p.a)
if ([FrozenPayloadFileInfo]::Identity($p.b) -ne $oldId -or [FrozenPayloadFileInfo]::Links($p.a) -ne 2) { throw 'Old alias fixture differs.' }
$keeperAttrs = (Get-Item -LiteralPath $p.keeper).Attributes
$oldAttrs = (Get-Item -LiteralPath $p.a).Attributes
$keeperHandle = $null
$replaceDenied = $false
$writeBlocked = $false
$oldHandle = $null
try {
    [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($p.keeper), ($keeperAttrs -bor [IO.FileAttributes]::ReadOnly))
    [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($p.a), ($oldAttrs -bor [IO.FileAttributes]::ReadOnly))
    $keeperHandle = [IO.File]::Open([FrozenPayloadFileInfo]::Native($p.keeper), [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    # Observed platform limit, not permission to release write protection:
    # MoveFileEx cannot replace this old inode while its deny-write handle is open.
    try {
        $oldPaths = @(@($p.a,$p.b) | Where-Object { [FrozenPayloadFileInfo]::Identity($_) -eq $oldId })
        if ([FrozenPayloadFileInfo]::Links($oldPaths[0]) -ne $oldPaths.Count) { throw 'Unexpected external aliases.' }
        $oldHandle = [IO.File]::Open([FrozenPayloadFileInfo]::Native($oldPaths[0]), [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::Read -bor [IO.FileShare]::Delete))
        try {
            [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($oldPaths[0]), ($oldAttrs -band (-bnot [IO.FileAttributes]::ReadOnly)))
            try {
                $bad = [IO.File]::Open([FrozenPayloadFileInfo]::Native($oldPaths[0]), [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::ReadWrite)
                $bad.Dispose()
                throw 'Old handle did not block writers.'
            } catch [System.IO.IOException] { $writeBlocked = $true }
            foreach ($target in $oldPaths) {
                $pending = Join-Path ([IO.Path]::GetDirectoryName($target)) '.storage-dedup-pending'
                $null = New-Item -ItemType HardLink -Path ([FrozenPayloadFileInfo]::Native($pending)) -Target ([FrozenPayloadFileInfo]::Native($p.keeper))
                [FrozenPayloadFileInfo]::Replace($pending, $target)
                throw 'Protected replacement unexpectedly succeeded; re-evaluate this witness.'
            }
        } catch {
            $cause = $_.Exception
            while ($cause.InnerException) { $cause = $cause.InnerException }
            if ($cause -isnot [ComponentModel.Win32Exception] -or $cause.NativeErrorCode -ne 5) { throw }
            $replaceDenied = $true
        } finally {
            $stillOld = @($oldPaths | Where-Object { [FrozenPayloadFileInfo]::Identity($_) -eq $oldId })
            if ($stillOld.Count) {
                [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($stillOld[0]), ($oldAttrs -bor [IO.FileAttributes]::ReadOnly))
                foreach ($path in $stillOld) {
                    if (-not ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReadOnly)) { throw 'Failed to restore RO before release.' }
                }
            }
            $oldHandle.Dispose()
            $oldHandle = $null
        }
    } finally {
        if ($oldHandle) { $oldHandle.Dispose() }
    }
    if (-not $replaceDenied -or -not $writeBlocked) { throw 'Failure recovery/write exclusion was not exercised.' }
    foreach ($path in @($p.a,$p.b)) {
        if ([FrozenPayloadFileInfo]::Identity($path) -ne $oldId -or -not ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReadOnly)) { throw 'Old alias identity/protection differs.' }
    }
    if (-not ((Get-Item -LiteralPath $p.keeper).Attributes -band [IO.FileAttributes]::ReadOnly)) { throw 'Keeper protection lost.' }
    'replacement-denied; readonly-restored; writers-blocked; old-aliases-preserved'
} finally {
    if ($keeperHandle) { $keeperHandle.Dispose() }
    foreach ($path in @($p.keeper,$p.a,$p.b)) {
        [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($path), $oldAttrs)
    }
}
'''
        result = subprocess.run([shutil.which("pwsh"), "-NoProfile", "-NonInteractive", "-Command", script],
                                capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("replacement-denied; readonly-restored; writers-blocked; old-aliases-preserved", result.stdout)
        self.assertTrue(os.path.samefile(self.a, self.b))
        self.assertFalse(os.path.samefile(keeper, self.a))
        self.assertEqual(keeper.read_bytes(), self.raw)
        self.assertEqual(self.a.read_bytes(), self.raw)
        self.assertEqual(self.b.read_bytes(), self.raw)

    def test_replace_breaks_one_link_but_cannot_be_assumed_for_every_writer(self):
        replacement = self.root / "replacement.tmp"
        replacement.write_bytes(b"new fixture version")
        os.replace(replacement, self.b)
        self.assertEqual(self.a.read_bytes(), self.raw)
        self.assertEqual(self.b.read_bytes(), b"new fixture version")
        self.assertFalse(os.path.samefile(self.a, self.b))

    def test_removing_one_fixture_alias_keeps_other_alias_readable(self):
        self.b.unlink()
        self.assertEqual(self.a.read_bytes(), self.raw)
        self.assertEqual(self.a.stat().st_nlink, 1)


def verify_cli_plan(batch):
    """Read the real frozen paths using only the old verifier's pure SHA reader."""
    batches = {
        "round8": ("F504538F3C13270FE5719C788ABCEA1B492D5BBDFB31BF3907B1A90C91B08994",
                   170, "copied_files", "length", {"sha"}, "sha"),
        "round10": ("01C76B4DCF199573A82D98E9044FCC6609A57A608272EB018F173779D8A92751",
                    161, "files", "bytes", {"sha256_bytes", "sha256_file"}, "sha256_file"),
    }
    digest, expected_count, selector, size_field, function_names, entrypoint = batches[batch]
    raw = (HERE / f"{batch}-frozen-hardlink-plan.json").read_bytes()
    assert _sha(raw) == digest
    plan = json.loads(raw)
    if batch == "round8":
        provenance = plan["freeze_evidence"]["documents"]
    else:
        provenance = [evidence[key] for evidence in plan["freeze_evidence"]
                      for key in ("summary", "result", "output_lock")]
    for ref in provenance + plan["real_readers"]:
        assert _sha(_inside(ROOT, ref["path"]).read_bytes()) == ref["sha256"]
    reader = plan["real_readers"][0]
    reader_raw = _inside(ROOT, reader["path"]).read_bytes()
    assert _sha(reader_raw) == reader["sha256"]
    tree = ast.parse(reader_raw.decode("utf-8"))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in function_names]
    assert len(functions) == len(function_names)
    assert {node.name for node in functions} == function_names
    namespace = {"hashlib": hashlib, "Path": Path}
    exec(compile(ast.Module(body=functions, type_ignores=[]), reader["path"], "exec"), namespace)
    count = 0
    locks = {}
    for group in plan["groups"]:
        for record in [group["keeper"], *group["files"]]:
            ref = record["old_lock"]
            if ref["path"] not in locks:
                lock_raw = _inside(ROOT, ref["path"]).read_bytes()
                assert _sha(lock_raw) == ref["sha256"]
                locks[ref["path"]] = (_sha(lock_raw), json.loads(lock_raw))
            lock_digest, lock = locks[ref["path"]]
            assert lock_digest == ref["sha256"]
            assert ref["selector"] == selector and ref["size_field"] == size_field
            assert ref["materialization_root"] in plan["allowed_materialization_roots"]
            assert record["path"] == ref["materialization_root"] + "/" + ref["entry_path"]
            matches = [row for row in lock[selector] if row["path"] == ref["entry_path"]]
            assert len(matches) == 1
            expected = matches[0]
            path = _inside(ROOT, record["path"])
            assert namespace[entrypoint](path) == expected["sha256"] == group["sha256"] == record["sha256"] == ref["entry_sha256"]
            assert path.stat().st_size == expected[size_field] == group["bytes"] == record["bytes"] == ref["entry_bytes"]
            count += 1
    assert count == plan["audited_files"] == expected_count
    print(json.dumps({"real_cli_old_paths_verified": count, "original_reader_sha256": reader["sha256"],
                      "original_lock_count": len(locks), "provenance_documents_unchanged": True,
                      "writes_or_full_module_execution": False}))


def verify_cli_round8():
    verify_cli_plan("round8")


if __name__ == "__main__":
    if sys.argv[1:] == ["--cli-round8"]:
        verify_cli_round8()
    elif sys.argv[1:] == ["--cli-round10"]:
        verify_cli_plan("round10")
    elif sys.argv[1:] == ["--real-locks"]:
        verify = original_verify(ROOT)
        for version, digest, count in REAL_LOCKS:
            path = HISTORICAL.parent / version / "output-locks.json"
            result = verify(path, digest)
            assert len(result["files"]) == count
            print(json.dumps({"scope": "real existing frozen paths; not a dedup mutation",
                              "version": version, "output_lock_sha256": digest,
                              "verified_files": count,
                              "verified_bytes": sum(row["bytes"] for row in result["files"]),
                              "verifier_sha256": HISTORICAL_SHA}))
    else:
        unittest.main()

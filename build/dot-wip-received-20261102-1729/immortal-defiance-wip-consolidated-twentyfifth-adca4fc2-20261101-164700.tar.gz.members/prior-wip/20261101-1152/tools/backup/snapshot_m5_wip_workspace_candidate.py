"""One-shot canonical-workspace WIP delta; preserve old keys and the verified standalone-base chain."""
from pathlib import Path
import argparse,tarfile,json,hashlib,io,datetime,os,subprocess,re
BASE=Path('[historical staging path omitted]');HOME=BASE/'immortal-defiance-restore-20261027.VwZ9Gh'
WORKSPACE=Path('[historical staging path omitted]');REPO=WORKSPACE/'immortal-defiance-translation';OUT=WORKSPACE/'backups'
NEW_BASE=OUT/'immortal-defiance-wip-consolidated-twentythird-cc181ec4-20261101-104600.tar.gz'
NEW_BASE_ID='private-drive-ab2ab1e22ff3571e67';NEW_BASE_SHA='6bb9f7aad886c365fbacd9da5053cf04184d9e9f662e92642abb13f1e9c5291b'
PREFIXES=('v0','su','m4-next-locals','m5-local-names','m5-metadata','next-locals','origin-pill','storage-pouch')
VOLUME_CANDIDATE_DIR=re.compile(r'^v(?:0[1-9]|1[0-3])-\d+(?:-\d+)?-')
VOLUME_ROLE_DIR=re.compile(r'^v(?:0[1-9]|1[0-3])-\d+(?:-\d+)?-(?:[a-z0-9]+-)*[pca](?:-\d{8})?$')
EXTRA=('v01-package-input-preparation','v01-plan-reference-correction','su219-221-handoff-check','su222-224-inputs','m4-next-locals-prepared-pilot-20261028','thunder-immortal-hall-preflight-candidate','tianyun-root-preflight-candidate')
# Only these explicitly authorized new recovery roots are added. No /tmp or
# workspace-wide discovery. Old shared and repo-wip recovery keys stay unchanged.
RECOVERY_DIRS={
 'recovery-candidates/workspace/v11-1684-1691-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1676-1683-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1668-menger-reference':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1668-menger-reference':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1658-1659-xizi-nieyuan':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1666-1667-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1658-1659-xizi-nieyuan':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1657-1659-edict-puppet':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1668-1675-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1656-three-names':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1665-distant-gaze':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1666-1667-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1657-1659-edict-puppet':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1665-distant-gaze':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1656-three-names':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1655-eye-instant':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1664-tremor-surface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1655-eye-instant':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1654-local-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1651-two-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1650-wheel-interface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1664-tremor-surface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1651-two-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1650-wheel-interface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1654-local-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1663-step-scope':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1649-two-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1663-step-scope':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1648-three-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1649-two-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1662-ancestor-surface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1648-three-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1662-ancestor-surface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1661-three-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1660-three-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1661-three-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1652-continent-direction':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1660-three-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1647-last-drop':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1646-three-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1652-continent-direction':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1647-last-drop':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1660-1667-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1652-1659-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1646-three-interfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1644-four-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1644-four-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1643-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-v11-remaining-names':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1642-lifetime':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1644-1651-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1642-lifetime':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-v11-remaining-names':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-tiger-arts':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1640-objects':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1627-manner':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1626-objects':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-tiger-arts':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1639-surface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1627-manner':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1631-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1626-objects':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1638-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1625-yama':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1631-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1630-ordeal':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1638-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1630-ordeal':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1629-finger':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1624-objects':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1637-poem':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1637-poem':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1629-finger':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1636-culture':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-immortal-guards':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1636-culture':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1623-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1621-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1636-1643-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1628-1635-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1620-1627-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1619-p2':Path('[historical staging path omitted]'),
 'recovery-candidates/repo/adjudicate-1618-locals':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1619-artifacts':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1618-locals':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1619-artifacts':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1618-locals':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1610-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1611-dao':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1609-surface':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1615-maker':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1608-culture':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1608-culture':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1615-maker':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1613-radiances':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1607-p34':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1612-palm-gate':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1607-names':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1612-1619-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1605-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-package-current-layout-20261101':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1604-source-order':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-volume-production-20261101':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v11-1604-1611-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/adjudicate-1602-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1603-memory':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1602-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1600-teng':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1589-poem-money':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1590-service':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1592-learning':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1592-licentiate':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1596-carriers':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1594-mother':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1589-guixu':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1597-1598-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1596-1603-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1583-1584-earth-god':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1588-1595-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1580-source-surfaces':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1580-1587-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/review-1568-xuan-paper':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1572-1579-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1564-1571-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1556-1563-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1548-1555-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1540-1547-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1516-1523-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1524-1531-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1532-1539-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1508-1515-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1500-1507-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1492-1499-resumed':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/review-1470-1475-C':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v10-1484-1491-resumed':WORKSPACE/'v10-1484-1491-resumed',
 'recovery-candidates/workspace/v10-1476-1483-resumed':WORKSPACE/'v10-1476-1483-resumed',
 'recovery-candidates/workspace/v10-1468-1475-resumed':WORKSPACE/'v10-1468-1475-resumed',
 'recovery-candidates/tmp/resume-1459-1467':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1451-1458-resumed':WORKSPACE/'v09-1451-1458-resumed',
 'recovery-candidates/workspace/v09-1443-1450-resumed':WORKSPACE/'v09-1443-1450-resumed',
 'recovery-candidates/tmp/adjudicate-1416-1420':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/review-1416-1420':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1435-1442-resumed':WORKSPACE/'v09-1435-1442-resumed',
 'recovery-candidates/tmp/adjudicate-1401-1402':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/review-1401-1402':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1427-1434-resumed':WORKSPACE/'v09-1427-1434-resumed',
 'recovery-candidates/tmp/resume-1419-1426':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/resume-1411-1418':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1403-1410-resumed':WORKSPACE/'v09-1403-1410-resumed',
 'recovery-candidates/workspace/v09-1395-1402-resumed':WORKSPACE/'v09-1395-1402-resumed',
 'recovery-candidates/tmp/resume-1387-1394':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/resume-1379-1386':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1371-1378-resumed':WORKSPACE/'v09-1371-1378-resumed',
 'recovery-candidates/tmp/resume-1363-1370':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1355-1362-resumed':WORKSPACE/'v09-1355-1362-resumed',
 'recovery-candidates/tmp/resume-1347-1354':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/v09-pending-C':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-1339-1346-resumed':WORKSPACE/'v09-1339-1346-resumed',
 'recovery-candidates/tmp/resume-1307-1314':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/resume-1331-1338':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/v09-pending-A':Path('[historical staging path omitted]'),
 'recovery-candidates/workspace/v09-resume-1315-1322':WORKSPACE/'v09-resume-1315-1322',
 'recovery-candidates/workspace/v09-1323-1330-resumed':WORKSPACE/'v09-1323-1330-resumed',
}
RECOVERY_FILES={
 'recovery-evidence/twentythird-increments/RESTORE-increment-9470d0c3-20261101-1133.md':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/raw-snapshot.json':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/final-backup-evidence.json':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/final-audit.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-increments/RESTORE-increment-3b803d97-20261101-1122.md':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/latest-backup-evidence.json':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/precheck-notes.md':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/precheck.json':Path('[historical staging path omitted]'),
 'recovery-evidence/report-1130-20261101/audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-increments/RESTORE-increment-6e949c83-20261101-1112.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/immortal-defiance-cumulative-e237f01b-twentythird-20261101-104600.bundle.complete.transport.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/immortal-defiance-wip-consolidated-twentythird-cc181ec4-20261101-104600.tar.gz.complete.transport.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/WIP-consolidation-twentythird-remote-summary-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/WIP-consolidation-twentythird-summary-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/AUDIT-wip-old-byte-preservation-twentythird-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/VERIFY-wip-remote-twentythird-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/VERIFY-wip-twentythird-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/VERIFY-cumulative-remote-twentythird-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/VERIFY-cumulative-twentythird-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-actual/RESTORE-twentythird-cc181ec4-20261101.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/EXECUTION-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/EXECUTION-ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/EXECUTION-ALLOWLIST-AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/APPROVED-CANDIDATE-LOCKS-execution.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/ALLOWLIST-EXECUTION-REVISION.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/CAPACITY-root-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/CHECK-root-20261101-104600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/ROOT-EXECUTION-BOUNDARY.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/FINAL-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/FINAL-ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/FINAL-AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/APPROVED-CANDIDATE-LOCKS-final.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/METADATA-REVISION.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/tiny_cumulative_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/adversarial_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/SCOPE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/TINY-CUMULATIVE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/ADVERSARIAL.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/HARNESS-NOTE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/CAPACITY.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/BINDINGS-SCOPE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/PREFLIGHT-GATES.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/SMALL-TESTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/APPROVED-CANDIDATE-LOCKS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-independent-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/synthetic-tests-live-20261101-1034/REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/test_preflight_gates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/check_capacity.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/check_bindings_and_scope.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/PREFLIGHT-GATE-SYNTHETIC-20261101-1034.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/CAPACITY-current-20261101-1035.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/CAPACITY-20261101-1028.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/CHECK-live-additions-20261101-1034.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/SOURCE-CAPTURE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/ROOT-EXECUTION-BOUNDARY.pending.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/inputs-twentysecond-plus-eight.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/DIFF-vs-twentysecond.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/SOURCE-DELTA-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/SOURCE-PROVENANCE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentythird-backup-prep/README.md':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/root-deletion-older-git.json':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/root-deletion-older-wip-and-synthetic.json':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/root-deletion-first-four.json':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/older-git-only-allowlist.txt':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/older-git-only-proof.json':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/synthetic-payload-allowlist.txt':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/synthetic-payload-eligibility.json':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/older-wip-only-allowlist.txt':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/older-wip-only-proof.json':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/first-four-allowlist.txt':Path('[historical staging path omitted]'),
 'recovery-evidence/cleanup-20261101/first-four-eligibility.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-50e4664a-20261101-0952.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-d5fa2927-20261101-0923.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-12cde792-20261101-0909.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-ce9683c6-20261101-0847.md':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/final-audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/final-audit.json':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/final-notes.md':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/precheck.py':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/precheck.json':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/precheck-notes.md':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/package-receipt-check.json':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/installed-root-successors-check.json':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/latest-backup-evidence.json':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0830-20261101/capture-snapshot.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-11afaa1f-20261101-0825.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-8a884bd0-20261101-0744.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-beb94307-20261101-0721.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-increments/RESTORE-increment-ba4ad022-20261101-0701.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/RESTORE-twentysecond-9c092b8f-20261101.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/WIP-consolidation-twentysecond-summary-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/WIP-consolidation-twentysecond-remote-summary-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/VERIFY-cumulative-twentysecond-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/VERIFY-cumulative-remote-twentysecond-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/VERIFY-wip-consolidated-twentysecond-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/VERIFY-wip-remote-twentysecond-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-actual/AUDIT-wip-old-byte-preservation-twentysecond-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/CHECK-root-execution-20261101-064600.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/README.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/SOURCE-PROVENANCE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/SOURCE-DELTA-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/DIFF-vs-twentyfirst.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/inputs-twentyfirst-plus-five.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/ROOT-EXECUTION-BOUNDARY.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/CHECK-bindings-and-scope-20261101-0638.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/check_bindings_and_scope.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/synthetic-tests-20261101-0637/REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-prep/AUDIT-ALLOWLIST-PROPOSAL.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/INDEPENDENT-RESULTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/INDEPENDENT-SYNTHETIC-REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/independent_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/CURRENT-SCOPE-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/current_scope_check.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentysecond-backup-audit/AUDIT-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-AUDIT-input-locks.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/audit_r2.py':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-independent-results.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-reproduced-narrow-results.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-reproduction.stdout':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-reproduction.stderr':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/r2-audit/R2-retain-files.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/METADATA-R2-narrow-review.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/AUDIT-input-locks.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/check_locks_diffs.py':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/initial-lock-diff-checks.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/check_raw_proofs.py':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/independent-raw-proof-results.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/independent_adversarial.py':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/independent-adversarial-results.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/reproduced-bounded-results.json':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/bounded-suite.stdout':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/bounded-suite.stderr':Path('[historical staging path omitted]'),
 'recovery-evidence/v10-final-independent-tool-audit-20261101/AUDIT-retain-files.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-increments/RESTORE-increment-0687e7ed-20261101-0619.md':Path('[historical staging path omitted]'),
 'recovery-evidence/progress-report-0530-20261101/final-audit.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-increments/RESTORE-increment-517bd8a5-20261101-0527.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-increments/RESTORE-increment-9fc172c9-20261101-0444.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-increments/RESTORE-increment-0d7ca733-20261031-2022.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-increments/RESTORE-increment-0585cf69-20261031-2003.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/RESTORE-twentyfirst-9535519f-20261031.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/VERIFY-wip-remote-twentyfirst-20261031-195500.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/AUDIT-wip-old-byte-preservation-twentyfirst-20261031-195500.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/VERIFY-wip-consolidated-twentyfirst-20261031-195500.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/VERIFY-cumulative-twentyfirst-20261031-195500.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/WIP-consolidation-twentyfirst-remote-summary-20261031-195500.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-actual/WIP-consolidation-twentyfirst-summary-20261031-195500.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/README.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/SOURCE-PROVENANCE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/SOURCE-DELTA-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/DIFF-vs-twentieth.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/inputs-twentieth-plus-eight.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/ROOT-EXECUTION-BOUNDARY.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/CHECK-bindings-and-scope-20261031-1942.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/check_bindings_and_scope.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/synthetic-tests-20261031-1942/REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-prep/AUDIT-ALLOWLIST-PROPOSAL.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-audit/INDEPENDENT-RESULTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-audit/INDEPENDENT-SYNTHETIC-REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-audit/independent_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-audit/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentyfirst-backup-audit/AUDIT-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/note-assembly-audit-1588-1595/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/note-assembly-audit-1588-1595/audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/note-assembly-audit-1588-1595/audit-results.json':Path('[historical staging path omitted]'),
 'recovery-evidence/note-assembly-audit-1588-1595/input-manifest.json':Path('[historical staging path omitted]'),
 'recovery-evidence/note-assembly-audit-1588-1595/legacy-checker-268D801F.py':Path('[historical staging path omitted]'),

 'recovery-evidence/twentieth-actual/WIP-consolidation-twentieth-summary-20261031-165900.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-actual/WIP-consolidation-twentieth-remote-summary-20261031-165900.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-actual/VERIFY-cumulative-twentieth-20261031-165900.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-actual/VERIFY-wip-consolidated-twentieth-20261031-165900.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-actual/AUDIT-wip-old-byte-preservation-twentieth-20261031-165900.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-actual/VERIFY-wip-remote-twentieth-20261031-165900.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-actual/RESTORE-twentieth-0fdbb0c8-20261031.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/README.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/SOURCE-PROVENANCE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/SOURCE-DELTA-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/DIFF-vs-nineteenth.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/inputs-nineteenth-plus-eight.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/ROOT-EXECUTION-BOUNDARY.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/CHECK-bindings-and-scope-20261031-1651.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/check_bindings_and_scope.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/synthetic-tests-20261031-1648/REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-prep/AUDIT-ALLOWLIST-PROPOSAL.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-audit/INDEPENDENT-RESULTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-audit/INDEPENDENT-SYNTHETIC-REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-audit/independent_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-audit/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/twentieth-backup-audit/AUDIT-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/RESTORE-nineteenth-2ed2fe9c-20261031.md':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/VERIFY-cumulative-nineteenth-20261031-140100.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/VERIFY-wip-consolidated-nineteenth-20261031-140100.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/VERIFY-wip-remote-nineteenth-20261031-1407.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/AUDIT-wip-old-byte-preservation-nineteenth-20261031-140100.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/WIP-consolidation-nineteenth-summary-20261031-140100.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-results/immortal-defiance-wip-consolidated-nineteenth-2ed2fe9c-20261031-140100.tar.gz.complete.transport.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/README.md':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/SOURCE-PROVENANCE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/SOURCE-DELTA-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/DIFF-vs-eighteenth.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/inputs-eighteenth-plus-eight.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/CHECK-bindings-and-scope-20261031-1354.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/check_bindings_and_scope.py':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/synthetic-tests-20261031-1353/REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-prep/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-audit/INDEPENDENT-RESULTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-audit/INDEPENDENT-SYNTHETIC-REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-audit/independent_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-audit/ROOT-ALLOWLIST.json':Path('[historical staging path omitted]'),
 'recovery-evidence/nineteenth-backup-audit/AUDIT-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-results/RESTORE-eighteenth-da95f545-20261031.md':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-results/VERIFY-cumulative-eighteenth-20261031-085800.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-results/VERIFY-wip-consolidated-eighteenth-20261031-085800.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-results/AUDIT-wip-old-byte-preservation-eighteenth-20261031-085800.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-results/WIP-consolidation-eighteenth-summary-20261031-085800.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-results/immortal-defiance-wip-consolidated-eighteenth-da95f545-20261031-085800.tar.gz.complete.transport.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/README.md':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/SOURCE-PROVENANCE.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/DIFF-vs-seventeenth.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/inputs-seventeenth-plus-three.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/CHECK-bindings-and-scope-20261031-0848.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/CHECK-current-snapshot-20261031-0848.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/archive_transport.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/audit_wip_input_preservation.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/build_m5_cumulative_eighteenth_20261031.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/consolidate_m5_wip_eighteenth_20261031.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/verify-cumulative-eighteenth-20261031.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/verify_consolidated_wip_eighteenth_20261031.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/snapshot_m5_wip_workspace_eighteenth_candidate.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/INDEPENDENT-RESULTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/independent_audit.py':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/INDEPENDENT-SYNTHETIC-REPORT.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/DIFF-AND-TEST-RESULTS.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/ACTUAL-DIFF-vs-seventeenth.patch':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/LOCK-CHECK.json':Path('[historical staging path omitted]'),
 'recovery-evidence/eighteenth-backup-audit/AUDIT-SHA256SUMS.json':Path('[historical staging path omitted]'),
 'tools/backup/v09-layout-audit/AUDIT.md':WORKSPACE/'v09-package-layout-audit-20261031/AUDIT.md',
 'tools/backup/v09-layout-audit/audit-artifact-identities.json':WORKSPACE/'v09-package-layout-audit-20261031/audit-artifact-identities.json',
 'tools/backup/v09-layout-audit/diff-reconstruction.json':WORKSPACE/'v09-package-layout-audit-20261031/diff-reconstruction.json',
 'tools/backup/v09-layout-audit/independent-partial-inventory.json':WORKSPACE/'v09-package-layout-audit-20261031/independent-partial-inventory.json',
 'tools/backup/v09-layout-audit/independent-results.json':WORKSPACE/'v09-package-layout-audit-20261031/independent-results.json',
 'tools/backup/v09-layout-audit/independent_audit.py':WORKSPACE/'v09-package-layout-audit-20261031/independent_audit.py',
 'tools/backup/v09-current-layout/preview_v09_m5_inputs.py':WORKSPACE/'v09-package-current-layout-20261031/preview_v09_m5_inputs.py',
 'tools/backup/v09-current-layout/candidate-code-identities.json':WORKSPACE/'v09-package-current-layout-20261031/candidate-code-identities.json',
 'tools/backup/v09-current-layout/technical-checks.json':WORKSPACE/'v09-package-current-layout-20261031/technical-checks.json',
 'tools/backup/v09-current-layout/inventory-unfrozen.json':WORKSPACE/'v09-package-current-layout-20261031/inventory-unfrozen.json',
 'tools/backup/v09-current-layout/old-reader-reproduction.json':WORKSPACE/'v09-package-current-layout-20261031/old-reader-reproduction.json',
 'tools/backup/v09-current-layout/verify_v09_preparation.py.diff':WORKSPACE/'v09-package-current-layout-20261031/verify_v09_preparation.py.diff',
 'tools/backup/v09-current-layout/verify_v09_preparation.py':WORKSPACE/'v09-package-current-layout-20261031/verify_v09_preparation.py',
 'tools/backup/v09-current-layout/preview_v09_m5_inputs.py.diff':WORKSPACE/'v09-package-current-layout-20261031/preview_v09_m5_inputs.py.diff',
 'tools/backup/v09-current-layout/READING-NAVIGATION.md':WORKSPACE/'v09-package-current-layout-20261031/READING-NAVIGATION.md',
 'tools/backup/v09-current-layout/install_v09_m5_producer.py.diff':WORKSPACE/'v09-package-current-layout-20261031/install_v09_m5_producer.py.diff',
 'tools/backup/v09-current-layout/full-candidate.diff':WORKSPACE/'v09-package-current-layout-20261031/full-candidate.diff',
 'tools/backup/v09-current-layout/install_v09_m5_producer.py':WORKSPACE/'v09-package-current-layout-20261031/install_v09_m5_producer.py',
 'tools/backup/v09-current-layout/HANDOFF.md':WORKSPACE/'v09-package-current-layout-20261031/HANDOFF.md',
 'recovery-evidence/seventeenth/VERIFY-cumulative-seventeenth-20261031-053600.json':OUT/'VERIFY-cumulative-seventeenth-20261031-053600.json',
 'recovery-evidence/seventeenth/VERIFY-wip-consolidated-seventeenth-20261031-053600.json':OUT/'VERIFY-wip-consolidated-seventeenth-20261031-053600.json',
 'recovery-evidence/seventeenth/AUDIT-wip-old-byte-preservation-seventeenth-20261031-053600.json':OUT/'AUDIT-wip-old-byte-preservation-seventeenth-20261031-053600.json',
 'recovery-evidence/seventeenth/seventeenth-inputs-sixteenth-plus-six-20261031-0533.json':OUT/'seventeenth-inputs-sixteenth-plus-six-20261031-0533.json',
 'recovery-evidence/seventeenth/RESTORE-seventeenth-320106df-20261031.md':OUT/'RESTORE-seventeenth-320106df-20261031.md',
 'recovery-evidence/seventeenth/immortal-defiance-wip-consolidated-seventeenth-320106df-20261031-053600.tar.gz.complete.transport.json':OUT/'immortal-defiance-wip-consolidated-seventeenth-320106df-20261031-053600.tar.gz.complete.transport.json',
 'tools/backup/archive_transport.py':Path(__file__).resolve().with_name('archive_transport.py'),
 'tools/backup/seventeenth-prep/DIFF-core-vs-sixteenth.patch':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/DIFF-new-tools.patch':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/DIFF-v2-vs-v1.patch':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/README.md':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/archive_transport.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/audit_wip_input_preservation.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/build_m5_cumulative_seventeenth_20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/consolidate_m5_wip_seventeenth_20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/inputs-sixteenth-plus-four.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/sixteenth-gitrefs-evidence.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/snapshot_m5_wip_workspace_seventeenth_candidate.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/synthetic-tests-20261030-2213/REPORT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/synthetic-tests-v2-20261030-2232/REPORT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/synthetic-tests-v2-20261030-2232/git-and-wip/deployed-script-dir/complete/RESULT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/synthetic-tests-v2-20261030-2232/git-and-wip/deployed-script-dir/legacy-default/RESULT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/synthetic-tests-v2-20261030-2232/git-and-wip/deployed-script-dir/missing-helper/RESULT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/synthetic-tests-v2-20261030-2232/git-and-wip/deployed-script-dir/tampered-helper/RESULT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/test_candidates.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/ARCHIVE-MAP.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/DIFF-core-vs-sixteenth.patch':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/DIFF-new-tools.patch':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/README.md':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/archive_transport.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/audit_wip_input_preservation.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/build_m5_cumulative_seventeenth_20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/consolidate_m5_wip_seventeenth_20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/inputs-sixteenth-plus-four.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/sixteenth-gitrefs-evidence.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/snapshot_m5_wip_workspace_seventeenth_candidate.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/synthetic-tests-20261030-2213/REPORT.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/test_candidates.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/verify-cumulative-seventeenth-20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/v1/verify_consolidated_wip_seventeenth_20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/verify-cumulative-seventeenth-20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/verify_consolidated_wip_seventeenth_20261030.py':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-prep/SHA256SUMS.json':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-audit/AUDIT.md':Path('[historical staging path omitted]'),
 'tools/backup/seventeenth-audit/AUDIT-v2.md':Path('[historical staging path omitted]'),
 'tools/backup/report_m5_readonly_workspace.py':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/1334-mouth-control-C.md':Path('[historical staging path omitted]'),
 'recovery-candidates/tmp/1326-1329-surfaces-C-confirmation.md':Path('[historical staging path omitted]'),
 'recovery-evidence/m5-workspace-relocation-1820.json':Path('[historical staging path omitted]'),
 'recovery-evidence/RESTORE-wip-only-20261030-1816.md':Path('[historical staging path omitted]'),
}
FORBIDDEN_PARTS=('.aws','.codex','.orbit-os','.git','.config','.ssh')
def allowed_source(p):
 absolute=p.absolute()
 if any(x in FORBIDDEN_PARTS or x=='.env' or x.startswith('.env.') for x in absolute.parts):return False
 resolved=p.resolve()
 if any(x in FORBIDDEN_PARTS or x=='.env' or x.startswith('.env.') for x in resolved.parts):return False
 if absolute in [Path(__file__).absolute(),Path('[historical staging path omitted]'),*RECOVERY_FILES.values()]:return not p.is_symlink()
 for root in [BASE,REPO,*RECOVERY_DIRS.values()]:
  if absolute.is_relative_to(root) and resolved.is_relative_to(root):return True
 return False
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def signature(p):
 s=p.stat();return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def stable_read(p):
 if not allowed_source(p):
  raise RuntimeError('Refusing configuration or outside-declared-scope symlink: '+str(p))
 a=signature(p);b=p.read_bytes();z=signature(p)
 if a!=z or len(b)!=z[3]:raise RuntimeError('Unstable file; retry a new one-shot snapshot: '+str(p))
 return b,{'source_absolute_path':str(p),'captured_at_utc':now(),'stat_before':a,'stat_after':z}
def git(*args):
 env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env['GIT_OPTIONAL_LOCKS']='0'
 return subprocess.check_output(['git','-C',str(REPO),*args],env=env)
def selected_files():
 dirs=[p for p in BASE.iterdir() if p.is_dir() and not p.name.startswith('.') and p.resolve().is_relative_to(BASE) and (('candidate' in p.name and (p.name.startswith(PREFIXES) or VOLUME_CANDIDATE_DIR.match(p.name))) or VOLUME_ROLE_DIR.fullmatch(p.name))]
 dirs += [BASE/n for n in EXTRA if (BASE/n).is_dir()];files={}
 for d in sorted(set(dirs)):
  for p in sorted(d.rglob('*')):
   if p.is_file():files[p.relative_to(BASE).as_posix()]=p
 changed=git('diff','--name-only','-z','HEAD','--').split(b'\0')+git('ls-files','--others','--exclude-standard','-z').split(b'\0')
 for name in set(changed)-{b''}:
  rel=name.decode();p=REPO/rel
  if p.is_file():files['repo-wip/'+rel]=p
 for p in BASE.glob('install_*_m5_producer.py'):files['tools/shared/'+p.name]=p
 # Retain the predecessor tool bytes under its original stable key.
 files['tools/backup/snapshot_m5_wip.py']=Path('[historical staging path omitted]')
 files['tools/backup/snapshot_m5_wip_workspace_candidate.py']=Path(__file__)
 for prefix,d in RECOVERY_DIRS.items():
  if d.is_symlink() or d.resolve()!=d.absolute():raise RuntimeError('Refusing relocated recovery directory: '+str(d))
  if d.is_dir():
   for p in sorted(d.rglob('*')):
    if p.is_file():files[prefix+'/'+p.relative_to(d).as_posix()]=p
 for rel,p in RECOVERY_FILES.items():
  if p.is_file():files[rel]=p
 explicit_tool=BASE/'install_frozen_m5_batch.py'
 if explicit_tool.is_file():files['tools/shared/'+explicit_tool.name]=explicit_tool
 return files

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stamp');parser.add_argument('--formal-base',required=True)
 parser.add_argument('--base-transport-manifest',nargs=2,metavar=('MANIFEST_PATH','MANIFEST_SHA256'),help='Optional locked logical-archive transport manifest whose Drive ID is --base-drive-id; --base remains whole tar.gz');parser.add_argument('--base',type=Path,default=NEW_BASE);parser.add_argument('--base-drive-id',default=NEW_BASE_ID);parser.add_argument('--base-sha256',default=NEW_BASE_SHA)
 parser.add_argument('--parent-delta',nargs=2,action='append',default=[],metavar=('PATH','DRIVE_ID'));parser.add_argument('--check-only',action='store_true');args=parser.parse_args()
 if args.base_transport_manifest and (not args.base_drive_id or args.base_drive_id.strip()!=args.base_drive_id):raise RuntimeError('Logical manifest Drive ID must be nonempty and have no surrounding whitespace')
 if not args.check_only and not re.fullmatch(r'[0-9]{8}-[0-9]{4,6}',args.stamp):raise RuntimeError('Snapshot stamp must be YYYYMMDD-HHMM[SS]')
 if len(args.parent_delta)>=8:raise RuntimeError('Eight small deltas reached: consolidate again before adding another; do not extend a retired chain')
 if git('rev-parse','HEAD').decode().strip()!=args.formal_base:raise RuntimeError('Actual formal HEAD differs from supplied boundary')
 started=now();old={};parents=[];seen=[];base_transport=None
 for i,(path,drive_id) in enumerate([(args.base,args.base_drive_id),*[(Path(p),d) for p,d in args.parent_delta]]):
  path=Path(path);raw=path.read_bytes();h=sha(raw)
  if i==0 and h.lower()!=args.base_sha256.lower():raise RuntimeError('Standalone base hash differs')
  if i==0 and args.base_transport_manifest:
   manifest_path,manifest_sha=args.base_transport_manifest;manifest_raw=Path(manifest_path).read_bytes()
   if not re.fullmatch('[0-9a-f]{64}',manifest_sha) or sha(manifest_raw)!=manifest_sha:raise RuntimeError('Locked base transport manifest hash differs')
   # Deploy this single locked helper beside the actual script; never depend on
   # prep paths, cwd, PYTHONPATH or an already-imported same-name module.
   helper_path=Path(__file__).resolve().with_name('archive_transport.py');helper_raw=helper_path.read_bytes()
   if sha(helper_raw)!='8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332':raise RuntimeError('Adjacent archive_transport.py differs from the locked reviewed helper')
   helper_namespace={'__name__':'_m5_archive_transport','__file__':str(helper_path)};exec(compile(helper_raw,str(helper_path),'exec'),helper_namespace)
   transport=helper_namespace['validate_manifest'](json.loads(manifest_raw));logical=transport['logical_archive']
   if args.base_drive_id=='private-drive-d04869628d218070c2':raise RuntimeError('Supply the newly uploaded logical manifest Drive ID, not the old sixteenth tar Drive ID')
   if transport.get('schema')!='immortal-defiance-archive-transport-v1' or logical['name']!=path.name or logical['bytes']!=len(raw) or logical['sha256']!=h:raise RuntimeError('Transport manifest does not describe the complete --base tar.gz')
   if not all(isinstance(r.get('drive_id'),str) and r['drive_id'] for r in transport['transport_files']):raise RuntimeError('Base transport manifest still has missing remote file IDs')
   if args.base_drive_id in [r['drive_id'] for r in transport['transport_files']]:raise RuntimeError('Logical base ID must be the manifest Drive ID, not any transport file/part ID')
   base_transport={'drive_id':args.base_drive_id,'locator_kind':'archive-transport-manifest-v1','manifest_sha256':manifest_sha,'manifest_bytes':len(manifest_raw),'logical_archive':logical,'transport_files':transport['transport_files']}

  with tarfile.open(fileobj=io.BytesIO(raw)) as t:
   meta=json.load(t.extractfile('RESTORE-WIP.json'))
   if i==0:
    if meta.get('required_wip_base') is not None or meta.get('required_wip_deltas')!=[]:raise RuntimeError('Base is not self-contained; refusing retired WIP chain')
   elif meta.get('required_wip_base')!=args.base_drive_id or meta.get('required_wip_deltas')!=seen:raise RuntimeError('Parent delta belongs to a different or incomplete new-base chain')
   for row in meta['files']:old[row['path']]={'sha256':row['sha256'].lower(),'archive':path,'bytes':row['bytes']}
  parents.append({'path':str(path),'drive_id':drive_id,'drive_locator_kind':'archive-transport-manifest-v1' if i==0 and base_transport else 'tar-gz','bytes':len(raw),'sha256':h})
  if i:seen.append(drive_id)
 payloads={};files=[];capture={};initial=selected_files()
 for rel,p in sorted(initial.items()):
  b,origin=stable_read(p);h=sha(b);capture[str(p)]=origin['stat_after'];previous=old.get(rel)
  if previous and previous['sha256']==h:continue
  if previous:
   with tarfile.open(previous['archive']) as t:before=t.extractfile(rel).read()
   if sha(before)!=previous['sha256'] or len(before)!=previous['bytes']:raise RuntimeError('Parent member hash differs: '+rel)
   prior='prior-wip/'+args.stamp+'-before/'+rel;payloads[prior]=before;files.append({'path':prior,'bytes':len(before),'sha256':sha(before),'previous_path':rel,'previous_archive':str(previous['archive'])})
  payloads[rel]=b;files.append({'path':rel,'bytes':len(b),'sha256':h,'capture':origin})
 ended=now();after=[{'path':p,'newer_state_not_included':True} for p,s in capture.items() if not Path(p).exists() or signature(Path(p))!=tuple(s)]
 new=[{'path':str(p),'newer_file_not_included':True} for rel,p in selected_files().items() if rel not in initial]
 if git('rev-parse','HEAD').decode().strip()!=args.formal_base:raise RuntimeError('Formal HEAD changed during capture; choose a fresh exact boundary')
 meta={'state':'Small WIP delta on verified standalone base, not formal or accepted. Extract base then these explicitly listed NEW deltas into separate scratch; never overwrite an active formal repo.','required_wip_base':args.base_drive_id,'required_wip_base_locator_kind':'archive-transport-manifest-v1' if base_transport else 'tar-gz','base_transport_manifest':base_transport,'required_wip_deltas':seen,'parent_archives':parents,'formal_base':args.formal_base,'created_utc':now(),'collection_started_utc':started,'file_capture_finished_utc':ended,'per_file_capture_not_atomic_global_instant':True,'files':files,'changed_after_capture_not_included':after,'new_after_inventory_not_included':new,'small_delta_number_after_standalone_base':len(seen)+1,'consolidate_after_this_delta':len(seen)+1>=8,'rolling_policy':'Consolidate at each safe volume delivery or when eight new small increments are reached, whichever comes first; no timer. Never append the old 21 WIP archives.','filters':'No suffix, source-name or 1MB filter within selected project directories. Old shared/repo-wip keys are stable. New recovery directories and files are exact allowlists under recovery-candidates/ or recovery-evidence/; no broad /tmp or workspace scan, hidden home/config directories or unrelated downloads.', 'canonical_repo':str(REPO), 'new_recovery_roots':{k:str(v) for k,v in RECOVERY_DIRS.items()}, 'new_recovery_files':{k:str(v) for k,v in RECOVERY_FILES.items()}}
 dest=OUT/('immortal-defiance-wip-delta-'+args.stamp+'.tar.gz')
 if args.check_only:print(json.dumps({'check_only':True,'base':parents[0],'required_wip_deltas':seen,'would_write_members':len(files),'scope_files_examined':len(initial),'after_capture_changes':after,'new_after_inventory':new,'formal_base':args.formal_base}));return
 if dest.exists():raise RuntimeError('Refusing to overwrite existing backup: '+str(dest))
 OUT.mkdir(parents=True,exist_ok=True)
 with tarfile.open(dest,'w:gz') as t:
  for rel,b in sorted(payloads.items()):i=tarfile.TarInfo(rel);i.size=len(b);i.mode=0o600;t.addfile(i,io.BytesIO(b))
  b=json.dumps(meta,ensure_ascii=False,indent=2).encode();i=tarfile.TarInfo('RESTORE-WIP.json');i.size=len(b);i.mode=0o600;t.addfile(i,io.BytesIO(b))
 print(json.dumps({'path':str(dest),'members':len(files),'bytes':dest.stat().st_size,'sha256':sha(dest.read_bytes()),'required_wip_base':args.base_drive_id,'required_wip_deltas':seen,'consolidate_after_this_delta':meta['consolidate_after_this_delta']}))
if __name__=='__main__':main()

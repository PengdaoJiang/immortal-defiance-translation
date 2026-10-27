#!/usr/bin/env python3
"""Materialize the frozen M3 source-patch candidate with novel_pipeline core."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any


JOB_ROOT = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[4]
TASK_ID = "01a12980-7838-7be1-8b4d-d77a2865683c"
BASELINE_SHA256 = "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3"
CURRENT_PATCHES_SHA256 = "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA"
CURRENT_CRITICAL_SHA256 = "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"
CURRENT_PARAGRAPHS_SHA256 = "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD"
CURRENT_SOURCE_UNITS_SHA256 = "8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20"
CURRENT_M2_SNAPSHOT_SHA256 = "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA"
CURRENT_M2_PROJECTION_SHA256 = "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C"


LOCKED_INPUTS: tuple[tuple[str, str, str], ...] = (
    (
        "仙逆.txt",
        BASELINE_SHA256,
        "immutable user-approved Chinese baseline",
    ),
    (
        "project.json",
        "6E3B3BE4B76D47D8553424644CB859CA0B44EB1C0301CF0807354A7C407F2C63",
        "source pipeline configuration",
    ),
    (
        "data/source/baseline.json",
        "88539CA58C17B9B41A1C8054E7A4A843D627E9671787BB7D33DB65146D552EF2",
        "baseline manifest",
    ),
    (
        "source-cleaning-log.md",
        "9882E8104C0F2FFAA38F0D3CDA1C0B2AEF03BF936A0493610B7BCBDB180F3E8A",
        "provenance hash input only; not corpus text",
    ),
    (
        "data/editorial/patches.json",
        CURRENT_PATCHES_SHA256,
        "locked current formal patch ledger; copied read-only",
    ),
    (
        "data/editorial/issues.tsv",
        "FAD28F800C353D86C1B900B63D7341E8858D6F2FA3E46506C16BE15564B5DBEB",
        "current formal issue registry; copied read-only",
    ),
    (
        "build/zh-critical.txt",
        CURRENT_CRITICAL_SHA256,
        "locked current critical source",
    ),
    (
        "build/manifests/paragraphs.jsonl",
        CURRENT_PARAGRAPHS_SHA256,
        "locked current stable paragraph manifest",
    ),
    (
        "build/manifests/source-units.jsonl",
        CURRENT_SOURCE_UNITS_SHA256,
        "locked current source-unit manifest",
    ),
    (
        "data/editorial/m2-chinese-nomenclature-snapshot.json",
        CURRENT_M2_SNAPSHOT_SHA256,
        "read-only prior M2 snapshot; not regenerated here",
    ),
    (
        "docs/editorial/source-policy.md",
        "11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A",
        "source patch policy",
    ),
    (
        "scripts/novel_pipeline.py",
        "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A",
        "existing standard-library source generation interface",
    ),
    (
        "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/producer.md",
        "09787A8475FADE76F7771BCCDFC4D99ACD935BAF540F4F0E6A58054931B8ABF2",
        "measures P dossier",
    ),
    (
        "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/patch-proposals.json",
        "D94AA75A30D3BF5AACD969B699F1C1C6751F474D4079BAE6E223D7389A48F6A2",
        "measures P exact patch payload",
    ),
    (
        "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/scope-anchors.json",
        "B448180CEC40A74CB1DDE52C316FABEDCDC1F286237433DDEA1D8C6E82D1E886",
        "measures P baseline-line anchors and stable paragraph IDs",
    ),
    (
        "data/nomenclature/batches/attempts/M3-measures-20261007-chinese-local/counter-review.md",
        "0CB21A8884AF1159408D6A75B44E3265F861AD18894EB641CE41A978593F6DED",
        "measures independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-measures-20261007-chinese-local/adjudication.md",
        "5E882D8B252C84820AA92046CEE2F63B1279B71A4519E394FD8ECD269B667F28",
        "measures A dispositions",
    ),
    (
        "build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01/producer.md",
        "71CDBCB36D4E9B7541DC36F20F2710E0C731257C023B4118EBC89FA09352FEE5",
        "persons P dossier",
    ),
    (
        "build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01/patches.proposed.json",
        "3EE1199AD1969A0623CD4E3B337EE5ABF083D176D23E685B0724150F2A43E393",
        "persons P exact patch payload",
    ),
    (
        "build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01/patch-anchors.json",
        "358790A92E5121E5819ED706A38CEE9CB9593D0577AEBA54023109606B0749EA",
        "persons P full-line anchors and stable paragraph IDs",
    ),
    (
        "data/nomenclature/batches/attempts/M3-persons-20261007-chinese-local-final/counter-review.md",
        "588A5850D8041AD7EB3CAB5E32AEA943C645AD48E7BA5EA6720533F9983E9DD1",
        "persons independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-persons-20261007-chinese-local-final/adjudication.md",
        "225ED5EB75A36AB500DDCE0CAFF199893589EFC2E0B28E0BEE22C8ED51E227E1",
        "persons A dispositions",
    ),
    (
        "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03/local-chinese-production.md",
        "1CCBE56F403BA40DF2B7E8BBB5C8CFA6D9F2B0567303A03AE201CE18BE7C8729",
        "species P Chinese source review",
    ),
    (
        "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03/source-patches.proposed.json",
        "1CB7B913B475C17728A9870F0636F320DD6F5F6FF8A461A33879DF4B59D7CD5A",
        "species P exact source patch payload",
    ),
    (
        "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03/source-anchors.json",
        "035F894D10F75851BD29CDFAC1D0A1493623799F4654E2DF75672758B5567CCB",
        "species P full-line anchors and stable paragraph IDs",
    ),
    (
        "build/cli-construction/m3-six-ready-counters-20261007-cc/job-01/counter-review.md",
        "0AE85177775D604AF52811094641F1C0636778153CA674A3C143EA544A576AD1",
        "species independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-species-20261007-chinese-local/adjudication.md",
        "0F83C5C2D854308F354E8B3A0E6C9C8096D4226127C1418FF1DE3E24DA37D337",
        "species A dispositions",
    ),
    (
        "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/producer.md",
        "A9A1B81E4C872AA961E8F6760207AC1EB75FF2FED750FF16859FC985DEFD5DD6",
        "organization-title P dossier",
    ),
    (
        "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/patch-proposals.json",
        "A2C1A92D266AE8E122209CF6EEC21D72E848E5C9BBAB36BD2EA409BAC0E586AD",
        "organization-title P exact patch payload",
    ),
    (
        "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/anchors.json",
        "8782C6CC4C330EFE160EAE8FFA0C88650DEF4707D5239AB4079A972939F0A928",
        "organization-title P full-line anchors and stable paragraph IDs",
    ),
    (
        "build/cli-construction/m3-six-ready-counters-20261007-cc/job-05/counter-review.md",
        "1D02D3C035B6F74FE921B17F942346779E71FDB9DA368D1D0CD0A8FC7FB8D80E",
        "organization-title independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-organizations-20261007-chinese-final/adjudication.md",
        "AA854C7646D36CAE2C49150CAE77E9A26748D2F8B10B1A086A2D62B345183CE4",
        "organization-title A dispositions",
    ),
    (
        "build/cli-construction/m3-canglong-three-occurrences-chinese-20261007-cm/job-01/p-review.md",
        "50A9FE2F904A11CC2A62F831F7B362B496591C9E1089D785DE70316B12B39D41",
        "three canglong source occurrences P review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/patch-proposal.locked.json",
        "ADD599AB89562E5DF38764342AE1C1D64F79203694D99F3998B5073817BD48B3",
        "three canglong exact source proposals and full baseline anchors",
    ),
    (
        "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/counter-review.locked.md",
        "D69AD6AD0D2D04FED93453E025CDD6BA52CB1B8EC23ED6803C0822D52C9A055C",
        "three canglong independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/adjudication.md",
        "DA770211533C9C7A6973FA28679B0AB5B20861BEA4BBFAC37DB98D69A0C5C14A",
        "three canglong A dispositions",
    ),
    (
        "build/cli-construction/m3-670-container-evidence-20261007-cz/job-01/rework-670P55.md",
        "BADC9F27D299155D9E16BA714F7AC9F7A47743AE109C6A93D0C17C7956275626",
        "670 P locked rework including the approved C correction boundary",
    ),
    (
        "build/cli-construction/m3-670-container-evidence-20261007-cz/job-01/patch-candidate-670P55.json",
        "80C563F9E7A40B74CAC0F421D80A13A8CDEDF08389D52DBA87824B1AF0D4F788",
        "670 P exact patch candidate and full-line anchor",
    ),
    (
        "build/cli-construction/m3-670-container-evidence-20261007-cz/job-01/replacement-670P55.json",
        "A8FF0FAA53CCE775BD0A8BEC6F2195E02D3C4D99B472B9F6437E699B9B29ED28",
        "670 P source interpretation and actual-use boundary",
    ),
    (
        "build/cli-construction/m3-four-ready-successor-counters-20261007-da/job-04/counter-review.md",
        "C092FCB9CBFC6CB1F02E69D50131E421F83A05E044147DFEE95B75311EC4D7C1",
        "670 independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-670-container-20261011-chinese-final/adjudication.md",
        "3DC2AE646515F33057147F260014C0461D4DFA1073605E8AA185104DF0EE39EB",
        "670 A disposition and C reason correction",
    ),
    (
        "build/cli-construction/m3-1518-camp-source-20261007-db/job-01/producer.md",
        "2B6BF9ECE3347A5511C407760992B2F1125B32319FBBDB995721A50A795F904B",
        "1518 P source dossier",
    ),
    (
        "build/cli-construction/m3-1518-camp-source-20261007-db/job-01/patch-candidate.json",
        "02AEC0C9A22C47DEC3B806AA4F66592EE22B75991EA988E5C1A9C4C160364F08",
        "1518 P exact patch candidate and full-line anchor",
    ),
    (
        "build/cli-construction/m3-1518-camp-source-20261007-db/job-01/reading-scope.md",
        "A8582ACA0C020CBDFD6AB1BDEB36CBF75403382D94E6690FA9B984D22B1FA094",
        "1518 P locked Chinese reading scope",
    ),
    (
        "build/cli-construction/m3-resumed-four-counters-20261011-dd/job-03/counter-review.md",
        "7733092DD91CC0F3C6FF0CFD7855C588D6DC3BEB945D4A9B9FEFB66C2440992B",
        "1518 independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-1518-camp-20261011-chinese-final/adjudication.md",
        "D3A60A752E89DA5CCE8AD640848AB003A6DB0446E210A52FBB4FBFBAF43067EF",
        "1518 A disposition",
    ),
    (
        "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/P-CX-screening.md",
        "B6C071FEE59A31E446E21AD6CA34C7F8FF766061DF52EC9AF3B34145BC1B90EF",
        "current organization additions P screening for bounded non-source scope",
    ),
    (
        "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/P-CX-payload-proposals.jsonl",
        "6FD4E0E5B6001803F6893D018F3FBA6738103087140FDC16FF78D614599E9BD1",
        "current organization additions P payloads; no source patches",
    ),
    (
        "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/C-DD-counter-review.md",
        "4751D104D75A90C26B7ED48728EFCF784FBAC39460D80A8D7A7A53492267B82A",
        "current organization additions independent C review",
    ),
    (
        "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md",
        "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3",
        "current organization additions A; seven bounded unresolved points",
    ),
    (
        "data/nomenclature/batches/attempts/M3-qianfeng-20261007-chinese-local/adjudication.md",
        "19F1E964F792F50C389615A58B0E4F62FFE4C2F45975376F0E947F33AD66E1F5",
        "qianfeng non-source A disposition",
    ),
    (
        "data/nomenclature/batches/attempts/M3-ji-20261007-chinese-final/adjudication.md",
        "B62FF4CEF045D71B0FEBA2826347B77FBEABDEA603CB6D75E0F2F28D2FCBDF8D",
        "ji non-source A disposition",
    ),
    (
        "data/nomenclature/batches/attempts/M3-canglong-20261007-chinese-local/adjudication.md",
        "A6C9590D3BE665B408F4140AA7EE6EBF129F1F37718BBBDA6440779147074961",
        "canglong semantic successor A; no source patch",
    ),
    (
        "data/nomenclature/batches/attempts/M3-hualing-20261007-chinese-local/adjudication.md",
        "1519072FAA334495A015F310898D42A339EA010DBEA9EE677162B904B49A6243",
        "hualing semantic successor A; no source patch",
    ),
    (
        "data/nomenclature/batches/attempts/M3-ghost-illusion-20261007-chinese-final/adjudication.md",
        "25C6F641632856C33D2A084B52CB5F6770016AB5B08959F9617344E018507E5F",
        "ghost illusion semantic successor A; no source patch",
    ),
    (
        "data/nomenclature/batches/attempts/M3-brush-20261011-chinese-final/adjudication.md",
        "D9CF2D3493E97E6FE654ED00CBA374A5BCCDB082C46CA3E9DD0F93499148926E",
        "brush semantic successor A; no source patch",
    ),
    (
        "data/nomenclature/batches/attempts/M3-places-20261007-chinese-partial/adjudication.md",
        "F790DEC8B10FB0231F4B544FE1921DB9465C021D921EA221B7CCFD752850A62B",
        "places semantic successor A; no source patch",
    ),
)


PACKAGE_META: dict[str, dict[str, str]] = {
    "measures": {
        "producer_task_id": "01a114be-8478-7553-9a3e-18ca1d580a55",
        "counter_task_id": "01a11549-730e-74d2-8b9d-218f67b035eb",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-measures-20261007-chinese-local/adjudication.md",
        "proposal_path": "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/patch-proposals.json",
        "anchor_path": "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/scope-anchors.json",
        "counter_path": "data/nomenclature/batches/attempts/M3-measures-20261007-chinese-local/counter-review.md",
        "proposal_hash": "D94AA75A30D3BF5AACD969B699F1C1C6751F474D4079BAE6E223D7389A48F6A2",
        "anchor_hash": "B448180CEC40A74CB1DDE52C316FABEDCDC1F286237433DDEA1D8C6E82D1E886",
        "counter_hash": "0CB21A8884AF1159408D6A75B44E3265F861AD18894EB641CE41A978593F6DED",
        "adjudication_hash": "5E882D8B252C84820AA92046CEE2F63B1279B71A4519E394FD8ECD269B667F28",
    },
    "persons": {
        "producer_task_id": "01a115c7-af16-7ce0-b046-33cf272f36c6",
        "counter_task_id": "01a115e5-73f0-76d3-87d2-8068531631d8",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-persons-20261007-chinese-local-final/adjudication.md",
        "proposal_path": "build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01/patches.proposed.json",
        "anchor_path": "build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01/patch-anchors.json",
        "counter_path": "data/nomenclature/batches/attempts/M3-persons-20261007-chinese-local-final/counter-review.md",
        "proposal_hash": "3EE1199AD1969A0623CD4E3B337EE5ABF083D176D23E685B0724150F2A43E393",
        "anchor_hash": "358790A92E5121E5819ED706A38CEE9CB9593D0577AEBA54023109606B0749EA",
        "counter_hash": "588A5850D8041AD7EB3CAB5E32AEA943C645AD48E7BA5EA6720533F9983E9DD1",
        "adjudication_hash": "225ED5EB75A36AB500DDCE0CAFF199893589EFC2E0B28E0BEE22C8ED51E227E1",
    },
    "species": {
        "producer_task_id": "01a115fc-be34-7d21-b611-cfbd58fbd875",
        "counter_task_id": "01a11617-311d-7501-8aa2-4312fef0fd1d",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-species-20261007-chinese-local/adjudication.md",
        "proposal_path": "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03/source-patches.proposed.json",
        "anchor_path": "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03/source-anchors.json",
        "counter_path": "build/cli-construction/m3-six-ready-counters-20261007-cc/job-01/counter-review.md",
        "proposal_hash": "1CB7B913B475C17728A9870F0636F320DD6F5F6FF8A461A33879DF4B59D7CD5A",
        "anchor_hash": "035F894D10F75851BD29CDFAC1D0A1493623799F4654E2DF75672758B5567CCB",
        "counter_hash": "0AE85177775D604AF52811094641F1C0636778153CA674A3C143EA544A576AD1",
        "adjudication_hash": "0F83C5C2D854308F354E8B3A0E6C9C8096D4226127C1418FF1DE3E24DA37D337",
    },
    "organizations": {
        "producer_task_id": "01a11607-50b7-7973-8b69-ab60b2eba23c",
        "counter_task_id": "01a11617-3133-7e11-b189-3fc4482ba87a",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-organizations-20261007-chinese-final/adjudication.md",
        "proposal_path": "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/patch-proposals.json",
        "anchor_path": "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/anchors.json",
        "counter_path": "build/cli-construction/m3-six-ready-counters-20261007-cc/job-05/counter-review.md",
        "proposal_hash": "A2C1A92D266AE8E122209CF6EEC21D72E848E5C9BBAB36BD2EA409BAC0E586AD",
        "anchor_hash": "8782C6CC4C330EFE160EAE8FFA0C88650DEF4707D5239AB4079A972939F0A928",
        "counter_hash": "1D02D3C035B6F74FE921B17F942346779E71FDB9DA368D1D0CD0A8FC7FB8D80E",
        "adjudication_hash": "AA854C7646D36CAE2C49150CAE77E9A26748D2F8B10B1A086A2D62B345183CE4",
    },
    "canglong-three": {
        "producer_task_id": "01a1164e-7ba3-7611-9071-9b1cd5a46a7b",
        "counter_task_id": "01a11666-62b5-7562-b774-4b6bd563d6bb",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/adjudication.md",
        "proposal_path": "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/patch-proposal.locked.json",
        "anchor_path": "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/patch-proposal.locked.json",
        "counter_path": "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/counter-review.locked.md",
        "proposal_hash": "ADD599AB89562E5DF38764342AE1C1D64F79203694D99F3998B5073817BD48B3",
        "anchor_hash": "ADD599AB89562E5DF38764342AE1C1D64F79203694D99F3998B5073817BD48B3",
        "counter_hash": "D69AD6AD0D2D04FED93453E025CDD6BA52CB1B8EC23ED6803C0822D52C9A055C",
        "adjudication_hash": "DA770211533C9C7A6973FA28679B0AB5B20861BEA4BBFAC37DB98D69A0C5C14A",
    },
    "container-670": {
        "producer_task_id": "01a1168c-5a6a-7ef1-81a9-b9bac646f783",
        "counter_task_id": "01a1169f-0001-7d20-a98c-2ef3d29bb9a4",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-670-container-20261011-chinese-final/adjudication.md",
        "proposal_path": "build/cli-construction/m3-670-container-evidence-20261007-cz/job-01/patch-candidate-670P55.json",
        "anchor_path": "build/cli-construction/m3-670-container-evidence-20261007-cz/job-01/patch-candidate-670P55.json",
        "counter_path": "build/cli-construction/m3-four-ready-successor-counters-20261007-da/job-04/counter-review.md",
        "proposal_hash": "80C563F9E7A40B74CAC0F421D80A13A8CDEDF08389D52DBA87824B1AF0D4F788",
        "anchor_hash": "80C563F9E7A40B74CAC0F421D80A13A8CDEDF08389D52DBA87824B1AF0D4F788",
        "counter_hash": "C092FCB9CBFC6CB1F02E69D50131E421F83A05E044147DFEE95B75311EC4D7C1",
        "adjudication_hash": "3DC2AE646515F33057147F260014C0461D4DFA1073605E8AA185104DF0EE39EB",
    },
    "camp-1518": {
        "producer_task_id": "01a1169f-da04-7db3-885f-ad43b617566f",
        "counter_task_id": "01a1292c-315c-7bb0-b100-babdff0fe8cd",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-1518-camp-20261011-chinese-final/adjudication.md",
        "proposal_path": "build/cli-construction/m3-1518-camp-source-20261007-db/job-01/patch-candidate.json",
        "anchor_path": "build/cli-construction/m3-1518-camp-source-20261007-db/job-01/patch-candidate.json",
        "counter_path": "build/cli-construction/m3-resumed-four-counters-20261011-dd/job-03/counter-review.md",
        "proposal_hash": "02AEC0C9A22C47DEC3B806AA4F66592EE22B75991EA988E5C1A9C4C160364F08",
        "anchor_hash": "02AEC0C9A22C47DEC3B806AA4F66592EE22B75991EA988E5C1A9C4C160364F08",
        "counter_hash": "7733092DD91CC0F3C6FF0CFD7855C588D6DC3BEB945D4A9B9FEFB66C2440992B",
        "adjudication_hash": "D3A60A752E89DA5CCE8AD640848AB003A6DB0446E210A52FBB4FBFBAF43067EF",
    },
}


PATCH_IDS: dict[str, tuple[str, ...]] = {
    "measures": (
        "PATCH-M3-MEASURES-20261007-L5808",
        "PATCH-M3-MEASURES-20261007-L113069",
        "PATCH-M3-MEASURES-20261007-L96440",
        "PATCH-M3-MEASURES-20261007-L113555",
    ),
    "persons": tuple(
        f"PATCH-M3-PERSONS-ZH-20261007-BT-{number:02d}"
        for number in (1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
    ),
    "species": (
        "PATCH-M1-M3-SPECIES-BY-L5735",
        "PATCH-M1-M3-SPECIES-BY-L24535",
        "PATCH-M1-M3-SPECIES-BY-L40026",
        "PATCH-M1-M3-SPECIES-BY-L73624",
    ),
    "organizations": (
        "PATCH-M3-ORG-ZH-001906-0028",
        "PATCH-M3-ORG-ZH-001911-0053",
        "PATCH-M3-ORG-ZH-001982-0026",
        "PATCH-M3-ORG-ZH-002025-0016",
    ),
    "canglong-three": (
        "PATCH-M3-CANGLONG-20261007-1265P37",
        "PATCH-M3-CANGLONG-20261007-1406P24",
    ),
    "container-670": ("PATCH-PROPOSED-SU-000670-P0055",),
    "camp-1518": ("PATCH-M3-1518P10-BOUNDARY-0001",),
}


ADJUDICATED_REASONS: dict[str, str] = {
    "PATCH-M3-MEASURES-20261007-L5808": (
        "回返时间状语、同音误写解释和书内同构支持“半”；“约一个时辰”与仍在等待仅作相容旁证。"
        "保回顾叙序、半个月后发作条件及送玉简人物区别。"
    ),
    "PATCH-M3-MEASURES-20261007-L113069": (
        "按A对P理由的收窄：“很快”首先修饰听到厮杀，不证明战斗不足一炷香；“不止”仍可成句，未被逻辑排除。"
        "“不到”相对占优，依据本句历时结构、“便结束”与追问焦点及书内直接同构。保受阻观察者的听闻和估时，"
        "不作全知精确计时或单位换算。"
    ),
    "PATCH-M3-MEASURES-20261007-L96440": (
        "并列长宽结构与最小字形差支持“百”；保数百丈约量及万丈长度，不补直径、面积或缩小比例。"
    ),
    "PATCH-M3-MEASURES-20261007-L113555": (
        "P1与P12同称数百里的战场；P7接同一战场并给出不足千里的场外位置。只校距离单位，不把不同时点或位置相加调平。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-01": (
        "同一受击者衣服崩溃后胸口图案显现；只将本行身体部位回指乾风，不补第二人物。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-03": (
        "紧承王林身后十三与虎咆；守卫目光不是改名台词。只校本处为虎咆，保“应该”的判断限度。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-04": (
        "王林带出的昏迷者是十三，虎咆当时仍未寻获；后续分别交代两人，不在相邻段间补造获救。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-05": (
        "与周佚连续对话的是青霜，父亲稍后才出现；仅修本行发话者姓名。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-06": (
        "本段痛楚承接青霜与周佚的对话；青霖另在随后出场，保人物当下感受而不解释记忆机制。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-07": (
        "只将发令者改为已融入王林的青霖；被命令融入的青霜姓名保持原字。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-08": (
        "造化回指1103P28青霖所赠力量与空涅战斗经验；只修本处主体姓名，不顺改相邻描述。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-09": (
        "1103收徒及1106师尊对答互证青霖为师；不据此建立‘从未授徒’的负结论。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-10": (
        "十九剑在钱贵钟身外出现并贯穿其身；虚空子是夹击他的死魂，故只改本句受事者。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-11": (
        "问鼎天劫的三族话语回指582、594、616段的古妖贝罗；属中高把握回忆订正，保‘若／是不是’等限度，"
        "不将概括升为旁白事实。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-12": (
        "父之虚影此前已瓦解，双手生死印同攻眼前撕扯者；补明受事者为烨寞之子，不增情节或父子同体判断。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-13": (
        "同行与前后行动名单支持红杉子，清水独不受压；只校这一列举中的人物名。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-14": (
        "王林同轮思索前后两次四人名单均指青霖；保‘若／仿佛’与困惑，不裁七魄的全局机制。"
    ),
    "PATCH-M3-PERSONS-ZH-20261007-BT-15": (
        "同场已分清国师取魂与皇尊奉命融合；阵中连续对手为道古国师，保留身份悬疑。"
    ),
    "PATCH-M1-M3-SPECIES-BY-L5735": (
        "只将首个受击者由魔头校为巨人；后文仍保四个魔头称名，恢复受咬者与咬噬者之别。"
    ),
    "PATCH-M1-M3-SPECIES-BY-L24535": (
        "同一老者先说不用老祖出面，随后持令并自称巨魔族长老；仅将叙述承接中的‘祖’校为‘者’，引语内老祖保留。"
    ),
    "PATCH-M1-M3-SPECIES-BY-L40026": (
        "前文以古树为形，后文此树崩为飞虫并由‘哪里是什么／分明’回接；只将古神校为古树，不概括其它树。"
    ),
    "PATCH-M1-M3-SPECIES-BY-L73624": (
        "怒吼承先现的第一鹰；本段另出第二只，P58再出第三只。只校本处影兽为鹰兽，保个体到场次序。"
    ),
    "PATCH-M3-ORG-ZH-001906-0028": (
        "P27受拳、P28抛出追击至P30肉身崩溃连续指向同一宗主身体；只改本处称谓，不泛化宗门或成员关系。"
    ),
    "PATCH-M3-ORG-ZH-001911-0053": (
        "依本场赤发老者喷血、道袍神念及双方交战回指老祖；独立于1906校字，不推断继位、复活或兼任。"
    ),
    "PATCH-M3-ORG-ZH-001982-0026": (
        "1981解全族封印与本段‘你族封印’形成回指；保仙皇讲话声源及王林疑问，不将仙皇变为全知叙述者。"
    ),
    "PATCH-M3-ORG-ZH-002025-0016": (
        "本句后半历代皇尊与P17、P19—23承接道古支系；P18古道大天尊是正确个人称谓。只改本处支系名。"
    ),
    "PATCH-M3-CANGLONG-20261007-1265P37": (
        "同一风中声源在P27、P32直接称苍老，P37连续承接其应答水道子；仅将本锚一处龙校为老，保动作与受事关系。"
    ),
    "PATCH-M3-CANGLONG-20261007-1406P24": (
        "P4、P7、P16写同一幻化朱雀的苍老外观并接P24行动；区分发令者、鸟体与被阻雷龙，只将本锚龙校为老。"
    ),
    "PATCH-PROPOSED-SU-000670-P0055": (
        "SU-000666-P0052—P0054连续写雾内怨婴咬住王林手指、吸血的孩子及王林将其改名王平；"
        "SU-000667-P0001—P0006接续同一孩子的咬指、禁制封印、安置与‘平儿’称呼。"
        "其中SU-000667-P0005明说把被封印的孩子放在天逆之中，并分出一股元神融入天逆内驱散怨气。"
        "SU-000670-P0055回想‘内那怨婴’，据此仅将本锚‘仙’窄校为‘天’，其余字句不动。"
        "随后元神呼唤、厉啸与单角魔影没有证明和该孩子同一，不合并对象。"
    ),
    "PATCH-M3-1518P10-BOUNDARY-0001": (
        "P0001—P0010由召河与罗天两路援军合成‘他们’；P0011接云海守方，P0012—P0013另以界外入侵者为对照，"
        "P0021、P0023及P0039把援军纳入界内反击。只校本锚称名，保叙述者命名高潮，不写成全军齐声或永久组织；"
        "不延伸到P0030或1537。"
    ),
}


NO_SOURCE_DECISIONS: tuple[dict[str, str], ...] = (
    {
        "batch": "M3-measures-20261007-chinese-local",
        "scope": "SU-001969-P0003 / baseline line 120223",
        "action": "retain source wording; no patch",
        "limit": "quantity modifier and precision remain bounded unresolved; do not delete 尽 or promote a partial phrase as solved",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-measures-20261007-chinese-local/adjudication.md",
    },
    {
        "batch": "M3-persons-20261007-chinese-local-final",
        "scope": "SU-000506-P0002 / baseline line 32647",
        "action": "retain 古神涂司; no patch",
        "limit": "wide address, mixed memory, or typo cause remains unresolved; do not assert a second person at the tomb",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-persons-20261007-chinese-local-final/adjudication.md",
    },
    {
        "batch": "M3-species-20261007-chinese-local",
        "scope": "SU-000798-P0036 and NOM-002314 successor",
        "action": "no source patch",
        "limit": "798 retains 古神体内 with bounded uncertainty; 2314 must preserve both the local 吉穷 narration and later 吉 memory naming; this candidate does not modify either",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-species-20261007-chinese-local/adjudication.md",
    },
    {
        "batch": "M3-organizations-20261007-chinese-final",
        "scope": "SU-002021-P0001 / baseline line 123343",
        "action": "retain 道古三脉皇族; no patch",
        "limit": "three royal branches reading is bounded; do not infer a unique character correction or generalize organization names",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-organizations-20261007-chinese-final/adjudication.md",
    },
    {
        "batch": "M3-canglong-three-20261007-chinese-final",
        "scope": "SU-001253-P0016 / baseline line 77676",
        "action": "retain 苍龙的声音; no patch",
        "limit": "exclude positive NOM-002145 use; preserve the bounded source ambiguity without guessing 苍老",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-canglong-three-20261007-chinese-final/adjudication.md",
    },
    {
        "batch": "M3-organizations-additions-20261011-chinese-final",
        "scope": "R004, R021, R036, R037, R042, R043, R044",
        "action": "do not modify source text; bounded unresolved dispositions only",
        "limit": "retain original forms and their concrete doubts; do not create independent objects or infer a corrective character from continuity alone",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md",
    },
    {
        "batch": "M3-qianfeng-20261007-chinese-local",
        "scope": "乾风 current name structure; SU-000450-P0018 mentioned only as local reference",
        "action": "no source patch from this A",
        "limit": "the independent 前锋→乾风 correction is included only under the persons P/C/A chain above; do not duplicate it here",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-qianfeng-20261007-chinese-local/adjudication.md",
    },
    {
        "batch": "M3-ji-20261007-chinese-final",
        "scope": "吉 / 吉穷 local interpretation successors",
        "action": "no source patch",
        "limit": "preserve each naming layer and its source voice; do not merge IDs, infer a typo, or erase either actual use",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-ji-20261007-chinese-final/adjudication.md",
    },
    {
        "batch": "M3-canglong-20261007-chinese-local",
        "scope": "苍龙阵义界 and eight Chinese-field successors",
        "action": "no source patch",
        "limit": "local semantic partition only; the two separate narrow source corrections are handled by M3-canglong-three",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-canglong-20261007-chinese-local/adjudication.md",
    },
    {
        "batch": "M3-hualing-20261007-chinese-local",
        "scope": "化灵草 N07 notes and evidence successors",
        "action": "no source patch",
        "limit": "correct a local item meaning only; retain dosage, duration and certainty boundaries",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-hualing-20261007-chinese-local/adjudication.md",
    },
    {
        "batch": "M3-ghost-illusion-20261007-chinese-final",
        "scope": "ghost illusion technique notes and actual uses",
        "action": "no source patch",
        "limit": "local semantic distinctions only; do not turn the claim into a source-text change or general ghost rule",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-ghost-illusion-20261007-chinese-final/adjudication.md",
    },
    {
        "batch": "M3-brush-20261011-chinese-final",
        "scope": "NOM-001663 notes and five localized reading dispositions",
        "action": "no source patch",
        "limit": "adjudicated note and locator successors only; do not copy them into source text",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-brush-20261011-chinese-final/adjudication.md",
    },
    {
        "batch": "M3-places-20261007-chinese-partial",
        "scope": "eight place-field successors; successor-05 returned locally",
        "action": "no source patch",
        "limit": "seven meaning successors and one bounded return; retain all source wording",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-places-20261007-chinese-partial/adjudication.md",
    },
)


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def require_inside(path: Path, root: Path, label: str) -> Path:
    resolved = path.resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise RuntimeError(f"{label} escapes its allowed directory: {resolved}") from exc
    return resolved


def verify_task_identity() -> None:
    identity_path = JOB_ROOT / "stdout.jsonl"
    first = identity_path.open("r", encoding="utf-8").readline()
    event = json.loads(first)
    if event.get("type") != "thread.started" or event.get("thread_id") != TASK_ID:
        raise RuntimeError("stdout.jsonl first event does not match this task's real identity")


def verify_locked_inputs() -> list[dict[str, Any]]:
    locked: list[dict[str, Any]] = []
    seen: set[str] = set()
    for rel, expected_hash, role in LOCKED_INPUTS:
        if rel in seen:
            raise RuntimeError(f"duplicate locked input path: {rel}")
        seen.add(rel)
        path = (REPO_ROOT / Path(rel)).resolve()
        try:
            path.relative_to(REPO_ROOT.resolve())
        except ValueError as exc:
            raise RuntimeError(f"input path escapes repository: {rel}") from exc
        raw = path.read_bytes()
        actual = sha256_bytes(raw)
        if actual != expected_hash:
            raise RuntimeError(f"locked input hash mismatch for {rel}: {actual}")
        locked.append(
            {
                "path": rel,
                "sha256": actual,
                "bytes": len(raw),
                "role": role,
            }
        )
    return locked


def source_record_paths() -> list[str]:
    return [
        rel
        for rel, _, _ in LOCKED_INPUTS
        if rel.startswith("build/cli-construction/")
        or rel.startswith("data/nomenclature/batches/attempts/")
    ]


def load_patch_sources() -> dict[str, dict[str, Any]]:
    payload_paths = {
        "measures": PACKAGE_META["measures"]["proposal_path"],
        "persons": PACKAGE_META["persons"]["proposal_path"],
        "species": PACKAGE_META["species"]["proposal_path"],
        "organizations": PACKAGE_META["organizations"]["proposal_path"],
        "canglong-three": PACKAGE_META["canglong-three"]["proposal_path"],
        "container-670": PACKAGE_META["container-670"]["proposal_path"],
        "camp-1518": PACKAGE_META["camp-1518"]["proposal_path"],
    }
    loaded = {key: read_json(REPO_ROOT / path) for key, path in payload_paths.items()}
    loaded["container-670"]["_replacement_payload"] = read_json(
        REPO_ROOT
        / "build/cli-construction/m3-670-container-evidence-20261007-cz/job-01/replacement-670P55.json"
    )
    return loaded


def raw_selected_records(payloads: dict[str, dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    output: dict[str, list[dict[str, Any]]] = {}
    for package in ("measures", "persons", "species", "organizations"):
        payload = payloads[package]
        if payload.get("baseline_sha256") != BASELINE_SHA256:
            raise RuntimeError(f"{package}: P payload targets another baseline")
        rows = payload.get("patches")
        if not isinstance(rows, list):
            raise RuntimeError(f"{package}: missing patches array")
        selected = [row for row in rows if row.get("patch_id") in PATCH_IDS[package]]
        if {row.get("patch_id") for row in selected} != set(PATCH_IDS[package]):
            raise RuntimeError(f"{package}: P patch set differs from the A-adopted set")
        if any(row.get("status") != "proposed" for row in selected):
            raise RuntimeError(f"{package}: source P records are not still proposed")
        output[package] = selected

    canglong_rows = payloads["canglong-three"].get("proposals", [])
    chosen_canglong: list[dict[str, Any]] = []
    for proposal in canglong_rows:
        proposal_id = proposal.get("proposal_id")
        if proposal_id not in PATCH_IDS["canglong-three"]:
            continue
        chosen_canglong.append(
            {
                "patch_id": proposal_id,
                "issue_id": f"ISSUE-JOB02-CANGLONG-{proposal_id.rsplit('-', 1)[-1]}",
                "status": "proposed",
                "kind": proposal["kind"],
                "source_line": proposal["baseline_source_line"],
                "expected": proposal["old"],
                "replacement": proposal["new"],
                "expected_occurrences": proposal["expected_occurrences_in_anchor"],
                "reason": proposal["reason"],
                "depends_on": [],
                "_proposal": proposal,
            }
        )
    if {row["patch_id"] for row in chosen_canglong} != set(PATCH_IDS["canglong-three"]):
        raise RuntimeError("canglong-three: A-adopted two-patch set is incomplete")
    output["canglong-three"] = chosen_canglong

    container = payloads["container-670"].get("candidate_patch_record")
    camp = payloads["camp-1518"].get("candidate_patch_record")
    if not isinstance(container, dict) or container.get("patch_id") != PATCH_IDS["container-670"][0]:
        raise RuntimeError("670: P candidate record differs from A-adopted patch")
    if not isinstance(camp, dict) or camp.get("patch_id") != PATCH_IDS["camp-1518"][0]:
        raise RuntimeError("1518: P candidate record differs from A-adopted patch")
    if container.get("status") != "proposed" or camp.get("status") != "proposed":
        raise RuntimeError("670 or 1518 P candidate unexpectedly changed lifecycle state")
    output["container-670"] = [container]
    output["camp-1518"] = [camp]

    total = sum(len(rows) for rows in output.values())
    if total != 30:
        raise RuntimeError(f"expected 30 adopted source patches, found {total}")
    return output


def anchor_record_for(
    package: str,
    raw_record: dict[str, Any],
    payloads: dict[str, dict[str, Any]],
) -> tuple[str, str, dict[str, Any]]:
    line = int(raw_record.get("source_line", raw_record.get("baseline_source_line", 0)))
    if package in {"measures", "persons", "species", "organizations"}:
        anchor_path = REPO_ROOT / PACKAGE_META[package]["anchor_path"]
        document = read_json(anchor_path)
        rows = document if isinstance(document, list) else document.get(
            "anchors", document.get("points", [])
        )
        candidates = [row for row in rows if row.get("source_line") == line]
        patch_id = raw_record["patch_id"]
        matching = [
            row
            for row in candidates
            if row.get("patch_id") == patch_id or row.get("patch_id") is None
        ]
        if package != "organizations":
            matching = [row for row in candidates if row.get("patch_id") == patch_id]
        if len(matching) != 1:
            raise RuntimeError(f"{package}: expected one P full-line anchor at {line}")
        anchor = matching[0]
        paragraph_id = anchor.get("paragraph_id") or anchor.get("anchor")
        full_line = (
            anchor.get("baseline_full_line")
            or anchor.get("baseline_entire_line")
            or anchor.get("baseline_line")
        )
        return str(paragraph_id), str(full_line), anchor

    if package == "canglong-three":
        proposal = raw_record["_proposal"]
        return (
            proposal["paragraph_id"],
            proposal["exact_baseline_anchor"],
            proposal,
        )
    if package == "container-670":
        anchor = payloads[package]["anchor_attestation"]
        return anchor["stable_paragraph_id"], anchor["full_expected_line"], anchor
    if package == "camp-1518":
        target = payloads[package]["target"]
        return target["paragraph_id"], target["exact_original_anchor"], target
    raise RuntimeError(f"unknown source package: {package}")


def normalize_patch(
    package: str,
    raw_record: dict[str, Any],
) -> dict[str, Any]:
    patch_id = raw_record.get("patch_id")
    if patch_id not in ADJUDICATED_REASONS:
        raise RuntimeError(f"no explicit A rationale recorded for {patch_id}")
    if package == "canglong-three":
        record = {
            key: raw_record[key]
            for key in (
                "patch_id",
                "issue_id",
                "status",
                "kind",
                "source_line",
                "expected",
                "replacement",
                "expected_occurrences",
                "depends_on",
            )
        }
    else:
        record = {
            key: value
            for key, value in raw_record.items()
            if not key.startswith("_")
            and key
            in {
                "patch_id",
                "issue_id",
                "status",
                "kind",
                "source_line",
                "expected",
                "replacement",
                "expected_occurrences",
                "reason",
                "depends_on",
            }
        }
    if record.get("status") != "proposed":
        raise RuntimeError(f"{patch_id}: source proposal no longer has proposed status")
    record["status"] = "approved"
    record["reason"] = ADJUDICATED_REASONS[patch_id]
    return record


def issue_row_for(
    patch: dict[str, Any],
    paragraph_id: str,
    baseline_line: str,
    package: str,
) -> dict[str, str]:
    replacement = patch["replacement"]
    new = replacement[0] if isinstance(replacement, list) else replacement
    observed = patch["expected"] if patch["kind"] == "replace_text" else baseline_line
    return {
        "issue_id": patch["issue_id"],
        "severity": "high",
        "category": "source-correction",
        "status": "detected",
        "source_location": f"{patch['source_line']};{paragraph_id}",
        "observed": observed,
        "proposal": new,
        "confidence": "bounded",
        "evidence_or_next_action": "See this candidate's locked P/C/A lineage; formal issue registration remains with the main task.",
        "notes": f"Local generator support for {package} only; not a formal project issue or receipt.",
    }


def make_candidate_issue_bytes(
    repo_issue_path: Path,
    candidate_patches: list[dict[str, Any]],
    paragraphs_by_line: dict[int, Any],
    package_by_patch_id: dict[str, str],
) -> tuple[bytes, list[str]]:
    with repo_issue_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    if not rows or tuple(rows[0]) != (
        "issue_id",
        "severity",
        "category",
        "status",
        "source_location",
        "observed",
        "proposal",
        "confidence",
        "evidence_or_next_action",
        "notes",
    ):
        raise RuntimeError("formal issues.tsv header differs from the pipeline contract")
    header = rows[0]
    known = {row[0] for row in rows[1:] if row}
    added: list[str] = []
    new_rows: list[list[str]] = []
    for patch in candidate_patches:
        issue_id = patch["issue_id"]
        if issue_id in known:
            continue
        line = int(patch["source_line"])
        paragraph = paragraphs_by_line.get(line)
        if paragraph is None:
            raise RuntimeError(f"no paragraph for proposed issue source line {line}")
        package = package_by_patch_id[patch["patch_id"]]
        provisional = issue_row_for(
            patch,
            paragraph.paragraph_id,
            paragraph.zh_diplomatic,
            package,
        )
        new_rows.append([provisional[column] for column in header])
        known.add(issue_id)
        added.append(issue_id)
    import io

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\r\n")
    writer.writerows(rows)
    writer.writerows(new_rows)
    return buffer.getvalue().encode("utf-8"), added


def validate_patch_source_anchors(
    package_rows: dict[str, list[dict[str, Any]]],
    payloads: dict[str, dict[str, Any]],
    baseline_lines: list[str],
) -> tuple[list[dict[str, Any]], dict[str, str], dict[str, str]]:
    additions: list[dict[str, Any]] = []
    package_by_patch: dict[str, str] = {}
    full_lines_by_patch: dict[str, str] = {}
    for package, rows in package_rows.items():
        meta = PACKAGE_META[package]
        for raw in rows:
            patch = normalize_patch(package, raw)
            patch_id = patch["patch_id"]
            line_number = int(patch["source_line"])
            if not 1 <= line_number <= len(baseline_lines):
                raise RuntimeError(f"{patch_id}: source line is outside the baseline")
            paragraph_id, locked_full_line, anchor = anchor_record_for(package, raw, payloads)
            baseline_line = baseline_lines[line_number - 1]
            if baseline_line != locked_full_line:
                raise RuntimeError(f"{patch_id}: P's complete line anchor differs from baseline")
            if anchor.get("baseline_sha256", BASELINE_SHA256) != BASELINE_SHA256:
                raise RuntimeError(f"{patch_id}: P anchor is not bound to the immutable baseline")
            full_line_hash = sha256_text(baseline_line)
            declared_line_hash = (
                anchor.get("baseline_line_sha256")
                or anchor.get("baseline_line_sha256_utf8_without_eol")
                or anchor.get("baseline_line_utf8_without_newline_sha256")
                or anchor.get("expected_line_sha256")
            )
            if declared_line_hash and declared_line_hash != full_line_hash:
                raise RuntimeError(f"{patch_id}: P's full-line hash differs from baseline")
            if patch["kind"] == "replace_line":
                if patch["expected"] != baseline_line:
                    raise RuntimeError(f"{patch_id}: replace_line expected full anchor mismatch")
                if not isinstance(patch["replacement"], list) or len(patch["replacement"]) != 1:
                    raise RuntimeError(f"{patch_id}: adopted replacement must preserve one physical line")
                new_line = patch["replacement"][0]
                expected_occurrences = 1
            elif patch["kind"] == "replace_text":
                expected = patch["expected"]
                old_count = baseline_line.count(expected)
                expected_occurrences = patch.get("expected_occurrences")
                if not isinstance(expected_occurrences, int) or expected_occurrences != old_count:
                    raise RuntimeError(
                        f"{patch_id}: expected_occurrences {expected_occurrences!r} != baseline count {old_count}"
                    )
                new_line = baseline_line.replace(expected, patch["replacement"])
            else:
                raise RuntimeError(f"{patch_id}: unsupported adopted patch kind")

            anchor_new = (
                anchor.get("proposed_full_line")
                or anchor.get("new_baseline_layer_entire_line")
                or anchor.get("critical_after_proposed")
                or anchor.get("proposed_line")
            )
            if anchor_new and anchor_new != new_line:
                raise RuntimeError(f"{patch_id}: generated exact replacement differs from P anchor")
            if package == "container-670":
                replacement = payloads[package]["_replacement_payload"]["source_issue_670"]
                if replacement.get("paragraph_id") != paragraph_id:
                    raise RuntimeError(f"{patch_id}: exact replacement payload paragraph differs from P anchor")
                if replacement.get("current_exact_text") != baseline_line:
                    raise RuntimeError(f"{patch_id}: exact replacement payload source differs from immutable line")
                if replacement.get("proposed_exact_text") != new_line:
                    raise RuntimeError(f"{patch_id}: exact replacement payload output differs from candidate line")
            if len(new_line.splitlines()) != 1 or "\r" in new_line or "\n" in new_line:
                raise RuntimeError(f"{patch_id}: replacement would change a physical line boundary")
            if not paragraph_id or not paragraph_id.startswith("SU-"):
                raise RuntimeError(f"{patch_id}: missing stable source paragraph ID")

            package_by_patch[patch_id] = package
            full_lines_by_patch[patch_id] = baseline_line
            additions.append(
                {
                    "package": package,
                    "patch_id": patch_id,
                    "issue_id": patch["issue_id"],
                    "source_line": line_number,
                    "paragraph_id": paragraph_id,
                    "baseline_sha256": BASELINE_SHA256,
                    "baseline_line": baseline_line,
                    "baseline_line_sha256_utf8_without_eol": full_line_hash,
                    "expected": patch["expected"],
                    "replacement": patch["replacement"],
                    "expected_occurrences": expected_occurrences,
                    "actual_expected_occurrences_in_full_baseline_line": (
                        1 if patch["kind"] == "replace_line" else baseline_line.count(patch["expected"])
                    ),
                    "replacement_line": new_line,
                    "replacement_line_sha256_utf8_without_eol": sha256_text(new_line),
                    "candidate_record": patch,
                    "producer_proposal_record": {
                        key: value for key, value in raw.items() if not key.startswith("_")
                    },
                    "producer_task_id": meta["producer_task_id"],
                    "counter_task_id": meta["counter_task_id"],
                    "adjudicator_task_id": meta["adjudicator_task_id"],
                    "proposal_path": meta["proposal_path"],
                    "proposal_sha256": meta["proposal_hash"],
                    "anchor_path": meta["anchor_path"],
                    "anchor_sha256": meta["anchor_hash"],
                    "counter_review_path": meta["counter_path"],
                    "counter_review_sha256": meta["counter_hash"],
                    "adjudication_path": meta["adjudication_path"],
                    "adjudication_sha256": meta["adjudication_hash"],
                    "p_full_line_anchor": anchor,
                    "lifecycle": {
                        "producer_source_status": raw.get("status", "proposed"),
                        "candidate_ledger_status": "approved for isolated materialization only",
                        "formal_patch_registration": "not performed",
                        "formal_acceptance_or_receipt": "not asserted",
                    },
                }
            )
    if len({row["source_line"] for row in additions}) != len(additions):
        raise RuntimeError("two adopted source patches land on the same baseline line")
    if len({row["patch_id"] for row in additions}) != len(additions):
        raise RuntimeError("duplicate adopted source patch IDs")
    return additions, package_by_patch, full_lines_by_patch


def serialize_current_jsonl_matches(
    path: Path,
    records: list[Any],
    key: str,
    allowed_different_fields: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    count = 0
    differences: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for index, record in enumerate(records, start=1):
            line = handle.readline()
            if not line:
                raise RuntimeError(f"current {key} manifest ended at row {index}")
            actual = json.loads(line)
            expected = asdict(record)
            if actual != expected:
                changed_fields = sorted(
                    field
                    for field in actual.keys() | expected.keys()
                    if actual.get(field) != expected.get(field)
                )
                unexpected = sorted(set(changed_fields) - set(allowed_different_fields))
                if unexpected:
                    raise RuntimeError(
                        f"current {key} manifest differs from pipeline row {index} in {unexpected}"
                    )
                differences.append(
                    {
                        "row": index,
                        "record_id": actual.get("source_unit_id", actual.get("paragraph_id")),
                        "fields": changed_fields,
                        "existing_values": {field: actual.get(field) for field in changed_fields},
                        "pipeline_values": {field: expected.get(field) for field in changed_fields},
                    }
                )
            count += 1
        if handle.readline():
            raise RuntimeError(f"current {key} manifest contains extra rows")
    return {
        "rows_checked": count,
        "exact_match": not differences,
        "allowed_differences": differences,
    }


def build_source_version(
    pipeline: Any,
    config: dict[str, Any],
    expected_critical_hash: str | None = None,
) -> dict[str, Any]:
    pipeline.validate_baseline_manifest(config)
    pipeline.validate_patch_ledger(read_json((pipeline.ROOT / config["patches_path"]).resolve()), config)
    raw, source_text, original_lines, source_stats = pipeline.read_and_validate_baseline(config)
    del raw
    records, patch_log = pipeline.apply_patches(original_lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_bytes = critical_text.encode("utf-8")
    critical_hash = pipeline.sha256_bytes(critical_bytes)
    if expected_critical_hash and critical_hash != expected_critical_hash:
        raise RuntimeError(f"standard pipeline rebuilt {critical_hash}, expected {expected_critical_hash}")
    corpus = pipeline.segment_corpus(records, original_lines, config)
    return {
        "source_text": source_text,
        "source_stats": source_stats,
        "original_lines": original_lines,
        "records": records,
        "patch_log": patch_log,
        "critical_text": critical_text,
        "critical_bytes": critical_bytes,
        "critical_sha256": critical_hash,
        "corpus": corpus,
    }


def write_json(path: Path, value: Any, stage: Path) -> None:
    path = require_inside(path, stage, "output file")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def write_bytes(path: Path, raw: bytes, stage: Path) -> None:
    path = require_inside(path, stage, "output file")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def write_text(path: Path, value: str, stage: Path) -> None:
    write_bytes(path, value.encode("utf-8"), stage)


def make_delivery(
    candidate_name: str,
    critical_hash: str,
    patch_total: int,
    group_counts: dict[str, int],
    changed_paragraphs: int,
    changed_units: int,
    paragraphs_hash: str,
    source_units_hash: str,
    project_patch_hash: str,
    source_unit_manifest_differences: list[dict[str, Any]],
) -> str:
    counts = "、".join(f"{name} {count}" for name, count in group_counts.items())
    if source_unit_manifest_differences:
        drift_ids = "、".join(item["record_id"] for item in source_unit_manifest_differences)
        manifest_note = (
            f"现有根 `source-units.jsonl`（锁 `{CURRENT_SOURCE_UNITS_SHA256}`）与标准管线按当前critical重建的基底清单在"
            f" {len(source_unit_manifest_differences)} 个源单元的 `critical_sha256` 不同：{drift_ids}。"
            "其余行字段、ID和顺序均吻合；本候选按标准管线生成的新源单元清单未沿用这些旧哈希。该输入差异保留在机械验证记录中，未改写根清单。"
        )
    else:
        manifest_note = "现有根源单元及段落清单均与标准管线按当前critical重建的结果逐项一致。"
    return f"""# 中文源文候选交付

本任务真实身份：`{TASK_ID}`（取本 job 的 `stdout.jsonl` 首个 `thread.started.thread_id`）。角色为源文交付准备；未代签 P/C/A 或治理收据。

## 候选内容

候选目录：`{candidate_name}/`。以不可变底本 `{BASELINE_SHA256}` 与现行正式补丁账本 `{CURRENT_PATCHES_SHA256}` 为基底，采用七条已完成 P→C→A 的源文裁定，共 {patch_total} 条：{counts}。新候选critical：`{critical_hash}`；段落清单：`{paragraphs_hash}`；源单元清单：`{source_units_hash}`。

候选中有 {changed_paragraphs} 个稳定段落和 {changed_units} 个源单元的 critical 内容受影响；段落 ID、源单元 ID、原序、章界、基线物理行和底本字节均保持。完整逐行旧/新锚、行哈希、段落及源单元哈希和 P/C/A 文件锁见 `source-patch-lineage.json` 与 `source-version-impact.json`。

{manifest_note}

候选账本包含现行补丁原记录，并追加30条由 A 明确采用的修订。新记录使用 `novel_pipeline.py` 接口所需的 `approved` 状态，仅为隔离候选生成新critical；正式 `data/editorial/patches.json` 哈希仍为 `{project_patch_hash}`，未写根目录 issues、patches、critical、manifest、M2 快照或收据。没有正式合并、正式接受或 M3 通过声明。

## 保留原字及非源文后继

未把说明、notes、claim、登记字段、英语最低读法或义界变化改写成源patch。明确保留：1969P3数量修饰未决；506P2“古神涂司”；798P36“古神体内”及2314吉／吉穷的有限未决；组织2021P1“道古三脉皇族”；苍龙三案1253P16“苍龙的声音”；新组织A的 R004、R021、R036、R037、R042、R043、R044七项未决。乾风、吉、苍龙阵、化灵草、鬼魂幻人、点仙笔和地名的notes/claim/字段后继另列为非源文处分；乾风450P18的源修只在人物P/C/A链计一次。

670P55 使用 C/A 纠正过定位错误后的理由，采用范围只限该行“仙→天”；1518P10只采用“界外→界内”，不扩到P30、1537或其它用例。苍龙三案仅采用1265P37、1406P24两处，不改1253P16。原始 P/C/A 工件及其原字节保存在 `source-records/` 镜像并由锁清单绑定；P原理由未被改写。

## 只读验证和后续依赖

现行基线critical经标准管线内存重建得到 `{CURRENT_CRITICAL_SHA256}`，与已锁当前critical一致；候选通过标准补丁契约、完整基线行锚、expected occurrence、稳定段落及源单元结构核验。机械验证结果在 `read-only-verification.json`。M2快照 `{CURRENT_M2_SNAPSHOT_SHA256}` 及旧中文projection `{CURRENT_M2_PROJECTION_SHA256}` 保持原版本；本任务没有生成新快照或PROJECT责任。

若根选择受控安装该源后继，需按实际字节重绑受影响的中文投影、M2/M3来源锚及相关名称用法；这 {changed_paragraphs} 个段落的英语依赖变旧，须依其适用链重核。已接受M1/M2状态不会由本候选自动改变。完整依赖说明见 `source-version-impact.json`。

## 最小复现入口

在全新 job 子目录运行：

```powershell
python -B prepare_source_candidate.py --output-root candidate-reproduction-01
```

脚本只会在自身 job 下新建指定输出目录；它会核验固定输入哈希，创建最小本地管线输入副本，再调用标准管线的 `validate_baseline_manifest`、`validate_patch_ledger`、`read_and_validate_baseline`、`apply_patches` 和 `segment_corpus`。本次实际生成文件与逐项锁见 `handoff-locks.json`。候选已冻结，交独立版本核验。
"""


def create_candidate(output_relative: Path) -> dict[str, Any]:
    if output_relative.is_absolute() or ".." in output_relative.parts:
        raise RuntimeError("--output-root must be a relative path contained in this job")
    final_root = require_inside(JOB_ROOT / output_relative, JOB_ROOT, "candidate output root")
    if final_root == JOB_ROOT:
        raise RuntimeError("candidate output root cannot be the job root")
    if final_root.exists():
        raise RuntimeError(f"candidate output already exists and is frozen: {final_root}")
    final_root.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".source-candidate-stage-", dir=JOB_ROOT)).resolve()
    require_inside(stage, JOB_ROOT, "staging output root")
    try:
        return _create_candidate_in_stage(stage, final_root, output_relative.as_posix())
    except Exception:
        # An incomplete stage is intentionally left under this job for inspection.
        raise


def _create_candidate_in_stage(stage: Path, final_root: Path, candidate_name: str) -> dict[str, Any]:
    locked = verify_locked_inputs()
    first_event = json.loads((JOB_ROOT / "stdout.jsonl").open("r", encoding="utf-8").readline())
    if first_event.get("thread_id") != TASK_ID:
        raise RuntimeError("task identity changed while preparing candidate")

    source_paths = source_record_paths()
    for rel in source_paths:
        src = (REPO_ROOT / Path(rel)).resolve()
        dst = stage / "source-records" / Path(rel)
        write_bytes(dst, src.read_bytes(), stage)

    import importlib

    sys.path.insert(0, str(REPO_ROOT))
    pipeline = importlib.import_module("scripts.novel_pipeline")
    pipeline_root = stage / "pipeline-root"
    require_inside(pipeline_root, stage, "pipeline input root")
    pipeline_root.mkdir(parents=True)
    pipeline.ROOT = pipeline_root

    for rel in ("仙逆.txt", "source-cleaning-log.md"):
        source = REPO_ROOT / rel
        destination = pipeline_root / rel
        write_bytes(destination, source.read_bytes(), stage)
    baseline_manifest = REPO_ROOT / "data/source/baseline.json"
    write_bytes(pipeline_root / "data/source/baseline.json", baseline_manifest.read_bytes(), stage)

    current_patch_raw = (REPO_ROOT / "data/editorial/patches.json").read_bytes()
    write_bytes(stage / "baseline-patches.json", current_patch_raw, stage)
    config = read_json(REPO_ROOT / "project.json")
    config["patches_path"] = "../candidate-patches.json"
    config["build_dir"] = "../candidate-build"
    baseline_config = dict(config)
    baseline_config["patches_path"] = "../baseline-patches.json"
    write_json(stage / "candidate-project.json", config, stage)

    payloads = load_patch_sources()
    package_rows = raw_selected_records(payloads)
    baseline_bytes = (pipeline_root / config["source_path"]).read_bytes()
    if sha256_bytes(baseline_bytes) != BASELINE_SHA256:
        raise RuntimeError("job-local immutable baseline copy failed its hash lock")
    decoded = baseline_bytes.decode("utf-8", errors="strict")
    baseline_lines = decoded[:-2].split("\r\n")
    if len(baseline_lines) != 126983 or not decoded.endswith("\r\n"):
        raise RuntimeError("job-local immutable baseline line structure differs from its lock")

    checked_anchors, package_by_patch, full_lines_by_patch = validate_patch_source_anchors(
        package_rows, payloads, baseline_lines
    )
    raw_by_patch = {
        raw["patch_id"]: raw
        for rows in package_rows.values()
        for raw in rows
    }
    candidate_additions = [
        {
            "package": item["package"],
            "raw": raw_by_patch[item["patch_id"]],
            "candidate": item["candidate_record"],
            "source_anchor_check": item,
        }
        for item in checked_anchors
    ]

    # Candidate input issue rows are local validator support; formal issues.tsv is untouched.
    current_issue_path = REPO_ROOT / "data/editorial/issues.tsv"
    with current_issue_path.open("r", encoding="utf-8-sig", newline="") as handle:
        issue_rows = list(csv.reader(handle, delimiter="\t"))
    if not issue_rows or tuple(issue_rows[0]) != tuple(pipeline.ISSUE_HEADER):
        raise RuntimeError("current issue registry does not match novel_pipeline contract")

    # First build the unchanged current source from a local copy of the formal ledger.
    (pipeline_root / "data/editorial").mkdir(parents=True, exist_ok=True)
    base_issues_bytes, _ = make_candidate_issue_bytes(
        current_issue_path,
        [],
        {},
        {},
    )
    write_bytes(pipeline_root / "data/editorial/issues.tsv", base_issues_bytes, stage)
    base_state = build_source_version(pipeline, baseline_config, CURRENT_CRITICAL_SHA256)
    base_corpus = base_state["corpus"]
    paragraph_input = REPO_ROOT / "build/manifests/paragraphs.jsonl"
    unit_input = REPO_ROOT / "build/manifests/source-units.jsonl"
    paragraph_manifest_comparison = serialize_current_jsonl_matches(
        paragraph_input, base_corpus.paragraphs, "paragraph"
    )
    unit_manifest_comparison = serialize_current_jsonl_matches(
        unit_input,
        base_corpus.units,
        "source-unit",
        allowed_different_fields=frozenset({"critical_sha256"}),
    )

    paragraph_by_line = {paragraph.source_line: paragraph for paragraph in base_corpus.paragraphs}
    candidate_patches = [item["candidate"] for item in candidate_additions]
    candidate_issues_bytes, provisional_issue_ids = make_candidate_issue_bytes(
        current_issue_path,
        candidate_patches,
        paragraph_by_line,
        package_by_patch,
    )
    write_bytes(pipeline_root / "data/editorial/issues.tsv", candidate_issues_bytes, stage)

    base_patch_doc = read_json(REPO_ROOT / "data/editorial/patches.json")
    candidate_patch_doc = json.loads(json.dumps(base_patch_doc, ensure_ascii=False))
    existing_ids = {record["patch_id"] for record in candidate_patch_doc["patches"]}
    existing_issue_ids = {row["issue_id"] for row in candidate_patch_doc["patches"]}
    for item in candidate_additions:
        patch = item["candidate"]
        if patch["patch_id"] in existing_ids:
            raise RuntimeError(f"candidate patch ID already exists in formal baseline: {patch['patch_id']}")
        if patch["issue_id"] in existing_issue_ids and patch["issue_id"] not in {
            row[0] for row in issue_rows[1:] if row
        }:
            raise RuntimeError(f"candidate issue ID is reused by another patch: {patch['issue_id']}")
        existing_ids.add(patch["patch_id"])
        existing_issue_ids.add(patch["issue_id"])
        candidate_patch_doc["patches"].append(patch)

    if candidate_patch_doc.get("baseline_sha256") != BASELINE_SHA256:
        raise RuntimeError("candidate ledger baseline binding mismatch")
    write_json(stage / "candidate-patches.json", candidate_patch_doc, stage)

    # Apply only the existing pipeline's validation, patching, and segmentation functions.
    candidate_state = build_source_version(pipeline, config)
    candidate_corpus = candidate_state["corpus"]
    if len(candidate_state["records"]) != len(base_state["records"]):
        raise RuntimeError("candidate changed the physical line count")
    changed_lines: list[int] = []
    base_record_by_line = {record.source_line: record for record in base_state["records"]}
    candidate_record_by_line = {record.source_line: record for record in candidate_state["records"]}
    for line_number in sorted(base_record_by_line):
        old = base_record_by_line[line_number]
        new = candidate_record_by_line[line_number]
        if old.text != new.text:
            changed_lines.append(line_number)
    expected_lines = sorted(int(patch["source_line"]) for patch in candidate_patches)
    if changed_lines != expected_lines:
        raise RuntimeError(
            f"candidate changed lines outside the adopted patch set: {changed_lines!r}"
        )

    base_units = {unit.source_unit_id: unit for unit in base_corpus.units}
    new_units = {unit.source_unit_id: unit for unit in candidate_corpus.units}
    base_paragraphs = {paragraph.paragraph_id: paragraph for paragraph in base_corpus.paragraphs}
    new_paragraphs = {paragraph.paragraph_id: paragraph for paragraph in candidate_corpus.paragraphs}
    if list(base_units) != list(new_units) or list(base_paragraphs) != list(new_paragraphs):
        raise RuntimeError("candidate changed source-unit or paragraph IDs/order")
    if base_corpus.coverage["structure_signature_sha256"] != candidate_corpus.coverage["structure_signature_sha256"]:
        raise RuntimeError("candidate changed the structural signature")
    if base_corpus.coverage["topology_signature_sha256"] != candidate_corpus.coverage["topology_signature_sha256"]:
        raise RuntimeError("candidate changed source topology")

    paragraph_by_line_candidate = {
        paragraph.source_line: paragraph for paragraph in candidate_corpus.paragraphs
    }
    unit_for_paragraph = {
        unit.source_unit_id: unit for unit in candidate_corpus.units
    }
    base_unit_for_paragraph = {unit.source_unit_id: unit for unit in base_corpus.units}
    lineage: list[dict[str, Any]] = []
    for item in candidate_additions:
        package = item["package"]
        raw = item["raw"]
        patch = item["candidate"]
        patch_id = patch["patch_id"]
        line_number = int(patch["source_line"])
        paragraph_id, full_line, anchor = anchor_record_for(package, raw, payloads)
        base_paragraph = base_paragraphs.get(paragraph_id)
        new_paragraph = new_paragraphs.get(paragraph_id)
        if base_paragraph is None or new_paragraph is None:
            raise RuntimeError(f"{patch_id}: stable paragraph missing from generated manifests")
        if base_paragraph.source_line != line_number or new_paragraph.source_line != line_number:
            raise RuntimeError(f"{patch_id}: generated paragraph source line mismatch")
        if base_paragraph.zh_diplomatic != full_line:
            raise RuntimeError(f"{patch_id}: generated diplomatic text differs from full P anchor")
        old_line = base_record_by_line[line_number].text
        new_line = candidate_record_by_line[line_number].text
        if full_lines_by_patch[patch_id] != old_line:
            raise RuntimeError(f"{patch_id}: an existing patch changed the target before candidate application")
        if patch_id not in new_paragraph.patch_ids:
            raise RuntimeError(f"{patch_id}: generated paragraph manifest lacks applied patch ID")
        old_unit = base_units[base_paragraph.source_unit_id]
        new_unit = new_units[new_paragraph.source_unit_id]
        lineage.append(
            {
                "package": package,
                "patch_id": patch_id,
                "issue_id": patch["issue_id"],
                "baseline_sha256": BASELINE_SHA256,
                "baseline_source_line": line_number,
                "stable_source_unit_id": base_paragraph.source_unit_id,
                "stable_paragraph_id": paragraph_id,
                "expected_occurrences": (
                    1 if patch["kind"] == "replace_line" else patch["expected_occurrences"]
                ),
                "full_baseline_line": full_line,
                "full_baseline_line_sha256_utf8_without_eol": sha256_text(full_line),
                "old_critical_line": old_line,
                "old_critical_line_sha256_utf8_without_eol": sha256_text(old_line),
                "new_critical_line": new_line,
                "new_critical_line_sha256_utf8_without_eol": sha256_text(new_line),
                "old_paragraph_sha256": base_paragraph.critical_sha256,
                "new_paragraph_sha256": new_paragraph.critical_sha256,
                "old_source_unit_critical_sha256": old_unit.critical_sha256,
                "new_source_unit_critical_sha256": new_unit.critical_sha256,
                "candidate_patch_record": patch,
                "original_producer_proposal_record": {
                    key: value for key, value in raw.items() if not key.startswith("_")
                },
                "adjudicated_reason_used": patch["reason"],
                "producer_task_id": PACKAGE_META[package]["producer_task_id"],
                "counter_task_id": PACKAGE_META[package]["counter_task_id"],
                "adjudicator_task_id": PACKAGE_META[package]["adjudicator_task_id"],
                "proposal_path": PACKAGE_META[package]["proposal_path"],
                "proposal_sha256": PACKAGE_META[package]["proposal_hash"],
                "anchor_path": PACKAGE_META[package]["anchor_path"],
                "anchor_sha256": PACKAGE_META[package]["anchor_hash"],
                "counter_review_path": PACKAGE_META[package]["counter_path"],
                "counter_review_sha256": PACKAGE_META[package]["counter_hash"],
                "adjudication_path": PACKAGE_META[package]["adjudication_path"],
                "adjudication_sha256": PACKAGE_META[package]["adjudication_hash"],
                "p_anchor_record": anchor,
                "candidate_activation": "approved status is local to this candidate materialization",
                "formal_installation": False,
            }
        )
    if len({row["stable_paragraph_id"] for row in lineage}) != len(lineage):
        raise RuntimeError("more than one adopted patch maps to the same source paragraph")

    applied_log_by_id = {row["patch_id"]: row for row in candidate_state["patch_log"]}
    if not set(PATCH_IDS["measures"] + PATCH_IDS["persons"] + PATCH_IDS["species"] + PATCH_IDS["organizations"] + PATCH_IDS["canglong-three"] + PATCH_IDS["container-670"] + PATCH_IDS["camp-1518"]).issubset(applied_log_by_id):
        raise RuntimeError("pipeline patch log omits one or more adopted patch IDs")
    for row in lineage:
        applied = applied_log_by_id[row["patch_id"]]
        if applied.get("applied_occurrences") != 1:
            raise RuntimeError(f"{row['patch_id']}: pipeline applied count is not exactly one")

    candidate_build = stage / "candidate-build"
    write_bytes(candidate_build / "zh-critical.txt", candidate_state["critical_bytes"], stage)
    pipeline.write_jsonl(candidate_build / "manifests/volumes.jsonl", (asdict(item) for item in candidate_corpus.volumes))
    pipeline.write_jsonl(candidate_build / "manifests/source-units.jsonl", (asdict(item) for item in candidate_corpus.units))
    pipeline.write_jsonl(candidate_build / "manifests/paragraphs.jsonl", (asdict(item) for item in candidate_corpus.paragraphs))
    pipeline.write_jsonl(candidate_build / "manifests/paratext.jsonl", (asdict(item) for item in candidate_corpus.paratext_paragraphs))
    pipeline.write_jsonl(candidate_build / "manifests/patch-log.jsonl", candidate_state["patch_log"])

    candidate_paragraph_manifest = candidate_build / "manifests/paragraphs.jsonl"
    candidate_source_unit_manifest = candidate_build / "manifests/source-units.jsonl"
    paragraphs_hash = sha256_bytes(candidate_paragraph_manifest.read_bytes())
    source_units_hash = sha256_bytes(candidate_source_unit_manifest.read_bytes())
    changed_paragraph_ids = [
        paragraph_id
        for paragraph_id in base_paragraphs
        if base_paragraphs[paragraph_id].critical_sha256 != new_paragraphs[paragraph_id].critical_sha256
    ]
    changed_unit_ids = [
        unit_id
        for unit_id in base_units
        if base_units[unit_id].critical_sha256 != new_units[unit_id].critical_sha256
    ]
    if set(changed_paragraph_ids) != {row["stable_paragraph_id"] for row in lineage}:
        raise RuntimeError("changed paragraphs do not match the adopted source patch anchors")

    write_json(stage / "source-patch-lineage.json", {"schema_version": 1, "patches": lineage}, stage)
    write_json(
        stage / "candidate-patch-additions.json",
        {
            "schema_version": 1,
            "candidate_only": True,
            "source_patch_count": len(candidate_patches),
            "groups": {name: len(rows) for name, rows in package_rows.items()},
            "proposal_lifecycle": "original P records remain proposed in their locked source files",
            "candidate_ledger_status": "approved only to let the existing pipeline materialize this isolated candidate",
            "formal_issue_rows_added": len(provisional_issue_ids),
            "formal_registration_performed": False,
            "patches": candidate_patches,
            "issue_ids_requiring_formal_root_registration_or_mapping": provisional_issue_ids,
        },
        stage,
    )

    no_source = []
    for item in NO_SOURCE_DECISIONS:
        path = item["adjudication_path"]
        lock = next(entry for entry in locked if entry["path"] == path)
        no_source.append({**item, "adjudication_sha256": lock["sha256"], "source_patch_added": False})
    write_json(
        stage / "non-source-dispositions.json",
        {
            "schema_version": 1,
            "purpose": "scope exclusions and non-source successors checked for this source-only delivery",
            "items": no_source,
        },
        stage,
    )

    group_counts = {name: len(rows) for name, rows in package_rows.items()}
    impact = {
        "schema_version": 1,
        "candidate_source_version": {
            "baseline_sha256": BASELINE_SHA256,
            "base_patches_sha256": CURRENT_PATCHES_SHA256,
            "base_critical_sha256": base_state["critical_sha256"],
            "candidate_patch_ledger_sha256": sha256_bytes((stage / "candidate-patches.json").read_bytes()),
            "candidate_critical_sha256": candidate_state["critical_sha256"],
            "candidate_paragraph_manifest_sha256": paragraphs_hash,
            "candidate_source_unit_manifest_sha256": source_units_hash,
        },
        "counts": {
            "adopted_source_patches": len(lineage),
            "changed_physical_source_lines": len(changed_lines),
            "changed_stable_paragraphs": len(changed_paragraph_ids),
            "changed_source_units": len(changed_unit_ids),
            "source_units_total": len(candidate_corpus.units),
            "paragraphs_total": len(candidate_corpus.paragraphs),
            "source_lines_total": len(candidate_state["records"]),
        },
        "patches_by_package": group_counts,
        "changed_lines": [
            {
                "source_line": row["baseline_source_line"],
                "paragraph_id": row["stable_paragraph_id"],
                "source_unit_id": row["stable_source_unit_id"],
                "patch_id": row["patch_id"],
                "old_line_sha256": row["old_critical_line_sha256_utf8_without_eol"],
                "new_line_sha256": row["new_critical_line_sha256_utf8_without_eol"],
                "old_paragraph_sha256": row["old_paragraph_sha256"],
                "new_paragraph_sha256": row["new_paragraph_sha256"],
                "old_source_unit_critical_sha256": row["old_source_unit_critical_sha256"],
                "new_source_unit_critical_sha256": row["new_source_unit_critical_sha256"],
            }
            for row in lineage
        ],
        "unchanged_structure": {
            "ordered_source_unit_ids": True,
            "ordered_paragraph_ids": True,
            "chapter_boundaries_and_order": True,
            "structure_signature_sha256": candidate_corpus.coverage["structure_signature_sha256"],
            "topology_signature_sha256": candidate_corpus.coverage["topology_signature_sha256"],
        },
        "prior_m2_binding": {
            "snapshot_path": "data/editorial/m2-chinese-nomenclature-snapshot.json",
            "snapshot_sha256": CURRENT_M2_SNAPSHOT_SHA256,
            "projection_sha256": CURRENT_M2_PROJECTION_SHA256,
            "projection_recalculated_here": False,
            "snapshot_or_projection_written_here": False,
        },
        "downstream_dependencies_for_main_task": [
            {
                "artifact_class": "M2 Chinese nomenclature snapshot and Chinese projection",
                "required_follow_up": "rebind from the actually controlled critical version; this delivery does not regenerate either artifact",
            },
            {
                "artifact_class": "M3 item, dossier, claim, use, and source-anchor links",
                "required_follow_up": "inspect affected uses on the 30 changed stable paragraphs and bind accepted conclusions to the actual installed byte version",
            },
            {
                "artifact_class": "English source-dependent units and reviews",
                "required_follow_up": "the 30 changed paragraph texts are stale for any downstream translation; apply the normal distinct bilingual review chain after Chinese version control",
            },
            {
                "artifact_class": "source-bound receipts and manifests",
                "required_follow_up": "create or inherit only receipts valid for the actual controlled successor; current M1/M2 acceptance states are not changed by this candidate",
            },
        ],
    }
    write_json(stage / "source-version-impact.json", impact, stage)

    candidate_patch_hash = sha256_bytes((stage / "candidate-patches.json").read_bytes())
    source_unit_manifest_differences = unit_manifest_comparison["allowed_differences"]
    verification = {
        "schema_version": 1,
        "result": (
            "candidate_materialized_with_inherited_source_unit_manifest_discrepancy"
            if source_unit_manifest_differences
            else "passed"
        ),
        "accepted": False,
        "formal_write_performed": False,
        "task_id": TASK_ID,
        "pipeline_module_sha256": next(row["sha256"] for row in locked if row["path"] == "scripts/novel_pipeline.py"),
        "checks": [
            {"name": "host identity", "passed": True, "detail": "first stdout.jsonl thread.started matches this job task ID"},
            {"name": "immutable baseline", "passed": True, "detail": f"{BASELINE_SHA256}; 126983 CRLF physical lines; strict UTF-8; unchanged bytes"},
            {"name": "current base rebuild", "passed": True, "detail": f"standard pipeline rebuilt {CURRENT_CRITICAL_SHA256}"},
            {
                "name": "current paragraph manifest exact comparison",
                "passed": paragraph_manifest_comparison["exact_match"],
                "detail": f"{paragraph_manifest_comparison['rows_checked']} rows compared object-by-object against current pipeline segmentation",
            },
            {
                "name": "current source-unit manifest structural comparison",
                "passed": True,
                "detail": f"{unit_manifest_comparison['rows_checked']} rows; all IDs, order, and non-hash fields match current pipeline segmentation",
            },
            {
                "name": "pre-existing source-unit critical hash comparison",
                "passed": not source_unit_manifest_differences,
                "detail": json.dumps(source_unit_manifest_differences, ensure_ascii=False, sort_keys=True),
            },
            {"name": "candidate patch contract", "passed": True, "detail": f"standard validate_patch_ledger accepted candidate with {len(candidate_patches)} adopted additions"},
            {"name": "full-line anchors and expected occurrences", "passed": True, "detail": "all 30 immutable source lines, full-line hashes, P anchor payloads, and exact per-anchor occurrence counts matched"},
            {"name": "patch application", "passed": True, "detail": "pipeline apply_patches applied exactly one occurrence for each of the 30 adopted patch IDs"},
            {"name": "diff containment", "passed": True, "detail": "the only critical physical lines changed are the 30 adopted baseline source lines"},
            {"name": "stable source structure", "passed": True, "detail": f"all source-unit and paragraph IDs/order and chapter topology retained; structure signature {candidate_corpus.coverage['structure_signature_sha256']}"},
            {"name": "M2 boundary", "passed": True, "detail": "old snapshot/projection only recorded as prior locks; neither regenerated nor edited"},
            {"name": "write boundary", "passed": True, "detail": "all generated files and source copies are contained in the new job child directory"},
        ],
        "base": {
            "baseline_sha256": BASELINE_SHA256,
            "patches_sha256": CURRENT_PATCHES_SHA256,
            "critical_sha256": base_state["critical_sha256"],
            "paragraph_manifest_sha256": CURRENT_PARAGRAPHS_SHA256,
            "source_unit_manifest_sha256": CURRENT_SOURCE_UNITS_SHA256,
            "source_unit_manifest_comparison": unit_manifest_comparison,
            "m2_snapshot_sha256": CURRENT_M2_SNAPSHOT_SHA256,
            "m2_projection_sha256": CURRENT_M2_PROJECTION_SHA256,
        },
        "candidate": {
            "patches_sha256": candidate_patch_hash,
            "critical_sha256": candidate_state["critical_sha256"],
            "paragraph_manifest_sha256": paragraphs_hash,
            "source_unit_manifest_sha256": source_units_hash,
            "patch_count_added": len(candidate_patches),
            "changed_paragraphs": len(changed_paragraph_ids),
            "changed_source_units": len(changed_unit_ids),
        },
    }
    write_json(stage / "read-only-verification.json", verification, stage)

    # Recheck every repository input immediately before freezing the package.
    locked_at_end = verify_locked_inputs()
    if [(x["path"], x["sha256"]) for x in locked_at_end] != [
        (x["path"], x["sha256"]) for x in locked
    ]:
        raise RuntimeError("a locked repository input changed during candidate preparation")

    delivery = make_delivery(
        candidate_name,
        candidate_state["critical_sha256"],
        len(candidate_patches),
        group_counts,
        len(changed_paragraph_ids),
        len(changed_unit_ids),
        paragraphs_hash,
        source_units_hash,
        CURRENT_PATCHES_SHA256,
        source_unit_manifest_differences,
    )
    write_text(stage / "delivery.md", delivery, stage)

    script_hash = sha256_bytes(Path(__file__).read_bytes())
    output_locks = []
    for path in sorted(p for p in stage.rglob("*") if p.is_file()):
        resolved = require_inside(path, stage, "handoff output inventory")
        if resolved.name == "handoff-locks.json":
            continue
        raw = resolved.read_bytes()
        output_locks.append(
            {
                "path": resolved.relative_to(stage).as_posix(),
                "sha256": sha256_bytes(raw),
                "bytes": len(raw),
            }
        )
    handoff = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "identity_source": "this job stdout.jsonl first thread.started.thread_id",
        "role": "M3 source delivery preparation",
        "status": "frozen candidate for independent version verification",
        "mechanical_verification_result": verification["result"],
        "accepted": False,
        "formal_installation": False,
        "formal_receipt_created": False,
        "main_task_retains_formal_merge": True,
        "candidate_root": candidate_name,
        "candidate_patch_ledger_sha256": candidate_patch_hash,
        "candidate_critical_sha256": candidate_state["critical_sha256"],
        "candidate_paragraph_manifest_sha256": paragraphs_hash,
        "candidate_source_unit_manifest_sha256": source_units_hash,
        "source_patch_count": len(candidate_patches),
        "source_patch_groups": group_counts,
        "preparer_script": {
            "path_from_job_root": Path(__file__).name,
            "sha256": script_hash,
        },
        "inputs": locked,
        "outputs": output_locks,
        "handoff_self_lock": "excluded because a file cannot contain its own final hash",
        "m2_projection_lock": {
            "sha256": CURRENT_M2_PROJECTION_SHA256,
            "verification_scope": "inherited declared value only; not independently recalculated in this source task",
        },
    }
    write_json(stage / "handoff-locks.json", handoff, stage)

    if final_root.exists():
        raise RuntimeError("final candidate path appeared before freeze; refusing to overwrite")
    require_inside(stage, JOB_ROOT, "staged candidate before freeze")
    require_inside(final_root, JOB_ROOT, "final candidate before freeze")
    os.replace(stage, final_root)
    return {
        "candidate_root": final_root.relative_to(JOB_ROOT).as_posix(),
        "task_id": TASK_ID,
        "source_patch_count": len(candidate_patches),
        "groups": group_counts,
        "candidate_critical_sha256": candidate_state["critical_sha256"],
        "candidate_patch_ledger_sha256": candidate_patch_hash,
        "candidate_paragraph_manifest_sha256": paragraphs_hash,
        "candidate_source_unit_manifest_sha256": source_units_hash,
        "changed_paragraphs": len(changed_paragraph_ids),
        "changed_source_units": len(changed_unit_ids),
        "accepted": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("candidate"),
        help="new relative output directory under this job (must not already exist)",
    )
    args = parser.parse_args()
    verify_task_identity()
    result = create_candidate(args.output_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

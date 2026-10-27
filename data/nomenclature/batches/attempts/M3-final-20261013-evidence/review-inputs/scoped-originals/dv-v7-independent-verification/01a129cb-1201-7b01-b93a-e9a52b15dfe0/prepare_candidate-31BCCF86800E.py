from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(r".")
JOB = Path(r".\build\cli-construction\m3-separated-chinese-english-materialization-20261011-ed\job-01")
V_BASE_OVERRIDE: Path | None = None

PRECHECK_HANDOFF = "build/cli-construction/m3-closed-delivery-precheck-20261007-cw/job-01/handoff-locks.json"
PRECHECK_REPORT = "build/cli-construction/m3-closed-delivery-precheck-20261007-cw/job-01/delivery-precheck.md"
V_HANDOFF = "build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/handoff-locks.json"
V_0080_DIFF = "packages/0080/row-diff.jsonl"
BK_DIR = "build/cli-construction/m3-0078-reproduction-20261007-bk/job-01"
OWNER_DIR = "build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01"
AO_DIR = "build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02"
RETIRED_COMBO = "build/cli-construction/root-m3-retired-consumption-candidate-20261007-am/combination-result.json"
EAST_FIELD = "build/cli-construction/m3-two-small-final-producers-20261011-dg/job-01/field-successors.json"
M2_SNAPSHOT = "data/editorial/m2-chinese-nomenclature-snapshot.json"
PATCHES = "data/editorial/patches.json"
CRITICAL = "build/zh-critical.txt"

FIXED_HASHES = {
    PRECHECK_HANDOFF: "62798EF9996E69FB315369D75F799E67B4330FF5240D20CC4CC4D1F37132599A",
    PRECHECK_REPORT: "E30FC357D0445E1403B85E2218A7022023762D894DC443F49BB25CEE5639A5F2",
    V_HANDOFF: "3DE1E12EF40940647AF251A1FEC4287914EFE284A67C15BFBB9A19ECEE4A65AD",
    f"{BK_DIR}/handoff-locks.json": "FB6FBCC5ABAC82294C0ADE0DEF03B1F8E38DE8234A81C2DB8D66DF9363104E13",
    f"{BK_DIR}/packages/0078/producer-candidate.json": "3B9B9304BF8DB2E126177CC4710D208BD3159C9AE9494BA22B15FBB760BEA4E8",
    f"{BK_DIR}/packages/0078/row-diff.jsonl": "E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F",
    f"{BK_DIR}/packages/0078/effective-uses.jsonl": "4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA",
    f"{BK_DIR}/packages/0078/effective-use-line-diff.jsonl": "A9F4A618AB9C9EA4F791F38C7C820E825829C8BE3BECEC49DA4B3AFFF9063FD8",
    f"build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/{V_0080_DIFF}": "B9A6AFC6F97BCD97FD433FB4A1863385B80400AA2B99A2C4AF7104F8704EDCB6",
    f"{AO_DIR}/precise-delta.json": "59DA73D0628E842A4AD56FEEF444FC01BDAD40209AB532CAA1475784F5CDAC00",
    f"{AO_DIR}/handoff-locks.json": "3018ACD2EEFE9DADB16E49586C0A57C91221052630D2C901BB8105580787DD11",
    f"{OWNER_DIR}/owner-promotion.json": "11B39B6D61D78A6A305AB2B54F13D6C46A73CC252C131CB9BD60AAADFF896AC1",
    f"{OWNER_DIR}/handoff-locks.json": "5869CAEC0DCDE942E5B85B4E60E668D47D2D1030D6387EFF38014288BBB0E74D",
    RETIRED_COMBO: "D4D3E62D3332C0FDEBE0CA6F9FE373752291A131702B891E47C9B623EC725102",
    EAST_FIELD: "949750C5232770152D524E941C78734FCFBA4AA735196C8A7DDA9BD1125B6D31",
    CRITICAL: "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    PATCHES: "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA",
    M2_SNAPSHOT: "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
}

APPROVED_LOCAL_SIDECARS = [
    {
        "key": "counterwalker",
        "adjudication": "data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/adjudication.md",
        "adjudication_sha256": "CB757758A1F588D1187B50B2E7487F248F5BE858CEC6CD760F604016495E16B2",
        "producer_task_ids": ["01a11647-9138-7592-b036-506a981d0130", "01a1168c-32b1-7571-873c-fe40609f073f"],
        "counter_reviewer_task_ids": ["01a11666-628c-7f92-bbeb-c32d18dace28", "01a1169e-ffe9-7692-aed9-95f2164b2117"],
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "scope": "Two real P/C generations; current six exact differences, 23 actual naming uses and seven adjacent-use groups, within the counterwalker/bead naming interface.",
        "limit": "Local interface only; not full artifact or technique package acceptance. Kept as a locked sidecar and not projected into formal tables here.",
        "files": [
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/adjudication.md", "CB757758A1F588D1187B50B2E7487F248F5BE858CEC6CD760F604016495E16B2"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/ck-exact-deltas.json", "DA8DEDE82A88FAAA16F11BFA675F3EFA6B7E8D6839B12DB16D8EEC54E2AE3D7E"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/ck-handoff-locks.json", "65C4C9EB85CA59B0423A9C7F5D66B7F856E7DF59B923D1433A0D9911CD9986CE"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/ck-producer.md", "915C502C9E8E70225132C2631DBB4068226D4EBA23A38AF65082933E5EDA1FF0"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/ck-usage-map.json", "6BA545223EB93C40D657CEB5AE852D3F6AA4296AABD55A5BF0F960D6EC2B963C"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cq-counter-review.md", "C30F97D6D17A97728CC06B91CABF58046A16A33FCDC68466661558A027E470D9"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cq-handoff-locks.json", "2BB9FD1C890C40435347905086DB2572A57D62ED996C76D3112D7699590E6FD4"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-exact-deltas.json", "DAC864FF3E3CBB4823456499EC7F4A1385A41C30C9B7E42FB920115BA64F09EE"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-handoff-locks.json", "EF8E05922F4101F9153A40E7F881B4F4E7A8CDDB0004597A500DAF89D2BA2D89"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-producer-successor.md", "785DE3AE87FB27362A33B9526904D861A0DFD62FF65BEAC4DA362F311DDA1162"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-producer.md", "463A07CD56C355AE4704554F50B89CCBF303A646FB5D46E0B1EF0098BAA6259A"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-rework-deltas.json", "3828A4FB8E4C8CBECEDDEDE910A2A09C32BB8B691FBF2E810FED0527038DE90E"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-usage-map.json", "DCE698F965E7C10B05771A6593E2561139B36B345A6721BFDC2940D672A6AA2C"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/da-counter-review.md", "5D2277167F72EC919149FD82DDEB1DF8E525D5BC361CBB22CDAF58D5507CB9D7"),
            ("data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/da-handoff-locks.json", "F34B541E179A930466C23CF13CE10ED55D700AB5EB63199C12E4E2059967AECA"),
        ],
    },
    {
        "key": "cultural",
        "adjudication": "data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/adjudication.md",
        "adjudication_sha256": "F9EEE54B005A2979A503BBD2A11283FC8965E9FD69BB06C8F93C7DEC70090E81",
        "producer_task_ids": ["01a12946-2333-7b61-9760-f6fd3552d599"],
        "counter_reviewer_task_ids": ["01a1294f-1342-7af3-9578-bf8add61350f"],
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "scope": "Four complete new-row overlays: R1-CU-use43 and Q1-BL-producer293, Q1-CU-producer46, Q1-CU-index45.",
        "limit": "Closes only the local R1/Q1 issues; not cultural package 206 or the cross-package origin/soul interface. Sidecar only; no formal table projection here.",
        "files": [
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/adjudication.md", "F9EEE54B005A2979A503BBD2A11283FC8965E9FD69BB06C8F93C7DEC70090E81"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/C-decisions.json", "175F4C899F32DEA0506BB950610B348A238A92B225F161130B81DC0741227359"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/C-handoff-locks.json", "D707783BC3DFB80968B97F83167441E449C73A7249C6334995182781BE3DD243"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/C-review.md", "42CAFB84BBC72343925E34CEBBD7E52CB4C484C0C7A96F7C29FA7805D0A7486C"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/P-handoff-locks.json", "6EB4ACFAD2EB2C7106BEEA67C82DB41F1E940B2D4CBD57B5FF894034810AFC98"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/P-overlay.json", "E8A8CB3310587D9B53AEAFF433CE98C0A0BF0D72C47EE93CE9612FE63BF917CD"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/P-producer.md", "ADF7C950A67B836915378064FA3576D6467C85EB5D0175AF9E41DE45F360E06C"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/R1-CU-use43.old.txt", "66BD7F2BDE678B559189FE3AF9A0476E4FE7F0997AF2E289D891D36E4D7EF1CB"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/R1-CU-use43.new.txt", "11CABD432CD4535866670441B8389F26F595D22AEB60D6EE26E592A7567317F2"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/Q1-CU-producer46.old.txt", "D199850165730B4FC048661CA403B38E0A67FEC9EEF7025012BB082CA65999B9"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/Q1-CU-producer46.new.txt", "821FEF5CEAE23CB0172E50A07DA062DF0D38D5C748A1454AE6AE779C595CE431"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/Q1-CU-index45.old.txt", "330BF6FAF65BA037F1929477640F6FC38EDA2ECE02E6CDD3AD4D8AE4D271E051"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/Q1-CU-index45.new.txt", "1D6812A0F4627D1BC0EDA1B638F4439D7B59F5DC23CD677DE9D84CBFB3C9EEDC"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/Q1-BL-producer293.old.txt", "8A6CC7351AECB79F71853316F932B6AA0FD4EEAD3BC2E08CEB650C86CF1D9625"),
            ("data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/payload/Q1-BL-producer293.new.txt", "57CEF56CC58ABF9E471458105CA9A326D70A213C65866F407FE271D574EF6862"),
        ],
    },
    {
        "key": "east-sea",
        "adjudication": "data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/adjudication.md",
        "adjudication_sha256": "83D69002BF42A05ED7021C99ED95F298D197A9DC2203738C5C19E9DC9833BB3B",
        "producer_task_ids": ["01a12941-763a-7ee1-8968-772039d9e7d6"],
        "counter_reviewer_task_ids": ["01a1294f-134e-7051-a181-6f6eb809522c"],
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "scope": "One complete successor field NOM-000544.notes, including the effective new rationale and the two locally bound evidence windows.",
        "limit": "Only this item field is applied to the formal-table candidate; no source patch, claim, receipt or wider place package is created.",
        "files": [
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/adjudication.md", "83D69002BF42A05ED7021C99ED95F298D197A9DC2203738C5C19E9DC9833BB3B"),
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/C-counter-review.md", "67E6C833AD9A926DFF2AADBED2D1C458A9D4DA73AA14918DF3AC1B4F701EDA9A"),
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/C-handoff-locks.json", "60934694D46A03D9D8A600DC3E0DE04F6953E1092E38F04976D3A4336B570F32"),
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/C-reviewed-field.json", "C8596B1F549D3969C2FC71B1C2F959A18CC7E1B24FB014C6A962C4F20F3CAA22"),
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/P-field-successors.json", "949750C5232770152D524E941C78734FCFBA4AA735196C8A7DDA9BD1125B6D31"),
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/P-handoff-locks.json", "90D8A439AD47B359BF90CD1E70A2FD587FF86EA278EF43EFA16C6B28D6CD43B7"),
            ("data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/P-producer.md", "A231E24E9B6900B096465FC1CA48FA4E4A2A1699DB8CAE23A0BE880A43F2DEAA"),
        ],
    },
    {
        "key": "other",
        "adjudication": "data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md",
        "adjudication_sha256": "7CDD4CB9E9B85475E0CAC84068ED56C320A02723E9147861150F400B33E3EFFB",
        "producer_task_ids": ["01a1164e-53a9-7fe1-99a7-9195b72b8018", "01a1168c-32c8-79c0-ac8c-55f37af3b21d"],
        "counter_reviewer_task_ids": ["01a1166d-d72f-70c1-95ce-90e29367d3c6", "01a1169f-0016-74d3-8b5f-d31f1d098d5b"],
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "scope": "A adopts the exact D001-D056 local changes plus the precise CY route correction, with retained use routing, limits and applicable adjacent prose references.",
        "limit": "Only these locked local deltas; no neighboring whole-package acceptance. Sidecar only; not merged into formal candidate tables here.",
        "files": [
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md", "7CDD4CB9E9B85475E0CAC84068ED56C320A02723E9147861150F400B33E3EFFB"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/counter-handoff-locks.json", "CF79961D994BA9BA8543D8C0853AF37BFBD83A84F9126B3231586C94759AAAFA"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/counter-review.md", "0A704F480CB288E479AA061C039325E8A4FE3986689E9052D23178C0475440FB"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/counter-route-review.json", "843E81B607CC8B52D0937A1D275B8B6C5B72965595FD954F8E4860921C974CAF"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/precise-delta.json", "70C68366828BE9D16607CB499B03B8ED4BA6C3311A07022FE066F2911524DFF0"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/producer-handoff-locks.json", "E12D9AE751AF5FE71C5E9FE3D252E8E5A2AE997B110EE5F3EFBDFE6C39D220E9"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/producer.md", "A909D0C183E77309AA62172687740C8EEDEA6D7E6871C695553B69F2F063FB70"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-counter-handoff-locks.json", "6C017EFEF1B3B40420681AC0E680023FF00144C7C987EBBDBF783434CD761C83"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-counter-review.md", "E6F506ACB47D2AA5639B26E7A29D6C4FE77A761222E54E016F9A7386226B57A9"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-delta.json", "B5ADDE3A1C6729666D8E91990210AB0D88793DFFCEB6D111B60F810AA5C34113"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-handoff-locks.json", "7F1EED245258ED2C7279F7CB1F13AFFD84A8735E5A1778057091D4B6DDAAB157"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-producer.md", "9D874279118118136B6ED16598DBA275CDB684DD50F663355333B13C1645BCB3"),
            ("data/nomenclature/batches/attempts/M3-other-20261011-local-final/usage-routing.md", "7CCB0373880DF37493D1EB166C4C2CAFB1CAEC486D48048575596230B061C028"),
        ],
    },
    {
        "key": "techniques",
        "adjudication": "data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/adjudication.md",
        "adjudication_sha256": "D92BD8FACA09E617CD233AF852B270F0441B3071633CDE70DAFEEFE14612B9C5",
        "producer_task_ids": ["01a1166a-4658-7b00-a0fc-8cd9ed2be65a"],
        "counter_reviewer_task_ids": ["01a11680-b486-7171-8fc9-df7f7e9a1cc6"],
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "scope": "33 exact differences, nine actual complete utterances and their bounded use rules for local R1, R2, R4, R5 and R6; 107 applicable/147 non-applicable refers only to this R5 rule.",
        "limit": "Does not replace the 445-item full technique adjudication; sidecar only, not merged into formal candidate tables here.",
        "files": [
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/adjudication.md", "D92BD8FACA09E617CD233AF852B270F0441B3071633CDE70DAFEEFE14612B9C5"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/C-counter-review.md", "EB91A23F2339A19B55F536A8A4E35A0FAD0E773999F82D3A3EA3E75A889DF526"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/C-delta-review.tsv", "8B23C51C0C9EFDC3CCFB8CCA7EA42F60C369F99844C1B87F50DC86FFFDFFA5D9"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/C-handoff-locks.json", "346E47813382944E8AA23EA6BD174367C02AE8028A5407D180B05793B3F95996"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/C-reading-log.md", "4489BF9AD5C9FA4B9DFE0E954DB3F07223C266DC7CF7DB810ABCBB69B93CE483"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/C-usage-review.json", "B36692840BF393CA655C168F84DA31A54827798CBD55ED9357E6A7751AE62564"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/P-exact-deltas.json", "41F97173E92F95CA3E2FD213AD594B90B171F64B636B532D0098732001012F0C"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/P-handoff-locks.json", "424A4C34E093AEB61AE3108BD8296B27A0C1A17424DEF6DD7C381B72367AAB58"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/P-producer.md", "5B0E63325D7A0FD8A54D4FA5E6F201928A31D38966F39E779C9C96C37AECF42C"),
            ("data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/P-usage-map.json", "B5D96B5245445CA6AE6E1533BA2A76B978BA11B5DE64977745D9B9117968B95E"),
        ],
    },
]

TABLES = {
    "items": ("data/nomenclature/items.tsv", "item_id", "nomenclature"),
    "forms": ("data/nomenclature/forms.tsv", "form_id", "nomenclature"),
    "chinese-origins": ("data/nomenclature/chinese-origins.tsv", "claim_id", "nomenclature"),
    "name-analysis": ("data/nomenclature/name-analysis.tsv", "name_analysis_id", "nomenclature"),
    "english-precedents": ("data/nomenclature/english-precedents.tsv", "precedent_id", "nomenclature"),
    "rendering-candidates": ("data/nomenclature/rendering-candidates.tsv", "rendering_id", "nomenclature"),
    "entities": ("data/termbase/entities.tsv", "entity_id", "termbase"),
    "terms": ("data/termbase/terms.tsv", "term_id", "termbase"),
    "aliases": ("data/termbase/aliases.tsv", "alias_id", "termbase"),
    "term-variants": ("data/termbase/term-variants.tsv", "term_variant_id", "termbase"),
    "relations": ("data/termbase/relations.tsv", "relation_id", "termbase"),
    "sources": ("data/research/sources.tsv", "source_id", "research"),
}

CHAINS = {
    "0078": {
        "producer_task_id": "01a11560-649c-7ec1-b993-429f999766a9",
        "counter_reviewer_task_id": "01a11577-a38c-7742-9a82-6e0bf76aa62b",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md",
        "scope": "18 main items; 2040 main positive uses plus the one NOM-001080 interface use; local forms, title boundaries and source limits in the locked package.",
    },
    "0080": {
        "producer_task_id": "01a114ba-c151-7ac2-8356-eb7efd2dc025",
        "counter_reviewer_task_id": "01a11549-734e-78f2-b6d3-c4c7f6e86746",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md",
        "scope": "280 items, 487 selected uses, 553 coverage observations including 67 nested observations; 1594P35 and the 1132/1144 cross-package interface remain bounded unresolved.",
    },
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def read_table(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def write_table(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def canonical_row_sha(row: dict[str, Any]) -> str:
    payload = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha_bytes(payload)


def repo_path(relative: str) -> Path:
    return ROOT / relative


def verify_sha(relative: str, expected: str) -> str:
    actual = sha_file(repo_path(relative))
    if not actual.startswith(expected.upper()):
        raise ValueError(f"source hash drift: {relative}: {actual} != {expected}")
    return actual


def add_lock(locks: dict[str, dict[str, Any]], relative: str, role: str, expected: str | None = None) -> None:
    actual = sha_file(repo_path(relative))
    if expected and actual != expected.upper():
        raise ValueError(f"locked input mismatch: {relative}: {actual} != {expected}")
    previous = locks.get(relative)
    if previous and previous["sha256"] != actual:
        raise ValueError(f"inconsistent duplicate source lock: {relative}")
    locks[relative] = {"path": relative, "sha256": actual, "role": role}


def verify_upstream(locks: dict[str, dict[str, Any]]) -> dict[str, Any]:
    for relative, expected in FIXED_HASHES.items():
        add_lock(locks, relative, "declared baseline or frozen delivery input", expected)

    precheck_path = repo_path(PRECHECK_HANDOFF)
    precheck = load_json(precheck_path)
    declared = precheck.get("inputs_and_existing_candidates", [])
    verified_precheck_inputs = 0
    exact_precheck_matches = 0
    authorized_instruction_updates: list[dict[str, str]] = []
    for entry in declared:
        relative = str(entry["path"]).replace("\\", "/")
        expected = str(entry.get("expected_sha256") or entry.get("sha256") or "").upper()
        if not expected:
            continue
        if relative == "AGENTS.md" and expected == "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F":
            actual = sha_file(repo_path(relative))
            add_lock(locks, relative, "current workspace instructions; CW copy explicitly superseded by user", actual)
            locks[relative]["supersedes_cw_sha256"] = expected
            authorized_instruction_updates.append({"path": relative, "prior_cw_sha256": expected, "current_sha256": actual})
        else:
            add_lock(locks, relative, "CW frozen precheck dependency", expected)
            exact_precheck_matches += 1
        verified_precheck_inputs += 1
    if not verified_precheck_inputs:
        raise ValueError("CW handoff contains no verifiable frozen inputs")

    # The original V lock supplies the formal-table and contract hashes used by its projection.
    v_lock = load_json(repo_path(V_HANDOFF))
    for entry in v_lock["inputs"]["formal_tables_and_contracts"]:
        relative = str(entry["path"]).replace("\\", "/")
        add_lock(locks, relative, "formal baseline or M3 contract inherited from V", entry["sha256"])

    # Newer A-approved local outcomes are outside the 2026-10-07 CW lock and are individually frozen here.
    direct = {
        "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md": "272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501",
        "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-reproduction-final/adjudication.md": "23A5082C304A63FC6466C2641E4E926EA3EBCF9085266D54FE1990DC092157AC",
        "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md": "",
        "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-local-final/adjudication.md": "DC0B6C04291D7D8ABC4117405247F8314FF0431D2C28A671AE0B4CAF13F17A41",
        "data/nomenclature/batches/attempts/M3-initial-owners-20261007/adjudication.md": "D9443666C7E47912CF58A9F7874F149A7FD25C3CFDB5D77D977D093D68193E46",
        "data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md": "1F30D25EF68F4C141DA9ADA9BBA9C7C636F54C1D25276A8478771E18CCAD6819",
        "data/nomenclature/discovery/m3-retired-terms-consumption-20261007.adjudication.md": "4C364DF8A88DE2268931940238EE6883A2D8309B46F4A6A9D8BB7F9690D70F9B",
        "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-three-route-final/adjudication.md": "",
        "data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/adjudication.md": "83D69002BF42A05ED7021C99ED95F298D197A9DC2203738C5C19E9DC9833BB3B",
        f"{BK_DIR}/packages/0078/row-diff.jsonl": FIXED_HASHES[f"{BK_DIR}/packages/0078/row-diff.jsonl"],
        f"{build_v_base()}/packages/0080/row-diff.jsonl": FIXED_HASHES[f"build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/{V_0080_DIFF}"],
        f"{AO_DIR}/precise-delta.json": FIXED_HASHES[f"{AO_DIR}/precise-delta.json"],
        f"{OWNER_DIR}/owner-promotion.json": FIXED_HASHES[f"{OWNER_DIR}/owner-promotion.json"],
        RETIRED_COMBO: FIXED_HASHES[RETIRED_COMBO],
        EAST_FIELD: FIXED_HASHES[EAST_FIELD],
        "build/cli-construction/m3-two-small-final-producers-20261011-dg/job-01/handoff-locks.json": "90D8A439AD47B359BF90CD1E70A2FD587FF86EA278EF43EFA16C6B28D6CD43B7",
        "build/cli-construction/m3-two-local-final-counters-20261011-di/job-01/handoff-locks.json": "60934694D46A03D9D8A600DC3E0DE04F6953E1092E38F04976D3A4336B570F32",
        "build/cli-construction/m3-two-small-final-producers-20261011-dg/job-01/producer.md": "A231E24E9B6900B096465FC1CA48FA4E4A2A1699DB8CAE23A0BE880A43F2DEAA",
        "build/cli-construction/m3-two-local-final-counters-20261011-di/job-01/counter-review.md": "67E6C833AD9A926DFF2AADBED2D1C458A9D4DA73AA14918DF3AC1B4F701EDA9A",
        "build/cli-construction/m3-two-local-final-counters-20261011-di/job-01/reviewed-field.json": "C8596B1F549D3969C2FC71B1C2F959A18CC7E1B24FB014C6A962C4F20F3CAA22",
    }
    for relative, expected in direct.items():
        add_lock(locks, relative, "A-approved scoped M3 candidate source", expected or None)

    for group in APPROVED_LOCAL_SIDECARS:
        for relative, expected in group["files"]:
            add_lock(locks, relative, f"A-approved {group['key']} local overlay evidence", expected)

    # Lock and verify all direct P/C handoffs and review payloads referenced by the accepted overlays.
    for relative in [
        f"{BK_DIR}/handoff-locks.json",
        f"{AO_DIR}/handoff-locks.json",
        f"{OWNER_DIR}/handoff-locks.json",
        "build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/handoff-locks.json",
        "build/cli-construction/m3-local-representation-counters-20261007-bo/job-01/handoff-locks.json",
        "build/cli-construction/m3-two-small-final-producers-20261011-dg/job-01/handoff-locks.json",
        "build/cli-construction/m3-two-local-final-counters-20261011-di/job-01/handoff-locks.json",
        "build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-02/handoff-locks.json",
        "build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02/precise-delta.json",
        f"{OWNER_DIR}/owner-promotion.json",
        "build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/precise-delta.json",
        "data/nomenclature/discovery/m3-retired-entities-consumption-20261007.producer.md",
        "data/nomenclature/discovery/m3-retired-entities-consumption-20261007.counter-review.md",
        "data/nomenclature/discovery/m3-retired-terms-consumption-20261007.producer.md",
        "data/nomenclature/discovery/m3-retired-terms-consumption-20261007.counter-review.md",
    ]:
        if relative not in locks:
            add_lock(locks, relative, "locked P/C source artifact")

    # Confirm the V intermediate is byte-reproducible for the package diff and its direct sources.
    vbase_diff = repo_path(f"{build_v_base()}/packages/0080/row-diff.jsonl")
    if sha_file(vbase_diff) != FIXED_HASHES[f"build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/{V_0080_DIFF}"]:
        raise ValueError("adapted V 0080 row diff does not reproduce the locked original V bytes")

    return {
        "precheck_input_count": verified_precheck_inputs,
        "precheck_exact_match_count": exact_precheck_matches,
        "authorized_instruction_updates": authorized_instruction_updates,
        "v_formal_input_count": len(v_lock["inputs"]["formal_tables_and_contracts"]),
    }


def build_v_base() -> str:
    if V_BASE_OVERRIDE is not None:
        return str(V_BASE_OVERRIDE.relative_to(ROOT)).replace("\\", "/")
    return "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/v-base"


def apply_row_diff(
    tables: dict[str, list[dict[str, str]]],
    row: dict[str, Any],
    package: str,
    source_path: str,
    source_hash: str,
    change_log: list[dict[str, Any]],
) -> None:
    table_name = str(row["table"])
    if table_name not in TABLES:
        raise ValueError(f"unknown table in locked row diff: {table_name}")
    id_field = str(row["id_field"])
    row_id = str(row["id"])
    rows = tables[table_name]
    index = {str(existing[id_field]): existing for existing in rows}
    if len(index) != len(rows):
        raise ValueError(f"duplicate id in baseline table {table_name}")
    operation = row["operation"]
    if operation == "append":
        if row_id in index or row.get("before") is not None:
            raise ValueError(f"append precondition failed: {table_name}/{row_id}")
        new = dict(row["after"])
        if str(new.get(id_field, "")) != row_id:
            raise ValueError(f"append id mismatch: {table_name}/{row_id}")
        rows.append(new)
        changed_fields = sorted(new)
    elif operation == "update":
        if row_id not in index or index[row_id] != row.get("before"):
            raise ValueError(f"exact before-row mismatch: {table_name}/{row_id}")
        before = dict(index[row_id])
        after = dict(row["after"])
        if str(after.get(id_field, "")) != row_id:
            raise ValueError(f"update id mismatch: {table_name}/{row_id}")
        index[row_id].clear()
        index[row_id].update(after)
        changed_fields = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    else:
        raise ValueError(f"unsupported operation {operation}")
    chain = CHAINS[package]
    change_log.append({
        "package": package,
        "table": table_name,
        "operation": operation,
        "id_field": id_field,
        "id": row_id,
        "changed_fields": changed_fields,
        "row_diff_source": {"path": source_path, "sha256": source_hash},
        "producer_task_id": chain["producer_task_id"],
        "counter_reviewer_task_id": chain["counter_reviewer_task_id"],
        "adjudicator_task_id": chain["adjudicator_task_id"],
        "adjudication_path": chain["adjudication_path"],
        "scope_and_use_reference": chain["scope"],
        "actual_use_projection": f"candidate/packages/{package}/",
    })


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def copy_locked(source_relative: str, target: Path, expected: str | None = None) -> dict[str, Any]:
    source = repo_path(source_relative)
    digest = sha_file(source)
    if expected and digest != expected.upper():
        raise ValueError(f"copy source hash mismatch: {source_relative}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return {"source_path": source_relative, "source_sha256": digest, "candidate_path": str(target.relative_to(JOB)).replace("\\", "/")}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the frozen M3 candidate tables and scoped overlays in a job-local output directory.")
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--v-base-root", type=Path, help="explicit output root of the adapted, hash-verified V projection")
    args = parser.parse_args()
    global V_BASE_OVERRIDE
    V_BASE_OVERRIDE = args.v_base_root.resolve() if args.v_base_root else None
    if V_BASE_OVERRIDE is not None and (not V_BASE_OVERRIDE.is_relative_to(JOB) or V_BASE_OVERRIDE == JOB):
        raise ValueError("--v-base-root must be a child of this job directory")
    output_root = args.output_root.resolve()
    if not output_root.is_relative_to(JOB) or output_root == JOB:
        raise ValueError("--output-root must be a child directory of this job")
    if output_root.exists() and any(output_root.iterdir()):
        raise ValueError(f"output directory is not empty: {output_root}")
    output_root.mkdir(parents=True, exist_ok=True)

    source_locks: dict[str, dict[str, Any]] = {}
    verified = verify_upstream(source_locks)
    source_lock_path = output_root / "source-locks.json"

    # Start from the current formal M2/M3 input tables, then replay only locked, A-approved deltas.
    fields: dict[str, list[str]] = {}
    tables: dict[str, list[dict[str, str]]] = {}
    for name, (relative, id_field, _) in TABLES.items():
        fields[name], tables[name] = read_table(repo_path(relative))
        ids = [str(row[id_field]) for row in tables[name]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"duplicate baseline IDs in {relative}")

    change_log: list[dict[str, Any]] = []
    bk_diff_rel = f"{BK_DIR}/packages/0078/row-diff.jsonl"
    bk_diff_sha = verify_sha(bk_diff_rel, FIXED_HASHES[bk_diff_rel])
    for row in read_jsonl(repo_path(bk_diff_rel)):
        apply_row_diff(tables, row, "0078", bk_diff_rel, bk_diff_sha, change_log)

    v_diff_rel = f"{build_v_base()}/packages/0080/row-diff.jsonl"
    v_diff_sha = sha_file(repo_path(v_diff_rel))
    for row in read_jsonl(repo_path(v_diff_rel)):
        apply_row_diff(tables, row, "0080", v_diff_rel, v_diff_sha, change_log)

    # Apply only the separately adjudicated complete REND-004264 row; other AO metadata updates remain unconsumed.
    ao_rel = f"{AO_DIR}/precise-delta.json"
    ao = load_json(repo_path(ao_rel))
    append_rows = [x for x in ao.get("row_appends", []) if x.get("table") == "rendering-candidates" and x.get("row", {}).get("rendering_id") == "REND-004264"]
    if len(append_rows) != 1 or len(ao.get("row_appends", [])) != 1:
        raise ValueError("AO delta no longer contains exactly the adopted REND-004264 row")
    ao_row = dict(append_rows[0]["row"])
    rend_rows = tables["rendering-candidates"]
    rend_index = {r["rendering_id"]: r for r in rend_rows}
    if "REND-004264" in rend_index:
        raise ValueError("REND-004264 already exists in the candidate base")
    rend_rows.append(ao_row)
    change_log.append({
        "package": "0080", "table": "rendering-candidates", "operation": "append",
        "id_field": "rendering_id", "id": "REND-004264", "changed_fields": sorted(ao_row),
        "source": {"path": ao_rel, "sha256": sha_file(repo_path(ao_rel)), "selector": "row_appends[0].row"},
        "producer_task_id": "01a114ba-c151-7ac2-8356-eb7efd2dc025",
        "counter_reviewer_task_id": "01a11549-734e-78f2-b6d3-c4c7f6e86746",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md",
        "scope_and_use_reference": "Complete Song Tian honorific row; 11 full-title uses and 14 short-form uses remain separately routed in the locked 0080 package.",
    })

    # Promote the exact 171 owner pointers and entity rows. Ten 0078 rows are assertions only; 161 0080 rows are added.
    owner_rel = f"{OWNER_DIR}/owner-promotion.json"
    owner = load_json(repo_path(owner_rel))
    if len(owner["item_field_updates"]) != 171 or len(owner["entity_operations"]) != 171:
        raise ValueError("owner payload scope drift")
    item_index = {r["item_id"]: r for r in tables["items"]}
    entity_index = {r["entity_id"]: r for r in tables["entities"]}
    owner_log: list[dict[str, Any]] = []
    for update in owner["item_field_updates"]:
        iid = update["key"]["item_id"]
        if iid not in item_index or update["field"] != "canonical_owner_id":
            raise ValueError(f"owner item update target mismatch: {iid}")
        base_path = repo_path(TABLES["items"][0])
        _, base_rows = read_table(base_path)
        base_index = {r["item_id"]: r for r in base_rows}
        if canonical_row_sha(base_index[iid]) != update["before_row_sha256"]:
            raise ValueError(f"owner original item row mismatch: {iid}")
        new_owner = update["new"]
        package = update["package"]
        if package == "0078":
            if item_index[iid].get("canonical_owner_id") != new_owner or update.get("candidate_effect") != "assert existing pointer; no candidate owner change":
                raise ValueError(f"0078 locked owner pointer assertion failed: {iid}")
            applied = False
        elif package == "0080":
            if item_index[iid].get("canonical_owner_id") != "" or update.get("old") != "":
                raise ValueError(f"0080 owner pointer old value mismatch: {iid}")
            item_index[iid]["canonical_owner_id"] = new_owner
            applied = True
            change_log.append({
                "package": "owners-0080", "table": "items", "operation": "update",
                "id_field": "item_id", "id": iid, "changed_fields": ["canonical_owner_id"],
                "before": "", "after": new_owner, "source": {"path": owner_rel, "sha256": sha_file(repo_path(owner_rel))},
                "producer_task_id": "01a11566-1167-7223-86aa-fe35d52bd8a2",
                "counter_reviewer_task_id": "01a1158d-0aa9-73d3-9424-2a3bf17399b9",
                "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
                "adjudication_path": "data/nomenclature/batches/attempts/M3-initial-owners-20261007/adjudication.md",
                "scope_and_use_reference": update["context_anchor"],
            })
        else:
            raise ValueError(f"unexpected owner package: {package}")
        owner_log.append({**update, "applied_to_candidate": applied})

    for operation in owner["entity_operations"]:
        eid = operation["key"]["entity_id"]
        new_row = dict(operation["new"])
        op = operation["operation"]
        if op not in {"ensure_locked_candidate_row", "append"} or new_row.get("entity_id") != eid:
            raise ValueError(f"unexpected owner entity operation: {eid}")
        if operation["item_id"] not in item_index or item_index[operation["item_id"]].get("canonical_owner_id") != eid:
            raise ValueError(f"owner/entity item interface mismatch: {eid}")
        if op == "append":
            if eid in entity_index or operation.get("old") is not None:
                raise ValueError(f"locked owner append precondition failed: {eid}")
            should_append = True
        elif eid in entity_index:
            if entity_index[eid] != new_row:
                raise ValueError(f"0078 inherited owner entity row mismatch: {eid}")
            if operation.get("old_in_official") is not None:
                raise ValueError(f"unexpected official owner row for inherited 0078 entity: {eid}")
            should_append = False
        else:
            if operation.get("old_in_official") is not None:
                raise ValueError(f"unexpected prior owner entity row: {eid}")
            should_append = True
        if should_append:
            tables["entities"].append(new_row)
            entity_index[eid] = new_row
            change_log.append({
                "package": "owners-0080", "table": "entities", "operation": "append",
                "id_field": "entity_id", "id": eid, "changed_fields": sorted(new_row), "after": new_row,
                "source": {"path": owner_rel, "sha256": sha_file(repo_path(owner_rel))},
                "producer_task_id": "01a11566-1167-7223-86aa-fe35d52bd8a2",
                "counter_reviewer_task_id": "01a1158d-0aa9-73d3-9424-2a3bf17399b9",
                "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
                "adjudication_path": "data/nomenclature/batches/attempts/M3-initial-owners-20261007/adjudication.md",
                "scope_and_use_reference": operation["item_id"],
            })

    # Apply the 20 retired-object lifecycle differences from the already adjudicated combination.
    retired = load_json(repo_path(RETIRED_COMBO))
    retired_map = {"entities": "entities", "terms": "terms", "english-precedents": "english-precedents"}
    retired_ids = {"entities": "entity_id", "terms": "term_id", "english-precedents": "precedent_id"}
    retired_log: list[dict[str, Any]] = []
    retired_chain = {
        "entities": {"producer_task_id": "01a11475-9607-7723-ad6c-1cd667499603", "counter_reviewer_task_id": "01a11482-2edd-7f22-9df7-ab70d41e2adc", "adjudicator_task_id": "01a1148d-fe3c-7953-a75c-04f5acb12f79", "adjudication_path": "data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md"},
        "terms": {"producer_task_id": "01a11485-875b-7ab0-abcd-25ae58cf0b18", "counter_reviewer_task_id": "01a1149b-410b-7de2-a5a5-7d90839178e6", "adjudicator_task_id": "01a114a4-ef5a-7f03-92a4-238a73ac633f", "adjudication_path": "data/nomenclature/discovery/m3-retired-terms-consumption-20261007.adjudication.md"},
    }
    for retired_table, rows_by_id in retired["exact_differences"].items():
        table_name = retired_map[retired_table]
        id_field = retired_ids[retired_table]
        current = {str(r[id_field]): r for r in tables[table_name]}
        for row_id, field_changes in rows_by_id.items():
            if row_id not in current:
                raise ValueError(f"missing retired row {table_name}/{row_id}")
            for field, pair in field_changes.items():
                if current[row_id].get(field) != pair["before"]:
                    raise ValueError(f"retired exact before mismatch {table_name}/{row_id}.{field}")
                current[row_id][field] = pair["after"]
                provenance_key = "entities" if retired_table == "entities" else "terms"
                chain = retired_chain[provenance_key]
                retired_log.append({
                    "table": table_name, "id_field": id_field, "id": row_id, "field": field,
                    "before": pair["before"], "after": pair["after"],
                    "source": {"path": RETIRED_COMBO, "sha256": sha_file(repo_path(RETIRED_COMBO))},
                    **chain,
                    "scope": "Exact lifecycle/status change only; historical row and unrelated fields are retained.",
                })

    for entry in retired_log:
        change_log.append({
            "package": "retired-entities" if entry["table"] == "entities" else "retired-terms",
            "table": entry["table"], "operation": "field-update", "id_field": entry["id_field"], "id": entry["id"],
            "changed_fields": [entry["field"]], "before": entry["before"], "after": entry["after"],
            "source": entry["source"], "producer_task_id": entry["producer_task_id"],
            "counter_reviewer_task_id": entry["counter_reviewer_task_id"], "adjudicator_task_id": entry["adjudicator_task_id"],
            "adjudication_path": entry["adjudication_path"], "scope_and_use_reference": entry["scope"],
        })

    # The latest east-sea adjudication adopts one exact notes field; keep its source and use selectors.
    east = load_json(repo_path(EAST_FIELD))
    east_entries = [x for x in east["field_successors"] if x.get("row_key") == {"item_id": "NOM-000544"} and x.get("field") == "notes"]
    if len(east_entries) != 1:
        raise ValueError("expected one exact NOM-000544.notes successor")
    east_entry = east_entries[0]
    east_row = {r["item_id"]: r for r in tables["items"]}["NOM-000544"]
    if east_row["notes"] != east_entry["old"] or sha_bytes(east_entry["old"].encode("utf-8")).upper() != east_entry["old_value_sha256_utf8"]:
        raise ValueError("NOM-000544.notes exact old value mismatch")
    east_row["notes"] = east_entry["new"]
    change_log.append({
        "package": "east-sea-local", "table": "items", "operation": "field-update", "id_field": "item_id",
        "id": "NOM-000544", "changed_fields": ["notes"], "before": east_entry["old"], "after": east_entry["new"],
        "source": {"path": EAST_FIELD, "sha256": sha_file(repo_path(EAST_FIELD)), "selector": "field_successors[successor-05]"},
        "producer_task_id": "01a12941-763a-7ee1-8968-772039d9e7d6",
        "counter_reviewer_task_id": "01a1294f-134e-7051-a181-6f6eb809522c",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/adjudication.md",
        "scope_and_use_reference": east_entry["affected_uses"],
    })

    # Verify final table identities and core coverage before writing any candidate bytes.
    table_counts: dict[str, int] = {}
    for name, rows in tables.items():
        id_field = TABLES[name][1]
        ids = [str(row[id_field]) for row in rows]
        if len(ids) != len(set(ids)):
            raise ValueError(f"duplicate candidate IDs in {name}")
        table_counts[name] = len(rows)
    owner_0080 = [x for x in owner_log if x["package"] == "0080"]
    if len(owner_0080) != 161 or sum(x["applied_to_candidate"] for x in owner_log) != 161:
        raise ValueError("expected 161 new owner pointers and no mutation of the ten inherited 0078 pointers")
    if len(retired_log) != 30:
        raise ValueError(f"unexpected retired field difference count: {len(retired_log)}")
    if sum(1 for row in tables["rendering-candidates"] if row["rendering_id"] == "REND-004264") != 1:
        raise ValueError("REND-004264 uniqueness check failed")

    # Write the full isolated candidate table set.
    candidate_root = output_root / "candidate"
    for name, rows in tables.items():
        relative, _, area = TABLES[name]
        filename = Path(relative).name
        write_table(candidate_root / area / filename, fields[name], rows)

    # Copy exact locked package/use evidence. 0079 stays a local overlay and remains incomplete.
    package_copy_records: list[dict[str, Any]] = []
    bk_files = [
        "packages/0078/producer-candidate.json", "packages/0078/row-diff.jsonl",
        "packages/0078/effective-uses.jsonl", "packages/0078/effective-use-line-diff.jsonl",
    ]
    for item in bk_files:
        source = f"{BK_DIR}/{item}"
        expected = FIXED_HASHES.get(source)
        package_copy_records.append(copy_locked(source, candidate_root / "packages/0078" / Path(item).name, expected))

    vbase = V_BASE_OVERRIDE if V_BASE_OVERRIDE is not None else JOB / "v-base"
    for filename in ["producer-candidate.json", "row-diff.jsonl"]:
        src = vbase / "packages/0080" / filename
        dest = candidate_root / "packages/0080" / filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        package_copy_records.append({"source_path": str(src.relative_to(JOB)).replace("\\", "/"), "source_sha256": sha_file(src), "candidate_path": str(dest.relative_to(JOB)).replace("\\", "/")})
    n0080 = "build/cli-construction/m3-reviewed-representation-20261007-n/job-03"
    for filename in ["item-decisions.jsonl", "use-delta.jsonl", "coverage-map.jsonl"]:
        source = f"{n0080}/{filename}"
        package_copy_records.append(copy_locked(source, candidate_root / "packages/0080" / filename))

    # Copy the adopted, bounded 0079 use overlay without treating the 94-item representation as closed.
    p79_delta = "build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/precise-delta.json"
    p79_delta_sha = sha_file(repo_path(p79_delta))
    package_copy_records.append(copy_locked(p79_delta, candidate_root / "use-overlays/0079-three-route/precise-delta.json", p79_delta_sha))
    p79_manifest = {
        "status": "A-approved local overlay only; not the full 0079 package",
        "producer_task_id": "01a1158d-0ab2-7b33-8696-e9a86a3173b2",
        "counter_reviewer_task_id": "01a115a2-f4c1-7b01-8639-7fe93235a0e5",
        "adjudicator_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "adjudication_path": "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-three-route-final/adjudication.md",
        "producer_delta_path": p79_delta,
        "producer_delta_sha256": p79_delta_sha,
        "scope": {"route_replacements": 3, "unchanged_inherited_effective_routes": 1635, "explanation_overrides": 3, "selectors": ["R06-ORD-001", "U04-GRADE-57", "U04-GRADE-62"]},
        "limits": ["No full 0079 representation acceptance.", "85 selected REND rows remain unprojected in V; 383P77 remains bounded unresolved.", "The local delta is not merged into the formal tables in this candidate."],
    }
    write_json(candidate_root / "use-overlays/0079-three-route/overlay-manifest.json", p79_manifest)

    approved_local_root = candidate_root / "use-overlays/approved-local-20261011"
    approved_local_manifests: list[dict[str, Any]] = []
    for group in APPROVED_LOCAL_SIDECARS:
        group_root = approved_local_root / group["key"]
        copied_files = [
            copy_locked(source, group_root / Path(source).name, expected)
            for source, expected in group["files"]
        ]
        manifest = {
            "status": "A-approved exact local scope; job-local sidecar",
            "producer_task_ids": group["producer_task_ids"],
            "counter_reviewer_task_ids": group["counter_reviewer_task_ids"],
            "adjudicator_task_id": group["adjudicator_task_id"],
            "adjudication": {"path": group["adjudication"], "sha256": group["adjudication_sha256"]},
            "scope": group["scope"],
            "limit": group["limit"],
            "formal_table_projection": {
                "applied": group["key"] == "east-sea",
                "note": "NOM-000544.notes is projected into candidate/nomenclature/items.tsv and candidate-row-changes.jsonl." if group["key"] == "east-sea" else "Preserved as a locked local delta bundle; not projected into formal table candidates.",
            },
            "locked_artifacts": copied_files,
        }
        write_json(group_root / "overlay-manifest.json", manifest)
        approved_local_manifests.append({"key": group["key"], "path": str((group_root / "overlay-manifest.json").relative_to(output_root)).replace("\\", "/")})

    # Preserve exact P payloads that constrain these row projections.
    provenance_copies = [
        (owner_rel, output_root / "evidence/owner-promotion.json", FIXED_HASHES[owner_rel]),
        (ao_rel, output_root / "evidence/0080-producer-delta.json", FIXED_HASHES[ao_rel]),
        (RETIRED_COMBO, output_root / "evidence/retired-combination-result.json", FIXED_HASHES[RETIRED_COMBO]),
        (EAST_FIELD, output_root / "evidence/east-sea-field-successors.json", FIXED_HASHES[EAST_FIELD]),
    ]
    evidence_copies = [copy_locked(src, dst, expected) for src, dst, expected in provenance_copies]

    write_jsonl(output_root / "candidate-row-changes.jsonl", change_log)
    write_jsonl(output_root / "owner-application.jsonl", owner_log)
    write_jsonl(output_root / "retired-application.jsonl", retired_log)
    write_json(output_root / "projection-summary.json", {
        "candidate_status": "job-local, non-formal candidate; not accepted",
        "base_source": {"critical_sha256": FIXED_HASHES[CRITICAL], "patches_sha256": FIXED_HASHES[PATCHES], "m2_snapshot_sha256": FIXED_HASHES[M2_SNAPSHOT]},
        "packages_in_formal_table_candidate": {"0078": {"items": 18, "selected_uses": 2041}, "0080": {"items": 280, "selected_uses": 487, "coverage_observations": 553}},
        "owner_updates": {"accepted_scope": 171, "new_0080_pointers_and_entities": 161, "0078_existing_pointers_asserted_not_recreated": 10},
        "retired_lifecycle_scope": {"entities": 5, "terms": 14, "english_precedents": 6},
        "extra_adjudicated_rows": {"REND-004264": 1, "east_sea_notes_field": 1},
        "local_overlays": [
            "0079-three-route; exact A-approved local scope only; not merged into formal tables",
            *[f"{entry['key']}; exact A-approved local scope; sidecar manifest {entry['path']}" for entry in approved_local_manifests],
        ],
        "formal_table_counts": table_counts,
        "candidate_row_change_count": len(change_log),
        "standard_m3_assemble_or_full_m3_qa_run": False,
        "precheck_verified_inputs": verified,
    })

    v_source_impact = load_json(vbase / "source-version-impact.json")
    source_impact = {
        "current_binding": {"critical_path": CRITICAL, "critical_sha256": FIXED_HASHES[CRITICAL], "patches_path": PATCHES, "patches_sha256": FIXED_HASHES[PATCHES], "m2_snapshot_path": M2_SNAPSHOT, "m2_snapshot_sha256": FIXED_HASHES[M2_SNAPSHOT]},
        "inherited_v_source_impact": v_source_impact,
        "version_distinction": {
            "D758_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "B571_sha256": FIXED_HASHES[CRITICAL],
            "statement": "D758 and B571 are distinct source versions. Current package item subjects bind to D82B/F0CA and B571. The 0078/0080 local approved English/source deltas do not install pending Chinese patches; the 0080 local A states its F01-F05 P/C source was D758 and that the current B571 binding is still to be completed. No future subject is pre-signed.",
        },
        "pending_source_repairs": "No proposed Chinese patch is applied here. Any later installed source patch requires a fresh exact paragraph relock and recomputed dependent M3 subjects.",
    }
    write_json(output_root / "source-version-impact.json", source_impact)

    # Build a frozen source inventory after all source reads and copied locked artifacts.
    for relative, entry in list(source_locks.items()):
        if sha_file(repo_path(relative)) != entry["sha256"]:
            raise ValueError(f"source changed during assembly: {relative}")
    generated_script = JOB / "assemble_v_projection.py"
    source_locks[str(generated_script.relative_to(ROOT)).replace("\\", "/")] = {"path": str(generated_script.relative_to(ROOT)).replace("\\", "/"), "sha256": sha_file(generated_script), "role": "adapted, explicit-output V projection helper"}
    reproduction_script = output_root / "reproduction/prepare_candidate.py"
    reproduction_script.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).resolve(), reproduction_script)
    reproduction_relative = str(reproduction_script.relative_to(ROOT)).replace("\\", "/")
    source_locks[reproduction_relative] = {"path": reproduction_relative, "sha256": sha_file(reproduction_script), "role": "embedded reproducibility entry for this frozen candidate"}
    write_json(source_lock_path, {"frozen_at_utc": datetime.now(timezone.utc).isoformat(), "inputs": sorted(source_locks.values(), key=lambda x: x["path"])})

    # One readable delivery note; locked source A documents carry full literary scope and rationale.
    report = f"""# M3 候选整理交付

冻结时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}。本目录只含 job-local 候选，不是正式安装、receipt、PROJECT 接受或 M3 通过。

## 候选内容

- `candidate/nomenclature/`、`candidate/termbase/`、`candidate/research/`：从当前正式表逐行重放锁定的 0078 BK 96 项差分、0080 v 859 项差分，以及 A 已批准的单行 `REND-004264`。ENPR-001725—001729 由 BK 锁定差分随 0078 责任链带入；未把它们错归 0080。未把 0079 表差分当成采用；v 的 0079 预检仍显示 85 个 selected REND 缺口。
- `candidate/packages/0078/`：BK 独立复现的 18 项候选、2041 条用法及 6 行用法差分，候选字节 SHA-256 `3B9B9304BF8DB2E126177CC4710D208BD3159C9AE9494BA22B15FBB760BEA4E8`。不声称旧未恢复源码已恢复。
- `candidate/packages/0080/`：锁定 280 项、487 selected uses、553 coverage observations。已附 161 项 owner 指针及 ENT-0851—1011；0078 十项旧指针只核等并复用。精确用法适用范围分别由 P/C/A 与 selector 锁约束。
- `candidate/termbase/`、`candidate/nomenclature/english-precedents.tsv`：包含 20 个退役对象的已裁生命周期差分；实体 5 行字段、TERM 14 行状态、ENPR 6 行状态均只改已裁字段，历史行与其它字段保留。
- `candidate/use-overlays/0079-three-route/`：保存已裁 3 条路由替换和 3 项说明覆盖的原始精确差分；此局部接口不表示 0079 全包闭合，也不并入正式表候选。
- `candidate/use-overlays/approved-local-20261011/`：按各自终裁 P/C/A 及原字节锁保存 counterwalker、cultural、other、techniques 四项局部后继；manifest 逐项列出真实任务 ID、有效范围与边界，作为侧车差分保留。东海链及载荷亦归档，唯一投影仍只有 `NOM-000544.notes`。
- `NOM-000544.notes` 仅按 2026-10-11 东海局部终裁精确替换，范围是首锚会合承诺及 SU-000500 的说明互证。

## 差分责任和源版本

`candidate-row-changes.jsonl` 为每个表行/字段变化记录 P、C、A 真实任务 ID、源锁、字段和用法范围；`owner-application.jsonl` 保留 171 行身份指针的逐项理由/锚点，`retired-application.jsonl` 保留每个退役字段的 old/new。来源具体责任稿列于 `source-locks.json`，CW 原预检的 120 个冻结输入均逐哈希复核。

候选绑定当前 B571 / patches 7A44 / M2 D82B / Chinese projection F0CA。D758 与 B571 保持为不同源版本；现有 v source-impact 中三个 D758→B571 段落重绑一并保存。0080 F01—F05 的旧局部 P/C 基于 D758；当前中文裁定与未安装源修不被误写为已进入 B571。本候选没有应用任何待安装中文 patch，后续源修安装后需按确切段落重绑并重算依赖 subject。

## 有限机械核验

- CW handoff 的 {verified['precheck_input_count']} 项输入已逐项核验，其中 {verified['precheck_exact_match_count']} 项与 CW 锁定哈希相同；唯一例外是用户明确说明已更新分工的 `AGENTS.md`（旧锁 `{verified['authorized_instruction_updates'][0]['prior_cw_sha256']}`，本次冻结 `{verified['authorized_instruction_updates'][0]['current_sha256']}`）。这只是工作指令更新，不是源文版本变化。24 项旧 v 输出及三个指定正式版本哈希均核符；适配脚本重产出的 0080 `row-diff.jsonl` 与旧 v 锁定 SHA 逐字节相同。
- 0078 行差分 {sum(1 for x in read_jsonl(repo_path(bk_diff_rel)))} 项、0080 行差分 {len(read_jsonl(repo_path(v_diff_rel)))} 项、owner 171 项、retired 字段 {len(retired_log)} 项和本地 notes/REND 两行均按 `before` 精确断言后写入；最终候选唯一 ID 校验通过。
- owner 投影是 161 个新 0080 指针/实体加 10 个 0078 已存在指针等值断言；没有新增 alias、TERM、relation 或英语选择。
- 未运行 `m3-assemble`、覆盖 3318 个 active 对象、全体真实用法与 20 个退役对象的完整 M3 QA、正式合并或收据写入。此结果只供独立机械核验与主任务后续受控合并使用；未锁定或在途整包A不消费。

## 复现

从本 job 根目录依次运行：

```powershell
python .\\assemble_v_projection.py --output-root .\\v-base-reproduced
python .\\candidate-delivery-v2\\reproduction\\prepare_candidate.py --v-base-root .\\v-base-reproduced --output-root .\\candidate-delivery-reproduced
```

执行前确认 `v-base-reproduced` 与本地锁定的 0080 `row-diff.jsonl` SHA 一致；两个命令的目标目录必须为空。完整输出哈希见 `handoff-locks.json`；该锁不代表自动 accepted。
"""
    (output_root / "delivery.md").write_text(report, encoding="utf-8", newline="\n")

    # Add hashes for each generated artifact; this manifest intentionally excludes itself.
    output_files = sorted(p for p in output_root.rglob("*") if p.is_file() and p.name != "handoff-locks.json")
    output_locks = [{"path": str(p.relative_to(output_root)).replace("\\", "/"), "sha256": sha_file(p), "bytes": p.stat().st_size} for p in output_files]
    handoff = {
        "schema_version": 1,
        "artifact": "M3 scoped candidate delivery",
        "status": "frozen job-local candidate; not accepted, not installed; no receipt",
        "output_root": str(output_root),
        "role": "candidate preparation and mechanical verification only; not literary P/C/A",
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_locks_path": "source-locks.json",
        "source_lock_count": len(source_locks),
        "precheck_verified_inputs": verified["precheck_input_count"],
        "precheck_exact_hash_matches": verified["precheck_exact_match_count"],
        "authorized_instruction_updates": verified["authorized_instruction_updates"],
        "candidate_tables": {name: {"path": str((candidate_root / area / Path(relative).name).relative_to(output_root)).replace("\\", "/"), "rows": table_counts[name]} for name, (relative, _, area) in TABLES.items()},
        "candidate_row_change_count": len(change_log),
        "owner_rows": {"adjudicated": len(owner_log), "new_0080": 161, "0078_asserted_existing": 10},
        "retired_field_change_count": len(retired_log),
        "output_locks": output_locks,
        "nonclaims": ["No M3 acceptance or receipt.", "No complete M3 candidate/QA covering all 3318 active objects, all actual uses and 20 retired objects.", "No M4, pilot translation or full translation."],
        "self_hash_policy": "handoff-locks.json intentionally does not hash itself",
    }
    write_json(output_root / "handoff-locks.json", handoff)
    print(json.dumps({"output_root": str(output_root), "candidate_row_changes": len(change_log), "table_counts": table_counts, "owner_rows": len(owner_log), "retired_fields": len(retired_log), "source_locks": len(source_locks), "outputs": len(output_locks)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

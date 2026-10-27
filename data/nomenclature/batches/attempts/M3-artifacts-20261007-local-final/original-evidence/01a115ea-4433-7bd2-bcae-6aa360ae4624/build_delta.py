"""Emit the sole R1/R2 delta; never writes an upstream manuscript."""
import json
from pathlib import Path
from prepare_evidence import ROOT, JOB, W, P, digest, write_json

assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output must not be overwritten'
specs = [
    {
        'operation_id': 'R1-backlink', 'item_id': 'NOM-001107',
        'source_path': W+'artifact-naming.md', 'source_line': 374,
        'old': '1107主选 **Thunder-Slaying Mirror**',
        'new': '1107主选 **Mirror of Deadly Thunder**',
        'reason': 'Replace the effective earlier main-name backlink; retain the remainder of the paragraph byte for byte.',
    },
    {
        'operation_id': 'R1-final-row', 'item_id': 'NOM-001107',
        'source_path': W+'artifact-naming.md', 'source_line': 397,
        'new': '| NOM-001107 雷杀镜 — **Mirror of Deadly Thunder** | 义：雷＋杀威名，deadly修饰thunder，保致命雷威而不把雷当被杀对象；不擅补复制名或保证一击必杀；位：闪雷族至宝之一，1335实毁；声：MIRror of DEADly THUNder三重拍，长老呼名后紧接破开命令；形：the Mirror of Deadly Thunder，连续短称the mirror，复制拳回代its reflected fist，呼令裸名；域：战斗宝具凶锐；误：Thunder-Slaying与Thunder-Killing都有杀雷读法，不以换动词消歧；Thunder-Slaughter Mirror压缩关系，Mirror of Thunderous Slaughter另增屠戮规模感且更长；Lightning Reflector科技感且丢杀。 | 1335 `Mirror of Deadly Thunder—break through everything!`是长老命令而非效果保证；`It could copy techniques below the Third Step, but not the power of an ancient god.` 此Step仅所见数字接口，不改0079体系；复制拳败退后血剑刺中使镜破碎，1343仍以旧镜作比较，不复生。 |',
        'reason': 'Replace the name, old ambiguity argument, stress/article/short-form rules and the command test together. Preserve the bounded copying rule and destruction.',
    },
    {
        'operation_id': 'R2-final-row', 'item_id': 'NOM-002309',
        'source_path': P+'artifact-naming.md', 'source_line': 184,
        'new': '| 2309 朱雀铠甲 — **Vermilion Bird Armor**；朱雀火铠 **Vermilion Bird Fire Armor** | 义朱雀名形与火形，标准名构件为朱雀＋铠甲；位历代形似甲与王林一套演化分；声verMILion BIRD ARmor可宣示；形the armor、面甲faceplate；域朱雀宗圣皇护体，非朱雀本体；误Phoenix Armor并凤，Crimson Armor固定永红。1061赤甲白鸟、1195内融、1198新蓝甲俱保；1079遮面改声，1080面甲消散才向在场来客显露身份。 |',
        'reason': 'Restore the actual Chinese label and remove both invented omission rationales. Preserve English names and disclosure boundary; make the existing faceplate action accurate to 1080-P0014 (消散, not 掉落).',
    },
]
expected = {
    W+'artifact-naming.md': 'E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7',
    P+'artifact-naming.md': '5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6',
}
for op in specs:
    b = (ROOT / op['source_path']).read_bytes()
    assert digest(b) == expected[op['source_path']]
    text = b.decode('utf-8-sig')
    line = text.splitlines()[op['source_line']-1]
    if 'old' not in op:
        op['old'] = line
    assert op['old'] in line
    assert text.count(op['old']) == 1
    op['source_sha256'] = expected[op['source_path']]
    op['old_utf8_sha256'] = digest(op['old'].encode('utf-8'))
    op['new_utf8_sha256'] = digest(op['new'].encode('utf-8'))
write_json('local-delta.json', {
    'status': 'producer-revision-for-independent-counter-review-not-accepted',
    'producer_task_id': '01a115ea-4433-7bd2-bcae-6aa360ae4624',
    'scope': ['NOM-001107', 'NOM-002309'],
    'application': 'Reviewable overlays on locked W first ten batches plus effective AY. No source/manuscript/table edits are made. This is the sole exact old/new payload; revision.md explains use conditions.',
    'operations': specs,
    'unchanged_interfaces': ['U1 元神 shared root', 'all other artifact decisions', 'Chinese source and formal nomenclature tables'],
})
print('Wrote three exact operations for two objects; no upstream file was written.')

"""Package the P's explicitly authored decisions; never rewrite an input."""
import json
from prepare_inputs import ROOT, JOB, W, BZ, BL, BR, CG, PERSON, BH, digest, save

def anchor(ch, para):
    return f'SU-{ch:06d}-P{para:04d}'

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen'
    final_w_row = "| NOM-003004 逆行者之珠 — **Counterwalker bead** | 义：Counterwalker沿已裁逆行者类根，指所封力量的来源类别，非珠本身逆行；位：多枚人工失败仿珠；声：COUNterwalker / BEAD，正文可省the bead；形：a/the Counterwalker bead，复数Counterwalker beads；必要释义beads with the arts of the Counterwalkers sealed inside，不由定语数推每珠一人；域：器具类称，bead小写；误：不把之解作永久属主或制作者。Counterwalker's bead虽可成句但易引特定属主，不作自由异名；Defier's bead退出本接口，Defiance Bead会混真珠。 | 1253P0001 `used a Counterwalker bead to calculate a chance of survival`，连1252P55–61保数颗取一、珠崩成漩涡并被吸入的阶段；1267P0046 `the Counterwalker bead that had shattered during his calculation`只限该颗；1184十枚仍用`ten imitation beads`，不补Counterwalker类别；同珠词头不并原珠、仿珠与罗盘显形。 |"
    operations = []
    def delta(identifier, path, line, old, new, anchors, why):
        text = (ROOT/path).read_text(encoding='utf-8-sig')
        before_line = text.splitlines()[line-1]
        if old is None: old = before_line
        assert before_line.count(old) == 1 and text.count(old) == 1, (identifier, 'nonunique')
        operations.append({'delta_id': identifier, 'action': 'successor-consumption-overlay-only',
            'input_path': path, 'input_sha256': digest(ROOT/path), 'line': line,
            'before_line': before_line, 'before': old, 'after': new,
            'after_line': before_line.replace(old, new, 1), 'anchors': anchors,
            'reason': why, 'upstream_file_must_remain_unchanged': True})
    delta('D1', W+'artifact-naming.md', 192, None, final_w_row,
          [anchor(1183,17),anchor(1184,8),anchor(1252,56),anchor(1253,1),anchor(1267,46)],
          'Explicitly replace the entire 3004 choice, grammar, examples and old provisional root clause; no global Defiance operation.')
    selection = 'NOM-003003\t逆行之术\tSU-001252-P0060\tCounterwalking Art\tA\tL\t借逆行者推生死未来；沿已裁Counterwalker类根，完整名Counterwalking Art，短the Counterwalker art仅限已明本场推算的回指；1252P59用Summon the Counterwalkers\' art of reckoning heaven and earth!；弃Reverse Passage旅行误义，不复活Counter-Walker异写，不并泛称逆行者神通。'
    delta('D2', BZ+'selections.tsv', 397, None, selection,
          [anchor(1252,59),anchor(1252,60),anchor(1253,1),anchor(1267,46)],
          'R3: explicitly settle full name, short form and extended invocation against adopted person root.')
    delta('D3', BZ+'producer.md', 39,
          '3003的召逆行者/算天地就在1252明说，Counter-Walking Art有可追溯名构件；逆行者英语仍本包接口提案，不替另一对象接受。',
          '3003的召逆行者/算天地就在1252明说；本件后继P沿人物已裁Counterwalkers明确选择Counterwalking Art，短the Counterwalker art，1252P59呼告为Summon the Counterwalkers\' art of reckoning heaven and earth!；人物根为已裁接口，本功法新字节仍须新C及适格A。',
          [anchor(1252,59),anchor(1252,60)],
          'Correct effective interface state and spelling only inside the exact 3003 passage; preserve unrelated judgments in line 39.')
    delta('D4', BZ+'use-rules.md', 54, 'Counter-Walker', 'Counterwalker',
          [anchor(1252,59)], 'Normalize only the named person-root token; no alteration to other listed interfaces.')
    delta('D5', BZ+'n2-sources.md', 26, 'Counter-Walking', 'Counterwalking',
          [anchor(1252,60)], 'The self-coined-name example must use the selected spelling, retaining the no-external-precedent limit.')
    delta('D6', BL+'producer.md', 567, 'Counter-Walker力量', 'Counterwalker力量',
          [anchor(1252,59),anchor(1253,1),anchor(1267,46)],
          'Effective inherited use rationale has one hyphenated person-root carrier; overlay it without changing the locked historical producer.')
    save('exact-deltas.json', {
        'producer_task_id': '01a11647-9138-7592-b036-506a981d0130',
        'status': 'new-producer-proposal-not-accepted',
        'application': 'Reviewable exact successor snippets, not a patch to any frozen input. Root installs only after new C/A.',
        'deltas': operations,
        'historical_carriers_not_to_edit': [
            {'path': BR+'review.md','line':21,'reason':'Old Defier opinion is evidence of old C, never a C of this new choice.'},
            {'path': BR+'coverage.tsv','line':42,'reason':'Old review locator, not a current candidate row; downstream must route to D1 and new C/A.'},
            {'path': CG+'counter-review.md','lines':[23,25,27],'reason':'R3 retains exactly the old spellings it challenged.'},
            {'path': CG+'item-review.tsv','line':397,'reason':'Reviewed old full/short forms retain historical bytes.'},
            {'path': CG+'sources-review.md','line':9,'reason':'Historical L-source observation, not an extra active rendering.'},
        ],
        'unchanged_interfaces': [
            {'path': PERSON+'decisions.md','line':104,'effective':'the Counterwalkers / a Counterwalker / the arts of the Counterwalkers / Summon the Counterwalkers!'},
            {'path': BH+'item-review.md','line':165,'effective':'existing person C retained; not reused to sign new bead or technique words'},
            {'path': BH+'use-review.md','line':37,'effective':'existing source/power/body distinctions retained'},
            {'path': W+'artifact-naming.md','lines':[187,188,190,191],'effective':'Heaven-Defiance, Heaven-Defiance Bead, Heaven-Defiance Compass, Ni Compass and their existing constructions unchanged'},
        ],
        'no_new_registered_form_ids': True,
    })

    # Each entry below is a literary choice authored by this P, not a regex-generated translation.
    specifications = [
      (1177,28,'人物召语','Summon the Counterwalkers!','inherit-person-choice','苍松子大喝；珠吸七彩而后崩为闪电，类称复数不等多人真身到场。'),
      (1177,50,'人物召语','Summon the Counterwalkers!','inherit-person-choice','苍松子低喝，另取一枚；下文现手指，不把力量具现当真人。'),
      (1179,11,'人物召语','Summon the Counterwalkers!','inherit-person-choice','苍松子低喝；三珠中一珠先崩，三珠不自动等三个人。'),
      (1183,12,'类别／一人转化','the Counterwalkers; a Counterwalker','inherit-person-choice','玉简作者回述首次出现及四师叔化作，保声源与一人可数，不另释为修为退化。'),
      (1183,17,'封存神通','seal the arts of the Counterwalkers inside a bead','inherit-person-root-local-construction','玉简自述发现、尚不知珠究为何物；封神通而非封人。'),
      (1183,18,'多人／神通来源','those powerful Counterwalkers; their arts','inherit-person-root-local-construction','多人所有神通被封的自述不提供一珠对一人的分配表。'),
      (1183,43,'认珠与召术','the beads Cangsongzi had used to summon the Counterwalkers','inherit-person-root-local-construction','王林认出召用珠；保珠为中心，不提前把当地珠子升级3004全名。'),
      (1185,7,'人物召语','Summon the Counterwalkers!','inherit-person-choice','苍松子喷血、珠吸七彩后崩，后见模糊虚影；不等真人出珠。'),
      (1189,45,'试认一人','Could he be ... a Counterwalker?','inherit-person-root-local-construction','保王林莫非的试认语气，邻文显示被困者及醒转失败；不替他提前下全知定义。'),
      (1197,36,'人物召语','Summon the Counterwalkers!','inherit-person-choice','白发老者低沉声；P37–39虚影、盘、剑及神通，不收为逆行之术3003。'),
      (1197,39,'泛称诸术','the arts of the Counterwalkers','inherit-person-choice','由七彩之芒组成的多种神通；保与苍松子用时威力比较，不能换Counterwalking Art专名。'),
      (1197,49,'召语全部范围','Summon every Counterwalker here—show yourselves!','inherit-person-root-local-construction','仅命名呼告片段；保此地全部与现影之令，前置守界身份仍由原句承担。'),
      (1197,52,'说话者所调用能力','the Counterwalker arts I command','inherit-person-root-local-construction','老者对王林自夸；I command表达调用，非声称他制作人物或永久拥有珠；不改3003。'),
      (1198,15,'攻击神通','the arts of the Counterwalkers','inherit-person-choice','白发老者掐诀，诸术实际降临；不是人物群肉身扑来。'),
      (1198,20,'攻击被毁','all the Counterwalker arts','inherit-person-root-local-construction','此场神通崩溃不等全体逆行者死亡或所有仿珠毁灭。'),
      (1215,6,'回顾类别','the existence of the Counterwalkers','inherit-person-root-local-construction','王林回顾所知；同句仿造天逆珠另保描述性器头，不倒灌真珠。'),
      (1215,43,'珠内封术','the arts of the Counterwalkers sealed inside the bead','inherit-person-root-local-construction','条件感知：心念召唤即可现术；P39–44融合战魂是本场可用前提，解除即光消。'),
      (1234,43,'人物召语','Summon the Counterwalkers!','inherit-person-choice','王林平静声音，融合天运子魂后抛珠，神通罗盘具现，不借声口合并物件。'),
      (1234,47,'当次力量回指','that art of the Counterwalkers','inherit-person-root-local-construction','本场所召巨盘之术的一般名词短语；不是NOM-003003专名。保此场单数回指，不升级推算专名。'),
      (1240,2,'魂力来源','the power of Tianyunzi\'s Counterwalker soul','inherit-person-root-local-construction','此处借魂施另一术，更多耗王林元力；不记为施3003，不接元神译根。'),
      (1252,59,'推算扩展呼告','Summon the Counterwalkers\' art of reckoning heaven and earth!','new-local-invocation','本P收束一个召术宾语；低沉肃杀，art小写；P60完整名Counterwalking Art，在自身天地推未来，非过去旅行。'),
      (1253,1,'器物全形','used a Counterwalker bead to calculate a chance of survival','new-bead-root','数珠取一，1252已崩为漩涡并吸入；用媒介的回顾不恢复实珠形态。'),
      (1267,46,'器物省形／回顾','the Counterwalker bead that had shattered during his calculation','new-bead-root','唯一可追踪的是本次推算那颗；保天运子融合、不顾一切推衍与生机，不能说全部珠已毁。'),
    ]
    evidence = json.loads((JOB/'source-evidence.json').read_text(encoding='utf-8'))
    by_anchor = {x['anchor']: x for x in evidence['paragraphs']}
    uses = []
    for ch, para, kind, english, disposition, boundary in specifications:
        a = anchor(ch, para); src=by_anchor[a]
        uses.append({'anchor': a,'source_sha256':src['critical_sha256'],'zh':src['text'],
                     'carrier_kind':kind,'english_fragment':english,'disposition':disposition,'boundary':boundary})
    contexts = [
        {'anchors':[anchor(1183,n) for n in [17,18,22,41,42,43]], 'english':'a bead / the beads / their arts', 'rule':'已知封术能力与人工祭炼观察不推出逆行者制作或永久所有；玉简声源保留。'},
        {'anchors':[anchor(1184,n) for n in range(1,10)], 'english':'ten imitation beads / the beads / imitations of Heaven-Defiance', 'rule':'1184原段只说仿制、十枚、失败品时不加Counterwalker；失败品解释及制作者推断保王林声源。'},
        {'anchors':[anchor(1215,n) for n in range(39,46)], 'english':'the imitation bead / the bead / these beads', 'rule':'出彩界无用→借战魂融合可用→解除光消；不删条件，不把试运行当已实际召出神通。'},
        {'anchors':[anchor(1234,n) for n in range(39,48)], 'english':'a stone bead / the bead / a huge compass', 'rule':'借魂、取珠、珠爆、术形盘依次；盘不升级Ni Compass或Heaven-Defiance Compass。'},
        {'anchors':[anchor(1252,n) for n in range(55,62)], 'english':'several imitation beads / one of them / the bead / Counterwalking Art', 'rule':'第55段一生逆修不是Counterwalker自报；第56一枚，57崩成漩涡，58吸入，60身内推算，不能仍手握完整珠。'},
        {'anchors':[anchor(1267,n) for n in range(46,50)], 'english':'the Counterwalker bead / a chance of survival', 'rule':'珠已毁回顾与玉佩后来显现分别；不推所有珠毁，不把玉佩命为另一逆行者之珠。'},
        {'anchors':[anchor(1177,n) for n in [26,27,29,50,51,52]]+[anchor(1179,n) for n in [11,12,13]]+[anchor(1185,n) for n in [6,7,8,9,10]], 'english':'a bead / another bead / three beads / one of the beads / the figure', 'rule':'苍松子各场数量与模糊力量具现分开；不据模糊虚影强辨个体，不把各场珠作为同一件。'},
    ]
    save('usage-map.json', {'producer_task_id':'01a11647-9138-7592-b036-506a981d0130',
        'status':'new-local-P-not-accepted','scope_ids':['NOM-003004','NOM-003003','NOM-002469'],
        'choices':{'NOM-003004':'Counterwalker bead','NOM-003003':'Counterwalking Art','NOM-002469':'the Counterwalkers'},
        'source_uses':uses,'local_contexts':contexts,
        'limits':'English fragments test naming only, not full paragraph translation. An unchanged person root does not make new composed phrases already reviewed. No new object or form IDs.'})
    print(json.dumps({'deltas':len(operations),'literal_use_rows':len(uses),'context_rules':len(contexts)}))

if __name__ == '__main__': main()

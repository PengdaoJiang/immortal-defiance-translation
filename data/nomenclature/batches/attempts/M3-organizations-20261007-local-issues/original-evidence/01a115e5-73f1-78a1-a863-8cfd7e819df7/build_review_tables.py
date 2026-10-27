"""Serialize this C's written judgments beside the exact locked P fields."""
from pathlib import Path
import csv, json

JOB = Path(__file__).resolve().parent
P = Path('./build/cli-construction/m3-organizations-local-producer-20261007-bu/job-01')

USE_NOTES = [
    '第一人称of表族属，branch同位于下层Clan；单数上层专名正确。全句保自报，不升级跨书同一。',
    'said包住整个族属陈述；王林只是复述，单数上层与930相同而声源不混。',
    '此行只给称名，必须连保从未听过及两个是否；不给符族新增确定归属。',
    'mighty as的让步合强如；展开裸月噬仍指族群，灵儿所告经王林认知，保骄傲视点。',
    '族号保中性，奴属与庇护在当地正文表达；不将slave固化为常名。',
    '两处一族均沿同一主根；禁术、屈辱、万不得已保当地条件，不以族名代术名。',
    '以member说明青年自指族员可用；神魂之力及融入动作须在原句，不把member扩为全族集体施术。',
    '古神族魂为祈请对象，your有声源依据；slave clan为屈辱自称，不能冒王林辱称或固化族名。',
    '两个名词组分别承族与奴属关系；旁白旧约及死亡后意志持续、后来新王族解除的条件同留。',
    'protect／destroy作为族名宾语通顺；必须保不再、而是和王林的宣告层，不当全族已经灭亡。',
    '群体与people区分成立；整个月噬族之人的量化仍照源，跨场景旁白不变王林所知。',
    '同段三次族名共享主根可用；三人担任的是会中长老，不顺带认定下面九人职务。',
    'territory所有格自然，对象为领地；族人禁入与具身份者例外相邻，不绝对化。',
    '必要返修C-R1-U15：源为月噬族老者，九人资质／修为不证长老职衔；本包an elder of惯用明确职位，此处须明确年貌＋族属。参counter-review.md，C例不预签新P。',
    '第二处slaves of表达让古神为奴的目标；未来愿望不可变成现有奴属，常名不背书。',
    'whole量化全族研究投入，未保证全员能修或已经成功；P6反限必须同留。',
    '族名可保；九人被允许尝试基于资质与修为，未新增正式长老职位。',
    '单个member对应本次召影者，与1194现场闭合；不扩为全族共同施术。',
    '旁白说狂妄而并非真奴；保此评价及否定，不把slave作中性本体事实。',
    'who arrived把each限制于到场者；到场者心中疑问不等全族当场知晓原因。',
    'young man族属明确；P18明确王林不知界外场景，青年之死不扩到族群。',
    '这里源明文白发长老，elder可用；王林想查的是掌尊未知族属，勿借俘虏族属代答。',
    'many members对应大量族人战魂；其他所有被吞者的全称量化不能误套整个族群。',
    '本处虽作老者，仍是1307P55明示白发长老的同一被俘元神，elder可保持身份；不同于1195九人。',
    '主名可用；拥有指骨支持王林想必推测，不把利用方法写成已证事实。',
    'our完整专名可承威吓自夸；杀古神及不死不灭仍为老者声称，族名不先认证。',
    '三次月噬根可由the Clan及带族属的ancestor组承载；只灭一部落、另有三个，保搜魂所得；不在本包重定个人称号。',
    '完整改称句依次保叛离、自命、噬神欲望及旧新对举；此源位允许明示ancient gods，未将其塞入常名。',
    '保神秘人帮助与信心／意志因果；不按名称替其补真实身份。',
    'word devouring保被谈论的名词构件；神秘人点化与授术源声保留，后半月族继续Moon Clan。',
    '族名可用；吞的是大战死去的古神，P8的灵种与不完整神通限度不因名称抹掉。',
    'not the mark保持否定范围；弯月形相似不建立本族成员身份或另一月族ID。',
    '剩余settlements为部落星域的驻地用法，与组织本身分开；不是把所有成员都压成某一颗星。',
    'these settlements把people限制在刚说的几个部落；全体听闻仍应在完整句中表达。',
    '呼格无需the，muster为传诏命令；全族动员是命令内容，不冒已经集结完成或成功入界。',
    'all限定cultivators，保旁白动员反应与等待心态；不把凡人也自动写成修士。',
    'one branch保一处分部，destroyed在诏告所控事件内；卑鄙等贬语仍属传诏声源。',
    '记忆层、被选、圣女族属俱存；既有FORM消费1147，抹本族印不等魔蝎同族，不预添水族上层。',
    '同段两次表层沿同一专名，founding patriarch保始祖；问鼎修为另随正文，源倒字保存在中文。',
    '源明说长老，an elder有职位依据；白雪护乡心意保旁白／人物视点，不续用Renxiandao条件形。',
]

DELTA_NOTES = [
    '新主名、旧备选淘汰、主动意象、ID分立与成员／领属形态可保；泛用elders须有当地职衔依据，不能救1195P3。',
    '3029共享同一新根，race另添物种的弃选限度与旧Moon根保留；不提前添God。',
    'choices主名字节与新P一致，历史任务栏仍为旧责任，不能当新签名。',
    '3029索引同步新根，无新增同指／合ID授权。',
    '1447P4的否定辨印准确保留，新根替换不改变not范围。',
    '完整改称句与1310源文相合，P7授字、P8门槛、P10死去古神限制均在有效说明中。',
    '保873 Moon Clan及1296既有指代边界；只换新族号误根，不做全局月字替换。',
    '1194长短形共享新英语，1011／3029仍独立；其他会名旧边界不由本次处理。',
    '用法决定同步named itself和desire，保旧新名称关系及不合identity。',
    'S1678确为1194P26祈请自称，P31旁白另置；两个slave构式及其他王林贬词的声源分离正确。',
    '930完整单数上层branch构式自然，931said及清水疑问继续有效，833后期范围未决。',
    '消费已登记FORM112撤错误未登记前提，River Clan主名／记忆／抹印／限定链可保。',
    '旧无独立ID不再推成表外；该锚明确1147，常河字与魔蝎同族排除。',
    'decision从unregistered-local-organization改为1147，具体限定与实际名词组同步。',
    '承FORM219已定同指，统一Rendaoxian有文学理由；Renxiandao退场，不改中文倒序事实。',
    '874P15已实际回读并有白雪门属／长老明文；沿1918既有当地判断，非FORM首锚无限外推。',
    '撤FORM unresolved与conditional variant，decision与主稿及两个当地英语相容。',
]

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen'
    uses = list(csv.DictReader((P/'use-coverage.tsv').open(encoding='utf-8'),delimiter='\t'))
    assert len(uses) == len(USE_NOTES) == 40
    with (JOB/'use-opinions.tsv').open('w',encoding='utf-8',newline='') as f:
        fields = ['producer_physical_line'] + list(uses[0]) + ['counter_recommendation','counter_reason']
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n'); w.writeheader()
        for i,(r,note) in enumerate(zip(uses,USE_NOTES),2):
            assert ('C-R1-U15' in note) == (r['anchor']=='SU-001195-P0003')
            w.writerow({'producer_physical_line':i,**r,'counter_recommendation':'precise-local-rework' if r['anchor']=='SU-001195-P0003' else 'retain-with-stated-limits','counter_reason':note})
    changes = json.loads((P/'exact-delta.json').read_text(encoding='utf-8'))['changes']
    assert len(changes) == len(DELTA_NOTES) == 17
    with (JOB/'delta-opinions.tsv').open('w',encoding='utf-8',newline='') as f:
        fields = ['local_change','issue','file','line','old','new','counter_recommendation','counter_reason']
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n'); w.writeheader()
        for r,note in zip(changes,DELTA_NOTES):
            w.writerow({**{k:r[k] for k in fields[:6]},'counter_recommendation':'retain-with-stated-limits','counter_reason':note})
    print('40 use opinions, 17 delta opinions; one precise use rework; no acceptance.')

if __name__=='__main__': main()

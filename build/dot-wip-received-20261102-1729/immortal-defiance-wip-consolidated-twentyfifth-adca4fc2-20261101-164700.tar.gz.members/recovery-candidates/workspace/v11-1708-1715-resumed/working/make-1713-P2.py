from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];r=b.parent/'immortal-defiance-translation';d=r/'data/editorial/m5/local-20261101/v11-1708-1715';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper();hs=lambda s:hashlib.sha256(s.encode()).hexdigest().upper()
old=next(json.loads(l) for l in (d/'local-surfaces-04/producer/carriers.jsonl').read_text().splitlines() if json.loads(l)['source_paragraph_id']=='SU-001713-P0042');new=dict(old);assert old['en'].count('The greater part')==1;new['en']=old['en'].replace('The greater part','Something approaching the greater part');p=b/'local-surfaces-04/producer-successor/P42-P2.md';c=p.parent/'P42-P2-carrier.jsonl';p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists() and not c.exists();c.write_text(json.dumps(new,ensure_ascii=False)+'\n')
chain=['producer/1713-P41-P42-P.md','producer/carriers.jsonl','counter-review/1713-P41-P42-C.md','adjudication/1713-P41-P42-A.md'];locks='\n'.join(f'- local-surfaces-04/{v}: {(d/"local-surfaces-04"/v).stat().st_size} B/{H(d/"local-surfaces-04"/v)}'for v in chain)
s=f'''# SU1713 P42 quantity-only P2：恢复几乎的大份额近似

真实原P /root/resume_1315_1322_drafts，2026-11-01 UTC。本次只P42一完整EN+原整mandatory注后继，未accepted。拟正式 data/editorial/m5/local-20261101/v11-1708-1715/local-surfaces-04/producer-successor/P42-P2.md 与P42-P2-carrier.jsonl。root原字节置域后本人cmp冻，交原真实C2/A2。P41原294B EN+198B注已A接受，丝毫不改；P1/C/A和整51有效双核全部保，未提前修改最终全稿或覆写旧carrier。

## 已完整实际消费的有效链
真实C /root/review_1713_two_surfaces，A /root/adjudicate_1713_two_surfaces；与P不同。root明报C/A本人域cmp冻，原P于15:47:07实际全文读两件所有处分，不只表格。正式本批相对路径/准确锁：
{locks}

原P对The greater part无百分比/不等all便可省几乎的理由已被独立A否决，本人收回这项够用判断。P41因由实有源焦点但外部施事不被逻辑排除；P42weakness性格路线和原整注可继承，不把不利改劣性，也不因量词返修重开词义。后继所选英文未由A预准，需真实再核。

## 源、旧新完整串与精确唯一diff
source ID {new['source_paragraph_id']}，current源141B/{new['source_critical_sha256']}，patch_ids空，源不变：
{new['zh']}

旧完整EN {len(old['en'].encode())}B/{hs(old['en'])}：
{old['en']}

新完整EN {len(new['en'].encode())}B/{hs(new['en'])}：
{new['en']}

原整mandatory读者注，原样继承 {len(new['notes'].encode())}B/{hs(new['notes'])}：
{new['notes']}

唯一字符级差分：原`The greater part`→新`Something approaching the greater part`。其前首句、后全部字符（包含引号/省略号）、notes、source id/hash/zh全部同字节。raw新EN只逆向替这一唯一span就全字节复原旧EN，已实际assert；无增加新的note、无模糊的别处proof。carrier {c.stat().st_size}B/{H(c)}。标题仍显示1723《天道！》，无标题误位。

## 原P的真实再取舍：不算百分比，也不把事件改成可能
当前new `Something approaching the greater part of ...` 把名词性吸收量写成接近主要份额的那一部分，approaching正面承担几乎，greater part仍保大半向较大份额的指向。它不将量明定为51%、半数以下或几乎全部；something是量所指未精确，不是新增某个被吞噬实体。句后was absorbed仍讲吸收事件，不用maybe/probably was absorbed让几乎错误迁移为事件是否发生的不确定。

本段在W内心比较连道非性格，近似估量自有语气位置。P37一些神识被吸收并非本段贪念/弱点准确比例的测量，P43“完全不同”也不足把源近似改定实大半。因此不是看到C返修就机械插almost，而是保两层同时承担：承有大份额方向、承接近该量级而非已确定达到。正文不宣所有贪念消失、不把其余善性全部完好归还。greed和weakness共同受一量范围，不给两者各同一独立数值。

真实竞争：原The greater part顺畅却确把近似抹掉，不能只因非精确百分数而保；almost all/all but all易读却大幅推近全量，源没有给这个极限；nearly half会强缩到一半邻近，A明确未准这种算术反裁；about half同样抹大半方向。almost the greater part更短且逐词，可英语量词搭接僵硬；nearly the bulk稍顺却bulk容易强化已近全量，源此处不需要。a substantial amount少阈值却删除几乎方向。roughly the greater part围绕量级双向散布，不如approaching的接近方向；本次不禁这些普通英语而只判断当前最佳承担。

Something approaching比源四字和旧The greater part明显更长、更迂回，也带谨慎推测口吻；这是实际成本，不能宣等长/无新增文体。相比把译者hesitation塞perhaps、打断现内心句法或改整注专门给数学说明，当前让限定留在吸收量这一句法位置，完整台词仍顺接But in the end与尾省略号。它未给数字阈值、未把几乎直接当态度犹疑，作为我对源难整齐组合的有界英文选择提交。

## 不变部分的真实限度
第一句after this Heavenly Dao devoured him, he detonated his spiritual consciousness保持P42原吞噬后/自爆次序。P35交错描述吞后又阻止继续吞，本P2不趁机调序或补completelydevoured/entireconsciousness。this severed portion原无newly不加新分离时点；he/his按连续内心话指Liandaofei，称形/HeavenlyDao/spiritualconsciousness全有效原准，不因量修复新命名。

weakness in his character在性格中与greed并列的集合性弱点可涵不利倾向而非仅怯懦；source劣势仍disadvantage真竞争，注说明选择而非字典断言唯一，bad disposition是未改劣性的解释不是已证原词。原209B必注仅谈这一词义，完全保留；量近似必须由正文承担，不能往注里放“几乎略去”来补账。首开引号/尾省略号延续P40–43同一W内心分析，不升级全知叙述或现实心理学学说。

## 请求与停点
请原C2/A2检查新完整joint的量级、节奏、真实竞争和无其他变化，而非只自动检查插词。旧P42整joint仍退不可装，P41有效准保；在P2真实独立准后原作者才将该一段精确组合到整51，其他50段全部字段保，不重做有效全章双核。1715真实独立链与本案不混，未授权新范围。
'''
assert new['en'].replace('Something approaching the greater part','The greater part')==old['en'];assert all(new[k]==old[k]for k in old if k!='en');p.write_text(s)
for z in [p,c]:print(z,len(z.read_bytes()),H(z))

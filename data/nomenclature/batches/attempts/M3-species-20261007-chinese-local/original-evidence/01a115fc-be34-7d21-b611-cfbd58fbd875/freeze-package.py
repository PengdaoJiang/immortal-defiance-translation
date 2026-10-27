"""先完成全部核验，再一次写入交接锁；锁后不改任何产物。"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
TASK = '01a115fc-be34-7d21-b611-cfbd58fbd875'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def entry(name):
    p = JOB/name
    b = p.read_bytes()
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)}

def writej(name,obj):
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

assert not (JOB/'handoff-locks.json').exists(), '已冻结，禁止重复执行'
payload_names = ['identity-evidence.json','input-locks.json','decisions.authored.json','reading-scope.json','direct-evidence.jsonl','direct-evidence.md','source-anchors.json','source-patches.proposed.json','source-issues.proposed.tsv','nomenclature-successors.proposed.json']
subject = {'producer_task_id': TASK, 'role':'producer','status':'completed','accepted':False,'payload':[entry(n) for n in payload_names],'scope':['SU-000124-P0056','SU-000382-P0047','SU-000619-P0060','SU-000798-P0036','SU-001181-P0050','NOM-000117','NOM-002314'],'limits':'仅锁本地七点中文文学载荷；不是正式阶段投影、收据或接受。'}
writej('production-subject.json',subject)
subject_hash = entry('production-subject.json')['sha256']
dossier_path = JOB/'local-chinese-production.md'
body = dossier_path.read_text(encoding='utf-8')
assert 'subject_sha256:' not in body
body = body.replace('# 族类实际用法七点局部中文生产稿\n','# 族类实际用法七点局部中文生产稿\n\nsubject_sha256: '+subject_hash+'\n',1)
dossier_path.write_text(body,encoding='utf-8',newline='\n')
subprocess.run([sys.executable,'-B',str(JOB/'verify-package.py'),'--write-report'],check=True,cwd=JOB)
handoff = f'''# 局部中文P交接

生产任务：`{TASK}`；身份取本job首条thread.started。状态：生产完成、冻结交审；没有C/A、正式接受或安装。

先读 `local-chinese-production.md`，再对 `direct-evidence.md` 的连续正文审查。

四处源字提案：124P56首“魔头→巨人”；382P47“说着，老祖”之“祖→者”；619P60“古神”之“神→树”；1181P50“影兽”之“影→鹰”。仅四个精确位置，全部proposed。

798P36保字并有界未决，皮甲为载体可定；不在此处补造活体古神或唯一恢复字形。两项说明后继：117分清当前玄道宗与女子原恒岳出身，保ZHOR-006200；2314把增首留给最近承接的吉穷并还原1098的传说声源，拟以新claim后继ZHOR-004197。旧ID、旧档案和旧收据不覆盖。

old/new与依赖见 `source-anchors.json`、`source-patches.proposed.json`、`source-issues.proposed.tsv`、`nomenclature-successors.proposed.json`。`input-locks.json`锁实际根输入及上游P/C。`production-subject.json`字节哈希为 `{subject_hash}`，可读P以唯一subject_sha256绑定它。

机械核查见 `verification.json`；可重跑 `python -B verify-package.py`，冻结后不加--write-report。核查含标准管线补丁格式校验，只向其内存输入追加拟增问题行；没有把提案升级为approved或生成新读本。

另一个真实C须读本件确切冻结字节，随后由不同的适格真实A裁定。正式阶段subject、问题编号登记、生命周期、后继收据和受控安装由主任务完成。此锁不预签未来字节。506P2、841P39、343P11不重做；未作全书族类史或外部版本搜查。

宿主维护文件不列输出锁且从未写入；冻结即停。
'''
(JOB/'handoff.md').write_text(handoff,encoding='utf-8',newline='\n')
output_names = payload_names+['local-chinese-production.md','production-subject.json','verification.json','handoff.md','assemble-package.py','verify-package.py','freeze-package.py']
locks = {'producer_task_id':TASK,'status':'frozen','accepted':False,'frozen_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'outputs':[entry(n) for n in output_names],'excluded_host_files':['prompt.txt','request.json','request.json.tmp','prompt.txt.tmp','stdout.jsonl','stderr.log','result.md'],'limits':'四项修字提案、一项有界保字、两项最小说明后继；另真实C/A后方可采用。冻结不是接受，不锁自身哈希。'}
# 在落锁前核验全部待锁字节；最后一步写锁，此后仅打印其摘要。
for e in locks['outputs']:
    b=(ROOT/e['path']).read_bytes()
    assert sha(b)==e['sha256'] and len(b)==e['bytes']
writej('handoff-locks.json',locks)
print(json.dumps({'frozen':True,'producer_task_id':TASK,'handoff_sha256':entry('handoff-locks.json')['sha256'],'subject_sha256':subject_hash,'accepted':False},ensure_ascii=False))

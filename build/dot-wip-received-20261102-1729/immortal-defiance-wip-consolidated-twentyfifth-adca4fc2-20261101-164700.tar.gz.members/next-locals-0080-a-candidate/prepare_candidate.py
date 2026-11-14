import csv,hashlib,json,sys,pathlib,datetime
ROOT=pathlib.Path('.')
OUT=pathlib.Path('[historical staging path omitted]')
sys.path.insert(0,str(ROOT))
from scripts.editorial_delta import GitPinnedEditorialView
TASK='/root/adjudicate_next_locals_0080'
COMMIT='242df26b1efe6139c420bf3d34b7f1e602ccaccb'
B='data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025'
OLD='data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-m2-20261015'
H='data/nomenclature/batches/attempts/M3-N2N4-M5-NEXT-LOCALS-20261025/handoff'
CN='data/nomenclature/batches/attempts/M5-local-naming-20261023/honger/chinese'
EN='data/nomenclature/batches/attempts/M5-local-naming-20261024/honger/english'
P=B+'.producer.json'; OP=OLD+'.producer.json'; USE='data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013/actual-use-current.jsonl'
GITS=[(P,'D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692',9160934),(OP,'0F1DE31FCDCA403A40B5A146C799DFE80718A73744AC4A18F67EC2454DFA8E70',9145269),(USE,'DA2E4D3D035B232EBCD906DA0D3374B0FBD05DB28902F70D6240ED57C2FD3E61',3847177)]
def digest(raw):return hashlib.sha256(raw).hexdigest().upper()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
locks=[]
def local(path,use,expected=None,selection=None):
 raw=(ROOT/path).read_bytes();sha=digest(raw)
 if expected:assert sha==expected,(path,sha,expected)
 z=dict(path=path,sha256=sha,bytes=len(raw),read_scope=use)
 if selection:z['selection']=selection
 locks.append(z);return raw
view=GitPinnedEditorialView(ROOT,[dict(path=p,storage_path=p,sha256=h) for p,h,n in GITS],commit_oid=COMMIT)
for p,h,n in GITS:
 raw=view.read_bytes(p);assert len(raw)==n
 locks.append(dict(path=p,sha256=h,bytes=n,commit=COMMIT,read_scope=('当前完整P责任/199新增全文；280结构与逐值比较，279未变文学继承' if p==P else '旧完整P逐值比较与有效责任继承，不宣称全280论证新读' if p==OP else '仅199九个source keys的完整current_projection新读；全文件验hash不等全1552记录文学阅读'),selection=None if p!=USE else dict(line_1_based=[34,35,36,521,522,523,1000,1001,1002])))
p=view.read_json(P);op=view.read_json(OP);old_uses=view.read_jsonl(USE);view.verify()
c=json.loads(local(B+'/counter-review/counter-review.json','完整当前责任/两finding/全部逐项结构与两类新reason实读；逐指针核合','2AB8A2561E1EB36E109A7AB02B0637053FF792DB6193D8B37D52533229613704'))
pc=json.loads(local(OLD+'-counter/counter-review.json','有效旧完整C身份/链接/共同理由和199记录读取；逐项索引核对，旧文学继承','86D990043E776927A65A94451989D6EC1D1459D6DAFA6DB92CEF0E27D279D2DE'))
pa=json.loads(local(OLD+'-adjudication/adjudication.json','有效旧A身份/链接/完整共同处分和199记录读取；280处分与索引核对，非280旧论证新读','F755AB96578A8E85D4964F2D95DFB00164C7C97F24C6D5E0078DEA8F54CBE3E5'))
manifest=json.loads(local(B+'/input-manifest.json','280 item_inputs与真实M2绑定机械读取','4568BBB263418F0102B17B9C0FDE3F9A69AAF877C19F6BF02FCC32BE7BEFB2FA'))
add=[json.loads(l) for l in local(B+'/additional-current-use-projections.jsonl','三完整中英用途、四称面、全部声源/条件/未知全文新读','96D8E88BC7B7101035B089A65AB81EBB4F01C7004D476F59F0E3154C2DF99EEB').splitlines()]
english=json.loads(local(EN+'/producer/english-proposals.jsonl','整行完整主选/备选/全部条件和三完整使用段全文新读','A82259FF60D4B9505D62C6DE84251CBBEBF63B7B728D0B16DC43EC257AAB3AF3'))
chinese=json.loads(local(CN+'/producer/chinese-proposals.jsonl','完整中文构形/所指/三用途与未知全文新读','50719C2768BE87424DB611ECFD8B70C9BF6A95904FAD3FA8EEEA4DCB17FD1DE8'))
for path,use,expected in [
 (B+'/producer.md','全文当前P确认；NAME996历史措辞明确限读','296B0870AF13F95E1D74C96A1CEA0460A142FD13850CFC9B5501B583850AEEBB'),
 (B+'/counter-review/counter-review.md','全文当前独立C及限定','C2AE70D550F00A96D96D82B4A5C37903C5224EDF9B63F51489DC1FF6ABDBEF36'),
 (B+'/counter-review/reading-scope.md','全文当前C实际读域','4F76A94C1187EF439045E342EEDD7F77D34D73C1C0919AAA363686D419891C3E'),
 (B+'/counter-review/input-locks.json','当前C必要原件与锁；历史build地址不复建','A740194252D4F0B0929F154CD1344C7A4F43719EAA53C2488615CCB5D94EE238'),
 (B+'/counter-review/output-locks.json','当前C作者冻结声明和四件原字节锁',None),
 (OLD+'/P-final-confirmation.md','全文旧实际P确认和继承限度','F178B9A7A7B21AE9CD3A49B1C32F48342069308C84B80084D7B16F7578E4DE8B'),
 (OLD+'-counter/review.md','全文旧有效C可读处分','DB6E95926BD9A347C41CC91CAC137EF72594808715D3755B4B4CD5B6597BD580'),
 (OLD+'-adjudication/adjudication.md','全文旧有效A可读处分；旧A对旧C纠正优先','E67E729CB314265BDEE90BA3AE8C2FC50D255372821924618B08B58CE53F2A47'),
 (OLD+'-adjudication/reading-scope.md','全文旧A实际读域，不署为本人新读','B1C0991A1315BCA33ABB774A158E18A3BF7C52857F04D644EBD7197D752B8B42'),
 (H+'/handoff.md','全文派交范围；八新信息仅边界，不审其文学','7BA036DF6A33D50EAD544C28FE94E29E86BD6C1331ADF4F83A81BC144BCC9FDF'),
 (H+'/reading-scope.md','全文P读域与继承','A48C977A84CB8D9AF7987A57CC6B73B6625D68ADEDAC5F2D7F32A30C5B4329CE'),
 (H+'/input-locks.json','原P输入锁的0080/虹儿/当前M2及作者确认入口，不递归展开103文件','66B045451C6F5B2615D1DD0BE286135A2BCB981E15E66E096DFFDCA4EE9474EE'),
 (H+'/output-locks.json','当前P准确输出及7744确认','34AAB6150C87F343D0B9533698A4083A5AE070D27BAEED7483F7D386AEE7CE02'),
 (H+'/archive-mapping.json','签定归档映射中0080四件；不新建映射','8BFAA021798B94F2BFDFDA2210C907943A46DF0D4007C466456A87C81961B071'),
 (H+'/author-confirmations/m4-bilingual-counter-20261018/author-confirmation.md','全文作者确认；只消费NOM199和共同完整引用规则，他项不纳本裁','53770D0171F020CEBFB5A45CB50FA6BAE573F0DD41BEE28021A066F0D7D9B529'),
 (H+'/author-representation/next-locals/adjudication/adjudication.md','全文原表示A；只继承其中虹儿/共同边界，不新审八新',None),
 (CN+'/producer/producer-zh.md','全文原CN P，责任原属原P','0551A8380ACD18529784EF57B131DF9CD5DE8B0A911689055EAC969029160365'),
 (CN+'/producer/sources-zh.md','全文已裁来源范围与局限；零本人新外访','FA7DE9CFA3D704EB7701B32D7996D6385E7CDEE6BFD4BE226957B7C82E38F028'),
 (CN+'/counter/counter-review.md','全文原CN C','B6D03B022A24B1AD2794A120AC4CFF5EEA6554C10BADF6424E455C54EC452603'),
 (CN+'/adjudication/adjudication.md','全文原CN真A，全部当地条件继承','7334163463CF4DA173F2FF792CDD90802AE8FBCDE90EEC0BFA501232BCD6B13C'),
 (EN+'/producer/producer-en.md','全文原EN P全部文学理由','50DB5DAD484DEB43E0E7AD1B38EEBC2C37E5D5196664431D6D2B0DF1A90888B3'),
 (EN+'/producer/sources-en.md','全文原专业方法/访问成功失败边界；本人无新外访','CD40308FFFCF9D88671BA7C7FE5574DC265A5489534A0699A8E34D672DB757D3'),
 (EN+'/counter-review/counter-review.md','全文原EN C，原真实阅读归原C','4AEC37FB5BFCE001E67E9728CEEF08C666508B41C846CAA3F9AF7E6AE53B0051'),
 (EN+'/adjudication/adjudication.md','全文原EN真A，所有句义与声源条件继承','0BA59AAF3CC4A8DA84FCF6EACB2E0BC96F2EC210BC92A9D4338CAD6FE59A5C34'),
 ('data/editorial/m2-chinese-nomenclature-snapshot.json','当前真实M2 captured绑定字段，不重审M2','3AD84CABB444662D56D9FD4D6172D5955666739DFB6DF954CAB6429BF5FA6CB9')]:local(path,use,expected)
# Verify the six original Hong'er output locks against the retained exact domain originals.
for d in [CN+'/producer',CN+'/counter',CN+'/adjudication',EN+'/producer',EN+'/counter-review',EN+'/adjudication']:
 lock=json.loads(local(d+'/output-locks.json','原实际作者/角色冻结和输出版本实读；所列输出逐hash核，不自动扩大阅读声称'))
 for row in lock['outputs']:
  f=ROOT/d/pathlib.PurePosixPath(row['path']).name
  raw=f.read_bytes();assert digest(raw)==row['sha256'] and len(raw)==row['bytes'],str(f)
# Selected 199 interface references, not the other package's literary arguments.
lineage=json.loads(local(H+'/author-input-partial/representation-lineage.json','仅/items/8虹儿完整责任引用与共同边界','CA8E89E0FE9E72BB2298483FCE22128F564B20D8F2DEA75A20D566C68BEF2C67',{'pointer':'/items/8'}))
usemap=json.loads(local(H+'/author-input-partial/actual-use-map.json','仅/objects/8虹儿三完整用途映射',selection={'pointer':'/objects/8'}))
forms_ref=json.loads(local(H+'/author-input-partial/existing-form-references.json','只FORM557及NAME996不变声明',selection={'item_id':'NOM-000199'}))
name_raw=local('data/nomenclature/name-analysis.tsv','仅NAME996完整现行行，不称全表阅读',selection={'name_analysis_id':'NAME-000996'})
name=next(r for r in csv.DictReader(name_raw.decode().splitlines(),delimiter='\t') if r['name_analysis_id']=='NAME-000996')
forms_raw=local('data/nomenclature/forms.tsv','仅FORM557完整现行行，不称全表阅读',selection={'form_id':'FORM-000557'})
form=next(r for r in csv.DictReader(forms_raw.decode().splitlines(),delimiter='\t') if r['form_id']=='FORM-000557')
eight=json.loads(local('data/nomenclature/batches/attempts/M3-N2N4-M5-NEXT-LOCALS-20261025.producer.json','仅8个item_id集合检查199未双挂；不审八新P/C或文学','85524F25029806EAB833E6B284A710964B76ADC8B37D3C67E848B1C52730EEEB',{'pointer':'/item_records/*/item_id'}))
ids=[r['item_id'] for r in p['item_records']]
assert len(ids)==280 and len(set(ids))==280
assert ids==[r['item_id'] for r in op['item_records']]==[r['item_id'] for r in c['item_reviews']]==[r['item_id'] for r in pc['item_reviews']]==[r['item_id'] for r in pa['item_adjudications']]
changes=[r['item_id'] for r,s in zip(p['item_records'],op['item_records']) if r!=s];assert changes==['NOM-000199']
i=ids.index('NOM-000199');cur=p['item_records'][i];prev=op['item_records'][i]
changedfields=sorted(k for k in set(cur)|set(prev) if cur.get(k)!=prev.get(k))
assert changedfields==['actual_uses','current_local_form_successor','m2_item_subject_sha256','n4_system_review']
usesdiff=sorted(k for k in set(cur['actual_uses'])|set(prev['actual_uses']) if cur['actual_uses'].get(k)!=prev['actual_uses'].get(k));assert usesdiff==['additional_current_source_asset','additional_source_key_sha256s']
assert cur['exact_current_projection']==prev['exact_current_projection']
assert name==next(r for r in cur['exact_current_projection']['name_analysis'] if r['name_analysis_id']=='NAME-000996')
assert (name['status'],name['recommended_strategy'],name['pinyin_form'])==('approved','pinyin','Zhou Zihong')
assert form==forms_ref['rows'][0]
assert len(add)==3 and [x['current_projection'] for x in add]==english['actual_uses']
assert [x['source_key_sha256'] for x in add]==cur['actual_uses']['additional_source_key_sha256s']
assert all(x['linked_item_ids']==['NOM-000199'] for x in add)
assert sum(x['current_projection']['surface_count'] for x in add)==4
assert all(x['current_projection']['proposed_english'].count("Hong'er")==x['current_projection']['surface_count'] for x in add)
assert cur['current_local_form_successor']['exact_use_mapping']==usemap['objects'][8]
assert {k:v for k,v in cur['current_local_form_successor'].items() if k not in ['exact_use_mapping','exact_representation_confirmation']}==lineage['items'][8]
assert cur['n4_system_review']['canonical_owner_id']==prev['n4_system_review']['canonical_owner_id']=='ENT-0061'
assert cur['n4_system_review']['canonical_rendering']==prev['n4_system_review']['canonical_rendering']=='Zhou Zihong'
assert not set(ids)&{r['item_id'] for r in eight['item_records']}
keys=cur['actual_uses']['source_key_sha256s'];assert len(keys)==9 and keys==prev['actual_uses']['source_key_sha256s']
oldsel=[(n,r) for n,r in enumerate(old_uses,1) if r['association']['source_key_sha256'] in keys]
assert len(oldsel)==9 and len({r['association']['source_key_sha256'] for _,r in oldsel})==9
assert [n for n,r in oldsel]==[34,35,36,521,522,523,1000,1001,1002]
assert set(x['source_key_sha256'] for x in add).isdisjoint(keys)
assert {r['item_id']:r['m2_item_subject_sha256'] for r in manifest['item_inputs']}=={r['item_id']:r['m2_item_subject_sha256'] for r in p['item_records']}
assert digest(json.dumps(manifest,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==p['input_manifest_sha256']
for n,(pr,cr,ar) in enumerate(zip(p['item_records'],c['item_reviews'],pa['item_adjudications'])):
 assert pr['item_subject_sha256']==cr['item_subject_sha256']==ar['item_subject_sha256']
 assert pr['selected_rendering_id']==cr['selected_rendering_id']==ar['selected_rendering_id']
 assert pr['m2_item_subject_sha256']==cr['m2_item_subject_sha256']
 assert cr['recommendation']=='accepted' and ar['disposition']=='accepted'
 assert cr['current_P_pointer']==f'/item_records/{n}'
 assert cr['inherited_counter_review_ref']['pointer']==f'/item_reviews/{n}'
 assert cr['inherited_adjudication_ref']['pointer']==f'/item_adjudications/{n}'
checks=dict(scope='有限版本/集合/指针比较，不代文学判断，不是全QA或安装',current_items=280,unchanged_items=279,changed_item_ids=changes,changed_199_fields=changedfields,changed_199_actual_uses_fields=usesdiff,all_280_M3_subjects_unchanged=True,all_280_P_C_manifest_M2_subjects_match=True,canonical_manifest_sha256=p['input_manifest_sha256'],current_C_findings=2,current_C_all_280_recommendations='accepted',old_A_all_280_dispositions='accepted',old_199_main_projection_and_9_keys_unchanged=True,old_199_primary_use_asset_verified_in_pinned_Git=True,old_199_selected_lines=[n for n,r in oldsel],old_199_primary_keys_are_nine_records_not_nine_unique_occurrences=True,additional_full_uses_match_original=True,additional_paragraphs=3,additional_surfaces=4,NAME996_current_state='approved / pinyin / Zhou Zihong',FORM557_exact_current_row_matches=True,no_overlap_with_eight_item_ids=True,local_Honger_six_output_locks_verified=True)
dump(OUT/'finite-checks.json',checks)
dump(OUT/'input-locks.proposed.json',dict(task_id=TASK,role='adjudicator',scope_id=p['batch_id'],status='proposed-necessary-input-list-not-a-freeze',files=locks,policy='这些是实际消费的准确原件建议锁；原域或明确Git原件读取，不恢复旧build，不全局hash搜索，不递归复制旧链。未变旧链按完整原P/C/A及原附件引用继承；所列大文件hash不等全文件文学阅读。最终仅root放置后本人确认准确输出并冻结。'))
print(json.dumps(checks,ensure_ascii=False,indent=2));print('necessary originals',len(locks))

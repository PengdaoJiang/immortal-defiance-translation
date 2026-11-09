"""Pure independent extractor. Copied technical parsing helpers, never native CLI import.
Source: fixed-commit-migration-preflight-policy-once/adapter.py; scope only one SU.
No filesystem, SQLite, subprocess, network, or publication access in this module.
"""
import collections,csv,hashlib,io,json,re

SOURCE_HEADER = ('issue_id','severity','category','status','source_location','observed','proposal','confidence','evidence_or_next_action','notes')

VOLUME_HEADER = ('checkpoint_id','volume_id','first_source_unit','last_source_unit','expected_units','expected_paragraphs','zh_characters_reference','delivery_order')

STATUSES = {'pilot-draft','draft','review','approved','stale'}

CN_DIGITS = dict(zip('零〇一二两三四五六七八九',(0,0,1,2,2,3,4,5,6,7,8,9)))

CN_UNITS = {'十':10,'百':100,'千':1000,'万':10000}

NUM = '0-9零〇一二两三四五六七八九十百千万'

VOLUME_RE = re.compile(rf'^第(?P<number>[{NUM}]+)卷(?:\s+(?P<title>.*))?$')

CHAPTER_RE = re.compile(rf'^第(?P<start>[{NUM}]+)章(?:(?:\s*[-—–－~～至]\s*)第?(?P<end>[{NUM}]+)章)?(?:\s*(?P<title>.*))?$')

class Stop(Exception):
    def __init__(self, code, stage, path='', field=''):
        self.detail = {'code':code,'stage':stage,'path':path,'field':field}
        super().__init__(code)

def require(ok, code, stage, path='', field=''):
    if not ok:
        raise Stop(code,stage,path,field)

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False).encode('utf-8')

def canonsha(value):
    return sha(canonical(value))

def strict_json(raw, path):
    def unique(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,'UNKNOWN_NATIVE_CONTRACT','json',path,'duplicate_key')
            d[k]=v
        return d
    try:
        return json.loads(raw.decode('utf-8'), object_pairs_hook=unique,
                          parse_constant=lambda _: (_ for _ in ()).throw(Stop('UNKNOWN_NATIVE_CONTRACT','json',path,'nonfinite')))
    except (UnicodeError,ValueError,TypeError,RecursionError):
        raise Stop('UNKNOWN_NATIVE_CONTRACT','json',path,'syntax_or_depth') from None

def fields(value, required, allowed, path, stage='schema'):
    require(isinstance(value,dict),'UNKNOWN_NATIVE_CONTRACT',stage,path,'object_type')
    require(set(required)<=set(value),'UNKNOWN_NATIVE_CONTRACT',stage,path,'required_fields')
    require(set(value)<=set(allowed),'UNKNOWN_NATIVE_CONTRACT',stage,path,'unknown_fields')

def tsv(raw, header, path):
    try:
        rows=list(csv.reader(io.StringIO(raw.decode('utf-8')),delimiter='\t'))
    except (UnicodeError,csv.Error):
        raise Stop('UNKNOWN_NATIVE_CONTRACT','tsv',path,'encoding_or_syntax') from None
    require(rows and tuple(rows[0])==tuple(header),'UNKNOWN_NATIVE_CONTRACT','tsv',path,'header')
    require(all(len(r)==len(header) for r in rows[1:]),'UNKNOWN_NATIVE_CONTRACT','tsv',path,'row_width')
    return [dict(zip(header,r)) for r in rows[1:]]

def numeral(value):
    if value.isdigit():return int(value)
    total=section=number=0
    for char in value:
        if char in CN_DIGITS:number=CN_DIGITS[char]
        elif char in CN_UNITS:
            u=CN_UNITS[char]
            if u==10000:total+=(section+number)*u;section=number=0
            else:section+=(number or 1)*u;number=0
        else:raise Stop('UNKNOWN_NATIVE_CONTRACT','source',field='numeral')
    return total+section+number

def patched_records(raw,config,patchdoc,issues,budget):
    expected=config['expected_source']
    require(sha(raw)==expected['sha256'].upper()and len(raw)==expected['bytes'], 'COVERAGE_OR_IDENTITY_MISMATCH','source',field='baseline_bytes')
    require(not raw.startswith(b'\xef\xbb\xbf'),'UNKNOWN_NATIVE_CONTRACT','source',field='BOM')
    try:text=raw.decode('utf-8')
    except UnicodeError:raise Stop('UNKNOWN_NATIVE_CONTRACT','source',field='UTF8')from None
    require(text.endswith('\r\n')and text.count('\r\n')==expected['crlf_count']and '\r'not in text.replace('\r\n','')and '\n'not in text.replace('\r\n',''), 'COVERAGE_OR_IDENTITY_MISMATCH','source',field='CRLF')
    original=text[:-2].split('\r\n');del text
    fields(patchdoc,{'schema_version','application_model','baseline_sha256','patches'},
           {'schema_version','application_model','baseline_sha256','patches','notes','policy'},'data/editorial/patches.json')
    require(patchdoc['schema_version']==1 and patchdoc['application_model']=='line-anchored-first-then-ordered-global'and patchdoc['baseline_sha256'].upper()==expected['sha256'].upper(), 'UNKNOWN_NATIVE_CONTRACT','patch',field='model')
    require(isinstance(patchdoc['patches'],list),'UNKNOWN_NATIVE_CONTRACT','patch',field='patches')
    issueids={r['issue_id']for r in issues};require(len(issueids)==len(issues)and all(re.fullmatch(r'ISSUE-[A-Z0-9-]+',x)for x in issueids),'UNKNOWN_NATIVE_CONTRACT','patch',field='issue_ids')
    seen=set();approved=[];approved_ids=[];anchors=set()
    common={'patch_id','issue_id','status','kind','expected','replacement','reason','depends_on'}
    for p in patchdoc['patches']:
        budget.tick();require(isinstance(p,dict),'UNKNOWN_NATIVE_CONTRACT','patch',field='record')
        kind=p.get('kind');allowed=common|({'source_line'}if kind in {'replace_line','replace_text'}else set())|({'expected_occurrences'}if kind in {'replace_text','replace_global'}else set())
        fields(p,common-{'depends_on'},allowed,'data/editorial/patches.json','patch')
        require(kind in {'replace_line','replace_text','replace_global'},'UNKNOWN_NATIVE_CONTRACT','patch',field='kind')
        rid=p['patch_id'];require(isinstance(rid,str)and rid and rid not in seen,'UNKNOWN_NATIVE_CONTRACT','patch',field='id');seen.add(rid)
        require(p['issue_id']in issueids and p['status']in {'approved','proposed','rejected','withdrawn'},'UNKNOWN_NATIVE_CONTRACT','patch',field='issue_or_status')
        require(isinstance(p['expected'],str)and p['expected']and isinstance(p['reason'],str)and p['reason'].strip(),'UNKNOWN_NATIVE_CONTRACT','patch',field='anchor_or_reason')
        deps=p.get('depends_on',[]);require(isinstance(deps,list)and all(isinstance(x,str)and x for x in deps)and len(deps)==len(set(deps))and(kind=='replace_global'or not deps),'UNKNOWN_NATIVE_CONTRACT','patch',field='depends_on')
        if p['status']=='approved':require(all(x in approved_ids for x in deps),'UNKNOWN_NATIVE_CONTRACT','patch',field='forward_dependency')
        if kind=='replace_line':require(isinstance(p['replacement'],list)and all(isinstance(x,str)for x in p['replacement']),'UNKNOWN_NATIVE_CONTRACT','patch',field='replacement_lines')
        else:require(isinstance(p['replacement'],str)and p['replacement']and p['replacement']!=p['expected']and type(p.get('expected_occurrences'))is int and p['expected_occurrences']>0,'UNKNOWN_NATIVE_CONTRACT','patch',field='replacement_text')
        if kind!='replace_global':
            line=p.get('source_line');require(type(line)is int and 1<=line<=len(original),'UNKNOWN_NATIVE_CONTRACT','patch',field='source_line')
            if p['status']=='approved':require(line not in anchors,'UNKNOWN_NATIVE_CONTRACT','patch',field='duplicate_anchor');anchors.add(line)
        if p['status']=='approved':approved.append(p);approved_ids.append(rid)
    anchored={p['source_line']:p for p in approved if p['kind']!='replace_global'}
    records=[]
    for line,text in enumerate(original,1):
        if line%2048==0:budget.tick()
        p=anchored.get(line)
        if p is None:records.append((line,text,(),0));continue
        if p['kind']=='replace_line':
            require(text==p['expected'],'COVERAGE_OR_IDENTITY_MISMATCH','patch',field='line_anchor')
            records.extend((line,value,(p['patch_id'],),part)for part,value in enumerate(p['replacement']))
        else:
            require(text.count(p['expected'])==p['expected_occurrences'],'COVERAGE_OR_IDENTITY_MISMATCH','patch',field='text_count')
            records.append((line,text.replace(p['expected'],p['replacement']),(p['patch_id'],),0))
    globals_=[p for p in approved if p['kind']=='replace_global']
    def count(needle):
        total=0
        for j,r in enumerate(records):
            if j%2048==0:budget.tick()
            total+=r[1].count(needle)
        return total
    initial={p['patch_id']:count(p['expected'])for p in globals_};applied={p['patch_id']for p in anchored.values()}
    for p in globals_:
        budget.tick();deps=p.get('depends_on',[])
        require(all(x in applied for x in deps)and(deps or initial[p['patch_id']]==p['expected_occurrences'])and count(p['expected'])==p['expected_occurrences'], 'COVERAGE_OR_IDENTITY_MISMATCH','patch',field='global_count_or_dependency')
        for j,(line,text,ids,part)in enumerate(records):
            if j%2048==0:budget.tick()
            if p['expected']in text:records[j]=(line,text.replace(p['expected'],p['replacement']),ids+(p['patch_id'],),part)
        applied.add(p['patch_id'])
    return original,records,{'total_patches':len(patchdoc['patches']),'approved_patches':len(approved),'kinds':dict(collections.Counter(p['kind']for p in approved))}

def source_structure(original,records,config,budget):
    volumes=[];markers=[];structure=[]
    critical=hashlib.sha256()
    for i,(line,text,ids,part)in enumerate(records):
        if i%2048==0:budget.tick()
        critical.update(text.encode('utf-8'));critical.update(b'\r\n')
        v=VOLUME_RE.fullmatch(text)
        if v:
            num=numeral(v['number']);volumes.append({'ordinal':len(volumes)+1,'volume_id':f'V{num:02d}','declared_number':num,'title_zh':(v['title']or'').strip(),'heading_critical':text,'source_line':line,'index':i,'units':[]});structure.append(i);continue
        c=CHAPTER_RE.fullmatch(text)
        if c:
            require(bool(volumes),'COVERAGE_OR_IDENTITY_MISMATCH','source',field='chapter_before_volume')
            a=numeral(c['start']);z=numeral(c['end'])if c['end']else a
            require(z>=a,'COVERAGE_OR_IDENTITY_MISMATCH','source',field='descending_range')
            markers.append((i,a,z,(c['title']or'').strip(),volumes[-1]['volume_id']));structure.append(i)
    expected=config['expected_structure']
    require(len(volumes)==expected['volumes']and [v['declared_number']for v in volumes]==list(range(1,len(volumes)+1))and len(markers)==expected['source_units']and structure,'COVERAGE_OR_IDENTITY_MISMATCH','source',field='structure_counts')
    nxt={x:y for x,y in zip(structure,structure[1:]+[len(records)])};freq=collections.Counter(x[1]for x in markers);seen=collections.Counter();units=[];vby={v['volume_id']:v for v in volumes};classified=set(structure);metadata=[];para_hash=hashlib.sha256();paragraphs=0
    for i in range(structure[0]):
        line,text,ids,part=records[i]
        if text!='':
            pid=f'PT-000001-P{len(metadata)+1:04d}';classified.add(i)
            metadata.append({'source_id':pid,'kind':'paratext','source_line':line,'zh_critical':text,'critical_sha256':sha(text.encode())})
    for ordinal,(i,a,z,title,vid)in enumerate(markers,1):
        budget.tick();line,heading,hids,_=records[i];seen[a]+=1;start=i+1;end=nxt[i]
        while start<end and records[start][1]=='':start+=1
        while end>start and records[end-1][1]=='':end-=1
        uid=f'SU-{ordinal:06d}';pc=0;chars=0;uh=hashlib.sha256(heading.encode())
        for j in range(start,end):
            pl,text,ids,part=records[j];uh.update(b'\n');uh.update(text.encode())
            if text!='':
                pc+=1;chars+=len(text.strip());classified.add(j)
                para_hash.update(canonical([f'{uid}-P{pc:04d}',pl,sha(original[pl-1].encode()),sha(text.encode()),list(ids),part]));para_hash.update(b'\n')
        kind='range'if z>a else 'repeated-number'if freq[a]>1 else 'normal'
        u={'ordinal':ordinal,'source_unit_id':uid,'volume_id':vid,'declared_start':a,'declared_end':z,'declared_occurrence':seen[a],'heading_kind':kind,'title_zh':title,'heading_critical':heading,'source_line_start':line,'source_anchor_sha256':sha(original[line-1].encode()),'paragraph_count':pc,'character_count':chars,'critical_sha256':uh.hexdigest().upper()}
        units.append(u);vby[vid]['units'].append(uid);paragraphs+=pc
    cover=collections.Counter()
    for u in units:cover.update(range(u['declared_start'],u['declared_end']+1))
    last=expected['last_declared_chapter'];repeated=[n for n in range(1,last+1)if cover[n]>1]
    require(not[n for n in range(1,last+1)if cover[n]==0]and repeated==expected['repeated_declared_numbers']and not[n for n in cover if not 1<=n<=last]and units[-1]['declared_end']==last,'COVERAGE_OR_IDENTITY_MISMATCH','source',field='declared_coverage')
    require([[u['declared_start'],u['declared_end']]for u in units if u['declared_end']>u['declared_start']]==expected['composite_ranges'],'COVERAGE_OR_IDENTITY_MISMATCH','source',field='composite_ranges')
    for prev,cur in zip(units,units[1:]):
        require(cur['declared_start']==prev['declared_end']+1 or prev['declared_start']==prev['declared_end']==cur['declared_start']==cur['declared_end'],'COVERAGE_OR_IDENTITY_MISMATCH','source',field='declared_order')
    require([len(v['units'])for v in volumes]==expected['volume_unit_counts'],'COVERAGE_OR_IDENTITY_MISMATCH','source',field='volume_counts')
    volkeys=('ordinal','volume_id','declared_number','title_zh','heading_critical','source_line')
    unitkeys=('ordinal','source_unit_id','volume_id','declared_start','declared_end','declared_occurrence','heading_kind','title_zh','heading_critical','source_line_start','source_anchor_sha256')
    signature=canonsha({'volumes':[{k:v[k]for k in volkeys}for v in volumes],'units':[{k:u[k]for k in unitkeys}for u in units]})
    require(signature==expected['structure_signature_sha256'],'COVERAGE_OR_IDENTITY_MISMATCH','source',field='structure_signature')
    require(all(text==''or i in classified for i,(_,text,_,_)in enumerate(records)),'COVERAGE_OR_IDENTITY_MISMATCH','source',field='unclassified_nonblank')
    for v in volumes:metadata.append({'source_id':v['volume_id']+'-H','kind':'volume-heading','source_line':v['source_line'],'zh_critical':v['heading_critical'],'critical_sha256':sha(v['heading_critical'].encode())})
    metadata.sort(key=lambda x:(x['source_line'],x['source_id']));metadata_sha=canonsha(metadata)
    for u in units:
        u['title_present']=bool(u.pop('title_zh'));u.pop('heading_critical')
    for v in volumes:v.pop('title_zh');v.pop('heading_critical');v.pop('index')
    result={'source_units':len(units),'paragraphs':paragraphs,'volumes':len(volumes),'metadata_items':len(metadata),'critical_sha256':critical.hexdigest().upper(),'structure_signature_sha256':signature,'ordered_paragraph_identity_sha256':para_hash.hexdigest().upper(),'patch_hash_domain':'raw source bytes, CRLF critical stream, LF SU blocks remain distinct'}
    return units,volumes,{'source_metadata_sha256':metadata_sha,'ids':[m['source_id']for m in metadata]},result

class GraphCounts:
    def __init__(self):
        self.c=collections.Counter();self.examples={};self.ordered=hashlib.sha256();self.components=collections.Counter()
    def add(self,owner,segments,source_ids,source_key,target_prefix,status,budget):
        order={sid:i for i,sid in enumerate(source_ids)};covered=set();previous=-1;edges=[];adj=collections.defaultdict(list);parent={};empties=0
        def find(x):
            parent.setdefault(x,x)
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        def join(a,b):
            a=find(a);b=find(b)
            if a!=b:parent[b]=a
        require(isinstance(segments,list),'UNKNOWN_NATIVE_CONTRACT','target',owner,'segments')
        for n,s in enumerate(segments,1):
            if n%256==0:budget.tick()
            fields(s,{'target_segment_id',source_key,'en'},{'target_segment_id',source_key,'en','notes'},owner,'target')
            tid=target_prefix+f'{n:04d}';require(s['target_segment_id']==tid,'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'target_id_order')
            ids=s[source_key];require(isinstance(ids,list)and ids and all(isinstance(x,str)for x in ids)and len(ids)==len(set(ids)),'UNKNOWN_NATIVE_CONTRACT','target',owner,'source_refs')
            require(all(x in order for x in ids),'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'source_ref_owner')
            nums=[order[x]for x in ids];require(nums==sorted(nums)and min(nums)>=previous,'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'source_ref_order');previous=max(previous,max(nums))
            require(isinstance(s['en'],str)and('notes'not in s or isinstance(s['notes'],str)),'UNKNOWN_NATIVE_CONTRACT','target',owner,'text_types')
            empties+=not bool(s['en'].strip());covered.update(ids)
            if len(ids)>1:self.c['targets_with_multiple_sources']+=1;self.examples.setdefault('many_to_one',{'owner':owner,'target':tid,'sources':ids[:12],'source_count':len(ids)})
            for sid in ids:edges.append((sid,tid));adj[sid].append(tid);join('s:'+sid,'t:'+tid);self.ordered.update(canonical([owner,tid,sid]));self.ordered.update(b'\n')
        reverse=[(sid,tid)for sid,tids in adj.items()for tid in tids]
        require(sorted(edges)==sorted(reverse),'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'bidirectional_edge_set')
        for sid,tids in adj.items():
            if len(tids)>1:self.c['sources_with_multiple_targets']+=1;self.examples.setdefault('one_to_many',{'owner':owner,'source':sid,'targets':tids[:12],'target_count':len(tids)})
        comps=collections.defaultdict(lambda:[0,0])
        for node in parent:comps[find(node)][0 if node.startswith('s:')else 1]+=1
        for counts in comps.values():
            kind='one_to_one'if counts==[1,1]else 'one_to_many'if counts[0]==1 else 'many_to_one'if counts[1]==1 else 'many_to_many'
            self.components[kind]+=1
            if kind=='many_to_many':self.examples.setdefault(kind,{'owner':owner,'source_nodes':counts[0],'target_nodes':counts[1]})
        missing=len(source_ids)-len(covered)
        require(status not in {'review','approved'}or(not missing and not empties),'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'reviewed_coverage')
        self.c.update({'owners':1,'source_items':len(source_ids),'target_segments':len(segments),'alignment_edges':len(edges),'covered_source_items':len(covered),'missing_source_items':missing,'empty_target_segments':empties})
        return {'complete':not missing,'empty':empties,'segments':len(segments)}
    def report(self):return {'counts':dict(self.c),'component_counts':dict(self.components),'examples_ids_only':self.examples,'ordered_edges_sha256':self.ordered.hexdigest().upper(),'raw_edges_preserved_in_report':False,'semantic_migration_performed':False}

def validate_target(doc,u,graph,budget):
    owner=u['source_unit_id'];req={'schema_version','source_unit_id','source_critical_sha256','status','segments'}
    fields(doc,req,req|{'chapter_title_en','notes'},owner,'target')
    require(doc['schema_version']==1 and doc['source_unit_id']==owner and doc['source_critical_sha256']==u['critical_sha256']and doc['status']in STATUSES,'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'identity_basis_status')
    require(all(k not in doc or isinstance(doc[k],str)for k in ('notes','chapter_title_en')),'UNKNOWN_NATIVE_CONTRACT','target',owner,'optional_types')
    title=not u['title_present']or bool(doc.get('chapter_title_en','').strip())
    require(doc['status']not in {'review','approved'}or title,'COVERAGE_OR_IDENTITY_MISMATCH','target',owner,'required_title')
    r=graph.add(owner,doc['segments'],[f'{owner}-P{n:04d}'for n in range(1,u['paragraph_count']+1)],'source_paragraph_ids',owner+'-T',doc['status'],budget)
    r.update({'status':doc['status'],'source_critical_sha256':doc['source_critical_sha256'],'title_translated':title});return r

def volume_scopes(rows,units,volumes,metadata):
    require(len(rows)==len(volumes),'COVERAGE_OR_IDENTITY_MISMATCH','scope',field='volume_plan_rows')
    ub={u['source_unit_id']:u for u in units};scopes={}
    for r,v in zip(rows,volumes):
        try:count=int(r['expected_units']);paras=int(r['expected_paragraphs']);delivery=int(r['delivery_order'])
        except ValueError:raise Stop('UNKNOWN_NATIVE_CONTRACT','scope',field='volume_plan_integer')from None
        require(r['checkpoint_id']=='TR-'+v['volume_id']and r['volume_id']==v['volume_id']and r['first_source_unit']==v['units'][0]and r['last_source_unit']==v['units'][-1]and count==len(v['units'])and paras==sum(ub[x]['paragraph_count']for x in v['units'])and delivery==v['ordinal'],'COVERAGE_OR_IDENTITY_MISMATCH','scope',r['checkpoint_id'],'membership_counts')
        scopes[r['checkpoint_id']]={'scope_id':r['checkpoint_id'],'kind':'volume','volume_id':v['volume_id'],'source_unit_ids':v['units']}
    scopes['TR-META']={'scope_id':'TR-META','kind':'metadata','metadata_source_ids':metadata['ids']};return scopes




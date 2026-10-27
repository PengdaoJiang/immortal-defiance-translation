from recovery_audit import *
base=ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v7/candidate-root'
forms=list(csv.DictReader(read(base/'nomenclature/forms.tsv').splitlines(),delimiter='\t'));sel=list(csv.DictReader(read(base/'nomenclature/english-main-selections.tsv').splitlines(),delimiter='\t'))
records={}
for k in obj(OLD/'audit/package-checks.json'):
    d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json');records.update({r['item_id']:(k,r) for r in d['item_records']})
dest={147:1758,222:235,223:215,227:233,289:None,560:188,746:1062,968:952,1084:1051,1189:1289,1199:1289,1240:1062}
out=[]
for n,t in dest.items():
    iid='NOM-'+str(n).zfill(6);target='NOM-'+str(t).zfill(6) if t else None
    old=next(r for r in obj(OLD/'audit/retired-carriers.json') if r['item']['item_id']==iid)
    row={'retired_id':iid,'zh_form':old['item']['zh_form'],'target':target,'no_selected_retired_row':not any(r['item_id']==iid for r in sel),'retired_M2_notes_preserved':old['item']['notes']}
    if target:
        k,r=records[target];loc=r['effective_inherited_literary_chain']['selection_locator'];p,line=loc.rsplit(':',1)
        text=read(p).splitlines()[int(line)-1] if line.isnumeric() else read(p)
        row.update({'target_package':k,'current_main':r['exact_current_projection']['selection']['english_main'],'target_current_forms':[f for f in forms if f['item_id']==target],'target_N4':r['n4_system_review'],'source_locator':loc,'source_text':text})
    out.append(row)
save('retired-actual-destinations.json',out)
for r in out:
    print(r['retired_id'],r['zh_form'],'->',r['target'],r.get('current_main'),'no-selected',r['no_selected_retired_row'])
    print('FORMS',json.dumps(r.get('target_current_forms'),ensure_ascii=False));print('SOURCE',r.get('source_text','No independent object; long-word boundaries only.'))
finish()

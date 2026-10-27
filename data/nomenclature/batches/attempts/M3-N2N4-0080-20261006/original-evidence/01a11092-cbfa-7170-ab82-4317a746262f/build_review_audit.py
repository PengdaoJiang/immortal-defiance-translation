"""Reproduce C-only extracts; no production tables, corpus, or P artifact is changed."""
import review_audit as a
import csv, json, collections, re

def writej(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def writejl(path, values):
    path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in values),encoding='utf-8')

ps=a.corpus()
us={r['source_unit_id']:r for r in a.rows(a.ROOT/'build/manifests/source-units.jsonl')}
positive1={
 'direct-person-name-use','registered-local-form-reference','inherited-exact-upstream-reviewed-resolved-referent',
 'source-spelling-variant-preserved-identity-link-conditional','same-scene-competing-source-name-form-preserve',
 'registered-alias-or-short-name-reference','registered-title-reference','same-scene-heading-body-spelling-competition-unresolved',
 'later-name-bearing-manifestation-identity-limit','explicit-likeness-reference-do-not-turn-into-alias'
}
positive2={'actual-person-name-use','registered-title-form','alternate-registered-name-form','registered-epithet-form',
 'registered-intimate-form','registered-name-form','actual-name-use-with-assumed-body-identity','registered-expanded-name-form'}

# These strings already occur in P or its explicitly adopted local choices.
# There is no newly supplied title, nickname or grammatical rewrite in this projection.
explicit1={('NOM-002807','启明'):'Qiming',('NOM-002807','高启明'):'Gao Qiming',
 ('NOM-002609','陈研'):'Chen Yan',('NOM-001845','钱锋'):'Qian Feng',
 ('NOM-000549','孙云山'):'Sun Yunshan',('NOM-000771','姚长空'):'Yao Changkong',
 ('NOM-001778','云沌'):'Yundun',('NOM-001620','芷曼'):'Zhiman'}
projection=[];errors=[]
for j in [1,2]:
    rel=f'build/cli-construction/m3-han-uses-continue-20261006-g/job-0{j}/use-map.jsonl'
    for line,r in enumerate(a.rows(a.ROOT/rel),1):
        s=r['source'] if j==1 else r
        anchor=s['anchor'];span=s['span_0_based'];surface=s['surface'];i=r['item_id']
        positive=r['disposition'] in (positive1 if j==1 else positive2)
        if not positive: en=None;mode='retained-disposition-no-target-name-output'
        elif j==2:en=r.get('local_english_adaptation');mode='P-adopted-g2-English-unit'
        elif (i,surface) in explicit1:en=explicit1[(i,surface)];mode='P-explicit-surface-rule'
        elif surface==a.BY[i]['item_surface_zh']:en=a.BY[i]['producer_selected_english'];mode='P-canonical-name-unit'
        else:en=None;mode='P-instruction-without-selected-English-unit'
        txt=ps[anchor]['zh_critical'] if anchor in ps else us[anchor.split('#')[0]]['heading_critical']
        valid=txt[span[0]:span[1]]==surface
        if not valid:errors.append([rel,line,anchor,span,surface,txt[span[0]:span[1]]])
        projection.append({'input_path':rel,'input_line':line,'candidate_id':r['candidate_id'],'item_id':i,
          'anchor':anchor,'span_0_based':span,'surface':surface,'inherited_disposition':r['disposition'],
          'p_bound_english_unit':en,'projection_basis':mode,'exact_source_span':valid,
          'limit':'C audit of bound units, not a sentence translation, acceptance, or new P selection; review findings may require a wider phrase or reroute.'})

rel='build/cli-construction/m3-han-uses-continue-20261006-g/job-02/supplemental-local-form-occurrences.jsonl'
for line,r in enumerate(a.rows(a.ROOT/rel),1):
    excluded=r['occurrence_id']=='WANER-119'
    en=r.get('local_title_english_adaptation') or r.get('local_phrase_english_adaptation') or r.get('local_english_adaptation')
    surface=r.get('local_phrase_surface') or r['surface']
    span=r.get('local_phrase_span_0_based') or r['span_0_based']
    # Heading whole phrase is already supplied by g2; select that whole title, not its name substring.
    if r.get('local_title_english_adaptation'):span=[0,len(surface)]
    anchor=r['source_anchor'];txt=ps[anchor]['zh_critical'] if anchor in ps else us[anchor.split('#')[0]]['title_zh']
    valid=txt[span[0]:span[1]]==surface
    if not valid:errors.append([rel,line,anchor,span,surface,txt[span[0]:span[1]]])
    projection.append({'input_path':rel,'input_line':line,'candidate_id':r['occurrence_id'],'item_id':'NOM-000224',
      'anchor':anchor,'span_0_based':span,'surface':surface,'inherited_disposition':r['local_use_group'],
      'p_bound_english_unit':None if excluded else en,'projection_basis':'P-explicit-exclusion' if excluded else 'P-adopted-g2-English-phrase-or-unit',
      'exact_source_span':valid,'limit':'Same scope limitation as other C audit rows; WANER-111/112 voice limits are disputed in R05.'})
writejl(a.JOB/'english-output-audit.jsonl',projection)

# Record overrides verbatim rather than decide among a slash-list on P's behalf.
overrides=[]
for r in a.D:
    for n,v in enumerate(r.get('local_use_overrides',[]),1):
        overrides.append({'item_id':r['item_id'],'override_index':n,'P_verbatim':v,
          'C_limit':'English alternatives and unselected grammatical options remain P choices to resolve where the review identifies a substantive gap.'})
writejl(a.JOB/'p-override-audit.jsonl',overrides)

reads={};readcounts={}
for f in sorted((a.JOB/'read-packets').glob('*.jsonl')):
    data=a.rows(f);readcounts[f.name]=len([r for r in data if not r.get('not_paragraph')])
    for r in data:
        if r.get('not_paragraph'):continue
        ent=reads.setdefault(r['anchor'],{'anchor':r['anchor'],'critical_sha256':r['critical_sha256'],'packets':[]})
        ent['packets'].append(f.name)
heads=['SU-000436','SU-000646','SU-000809','SU-000866','SU-001930','SU-002078']
writej(a.JOB/'reading-scope.json',{
 'counter_task_id':'01a11092-cbfa-7170-ab82-4317a746262f',
 'meaning':'Full Chinese paragraphs printed and read by this C; extraction is not itself a claim of reading. Repeated paragraphs are deduplicated here.',
 'new_read_unique_body_paragraphs':len(reads),'packet_counts_with_overlap':readcounts,'body_paragraphs':list(reads.values()),
 'separately_read_headings':[{'anchor':k+'#heading','title_zh':us[k]['title_zh'],'critical_sha256':us[k]['critical_sha256']} for k in heads],
 'inherited':'g1/g2 and i actual previously read scope and writers remain credited in counter-review.md; this is not a new full-corpus reading.'})
writej(a.JOB/'projection-checks.json',{'audit_rows':len(projection),'g1_rows':4700,'g2_rows':15418,'waner_candidate_rows':245,
 'source_span_errors':errors,'basis_counts':dict(collections.Counter(r['projection_basis'] for r in projection)),
 'selected_unit_contains_CJK':[r['candidate_id'] for r in projection if r['p_bound_english_unit'] and re.search('[\u4e00-\u9fff]',r['p_bound_english_unit'])],
 'positive_claim_limit':'Span matching/coverage do not determine referent, voice, or adequacy; this audit creates no translations or acceptance.'})
print(json.dumps({'projection_rows':len(projection),'span_errors':len(errors),'unique_C_read_body':len(reads)},ensure_ascii=False))

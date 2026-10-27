import pathlib,re,json,sys,hashlib
J=pathlib.Path(__file__).resolve().parent
if sys.argv[1]=='prepare':
    text='\n'.join((J/'reading'/f'{i:03}.txt').read_text('utf-8') for i in range(21,81))
    blocks=re.split(r'(?=\[\d+\] F\d+:|\nFILE F\d+:)',text)
    out=[]
    for b in blocks:
        if not b.strip(): continue
        if re.match(r'\[\d+\] F\d+:.*\.tsv/row\d+/(?:source_line|section_start|section_end)\n\d+\s*$',b): continue
        b=re.sub(r'(\[\d+\]) (F\d+):[^\n]*?\.(?:jsonl?|tsv|md)(?=[:/])',r'\1 \2',b)
        out.append(b.strip())
    chunks=[];acc=[];n=0
    for b in out:
        if n+len(b)>20000 and acc:chunks.append('\n'.join(acc));acc=[];n=0
        acc.append(b);n+=len(b)+1
    if acc:chunks.append('\n'.join(acc))
    d=J/'compact-reading';d.mkdir(exist_ok=True)
    for i,c in enumerate(chunks): (d/f'{i+1:03}.txt').write_text(c,'utf-8')
    print({'chunks':len(chunks),'characters':sum(map(len,chunks))})
else:
    p=J/'compact-reading'/f'{int(sys.argv[1]):03}.txt'
    print(p.read_text('utf-8'))
    with (J/'reading-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'compact_chunk':int(sys.argv[1]),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'status':'displayed, not automatic reading attestation'})+'\n')

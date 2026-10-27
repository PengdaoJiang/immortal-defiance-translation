import remainder_audit as a,sys
n=sys.argv[1];files=sys.argv[2:]
q=a.JOB/n/'output-locks.json';assert not q.exists()
a.save(n+'/output-locks.json',{'task_id':a.TASK,'status':'frozen stable delivery-verification subset; not acceptance','files':[{'path':a.path(f).relative_to(a.ROOT).as_posix(),'sha256':a.sha(f),'bytes':a.path(f).stat().st_size} for f in files]})
print(n,a.sha(q))

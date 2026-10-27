from read_view import *
from review_tools import sha

def write_local(name,x):
    (Path(__file__).parent/name.replace('-draft','-A')).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
code=(CBASE/'check_bindings.py').read_text('utf-8-sig')
code=code.replace('from review_tools import *','from review_tools import *\nwrite=write_local')
exec(compile(code,str(CBASE/'check_bindings.py'),'exec'),dict(globals()))

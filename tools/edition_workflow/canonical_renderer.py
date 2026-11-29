"""Canonical pinned reader source loader; no archive execution or migration service."""
import sys,types
from pathlib import Path
from version_outlet import Conflict,digest,path

READER_PINS={
 'read_master_chapter.py':'9864c66a4411d1657d46dba48743ea96e5dfb0477f6686168db7e904fa19b865',
 'master_note_text.py':'61c9be28a7faf62206fce94e6d378939f3e6c3429ae0326b95adc5869f521ab2',
 'translation_presentation.py':'8e5c42b71d632b4e924c256202d122aae1034cd4f512817a5131f7ace13d2b52'}

def trusted_renderer():
 # Compile only these pinned source bytes; do not consult .pyc or archive code.
 raw={}
 for name,expected in READER_PINS.items():
  p=path(Path(__file__).parent/'trusted_reader'/name);data=p.read_bytes()
  if digest(data)!=expected:raise Conflict('trusted renderer drift')
  raw[name]=(p,data)
 package='_edition_canonical_reader'
 module=types.ModuleType(package);module.__path__=[];sys.modules[package]=module
 for name in ('master_note_text.py','translation_presentation.py','read_master_chapter.py'):
  full=package+'.'+name[:-3];m=types.ModuleType(full);m.__package__=package
  p,data=raw[name];m.__file__=str(p);sys.modules[full]=m
  exec(compile(data,str(p),'exec'),m.__dict__)
 return sys.modules[package+'.read_master_chapter']


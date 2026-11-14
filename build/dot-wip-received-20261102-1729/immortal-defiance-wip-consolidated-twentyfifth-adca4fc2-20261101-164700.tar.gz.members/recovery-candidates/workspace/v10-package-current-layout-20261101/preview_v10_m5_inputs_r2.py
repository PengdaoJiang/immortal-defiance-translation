#!/usr/bin/env python3
"""V10-only mechanical preview; no receipt, execute, repo write or literary authorship.
Inventory may be partial. prepare-manifest fails until all 136 FORMAL drafts exist.
Root must supply the real volume producer; actual P freezes only after own work.
"""
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace
from collections import defaultdict
import argparse,csv,io,json,re,hashlib,sys,tempfile,importlib.util
sys.dont_write_bytecode=True
# Existing native primitives are external read-only code, never copied or repaired.
# Lock every explicit transitive import BEFORE executing the inherited V05 module.
REUSE_DEPENDENCIES = {'[historical staging path omitted]': ('F219CACA7F175FE47F889F5FBB707ACDE52F31B5E7CB3193E3A7E4078AD51977', 30817), '[historical staging path omitted]': ('328FA05B4B4A74204D326338809234C233EA331D7E8EB7AB2C7C512660CEF025', 16085), '[historical staging path omitted]': ('2C227B51978216498091D7B79DDA53054B4A53F089BE72DE5C54A60E121971FF', 19476), '[historical staging path omitted]': ('1E2441E96D96158D973D1E8CC1948CE1432274D04EFE2A8D14EB8FF8A2F33268', 23668), '[historical staging path omitted]': ('9C8DA4C4849A9E9EF580007B2E905C3AF199F345AE322C241B2ACE3F1A0A1F6E', 28878), '[historical staging path omitted]': ('E9A9F37A53A2182BE306F43FF32FAAEFC30060B5181F1FBF357C2429F8578BA8', 15239)}
PIPELINE_DEPENDENCIES = {'scripts/novel_pipeline.py': ('67DC5192E24FA3C4DD36B78FC2E50A0B98BBB9F66805DF6A2D9D7E6014EA00C5', 1368420), 'scripts/project_paths.py': ('BDA9C55599E3B10F3590084E856627E49C0EBBCBFC21D1311C36513BF400ECAC', 6758), 'scripts/m3_m2_validation_reuse.py': ('7371C008EE54368C613066842DB8E0884A27A2425C738E7B736B01480623112B', 18171), 'scripts/pipeline_governance.py': ('62E58F463C382A6FF59A622EC8A40BEB81B566677CC05F21099C834856981E38', 55170), 'scripts/m2_recall_projection.py': ('42F9E5F309BBD15ACB0762E40E909F45B63D1EF78827BCC16FD361F20662BFF0', 25843)}
def verify_code_dependencies():
 for path,expected in REUSE_DEPENDENCIES.items():
  raw=Path(path).read_bytes()
  if (hashlib.sha256(raw).hexdigest().upper(),len(raw))!=expected:
   raise RuntimeError('Exact inherited code dependency changed: '+path)
verify_code_dependencies()
spec=importlib.util.spec_from_file_location('existing_v05_readonly_primitives','[historical staging path omitted]');v5=importlib.util.module_from_spec(spec);spec.loader.exec_module(v5)
verify_code_dependencies()
v=v5.v;require=v.require;digest=v.digest
def import_locked_pipeline(root):
 for path,expected in PIPELINE_DEPENDENCIES.items():
  raw=(root/path).read_bytes()
  require((digest(raw),len(raw))==expected,'Exact native pipeline dependency changed: '+path)
 p=v.import_pipeline(root)
 for path,expected in PIPELINE_DEPENDENCIES.items():
  raw=(root/path).read_bytes()
  require((digest(raw),len(raw))==expected,'Native pipeline changed during import: '+path)
 return p
IDS=[f'SU-{n:06d}' for n in range(1468,1604)];SCOPE='TR-V10';TEMPLATE=v5.TEMPLATE
MECHANICAL_PREPARER='/root'  # Actual preparer of the exact retained r1; metadata correction only.
TECHNICAL_TOOL_AUTHOR_TASK_ID='/root/prepare_v10_package_layout'
DEFAULT_DOMAIN=None  # Only root may select the actual final volume producer/domain.
TASK_PATTERN=r'/root/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*'
EXPECTED_UNITS=136;EXPECTED_PARAGRAPHS=8010;EXPECTED_TITLES=136
ACTUAL_PRODUCER='/root/resume_1307_1314_drafts'
DOMAIN='data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest-r2.json'
R1_MANIFEST='data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest.json'
R1_SHA256='A49295D30904DEB3A31EF13DF38403600114101ABB314F6EEBDB70212C993206'
R1_BYTES=1279667
R1_PREPARED_AT_UTC='2026-11-01T06:20:05.299889+00:00'
R1_SUBJECT='BF0C82348FEE9ED45BF1585C8CFC7B2977234EB5E085E9D723D59931160B22CA'
R2_ALLOWED_FIELDS=frozenset(('prepared_by','mechanical_preparer_task_id','technical_tool_author_task_id','proposed_domain_path'))
# Concrete new findings are still with their original chapter authors. Do not
# freeze a complete-looking population before these exact current edges exist.
FINAL_LOCAL_BINDINGS = [{'path': 'data/editorial/m5/local-20261031/v10-1500-1507/local-issues/producer/1505-1506-nether-beast-spelling-successor.md',
  'bytes': 10118,
  'sha256': 'FDACECE24D69994291FE5134E73FE6E89E4EA02CF64168F9195097908E4C4EB2'},
 {'path': 'data/editorial/m5/local-20261031/v10-1500-1507/technical/1505-1506-nether-beast-exact-spans.json',
  'bytes': 8410,
  'sha256': '2D52D5E05B8DE07F4050BF6C5539DC3D3AA6D3E955481F514EC66148CFCF683C'},
 {'path': 'data/editorial/m5/local-20261031/v10-1500-1507/technical/1505-1506-nether-beast-qa.json',
  'bytes': 864,
  'sha256': '2AA3E46771221EA8F93979F80D56DEF75081C2A25B857A4428B5DAF25A72463A'},
 {'path': 'data/editorial/m5/local-20261031/v10-1508-1515/production-current-forms-02.md',
  'bytes': 4989,
  'sha256': '1FD903BB8335173B68732F0555D70D9AC064B2E1696A56FD45156FEB08D6D068'},
 {'path': 'data/editorial/m5/local-20261031/v10-1508-1515/current-forms-02/correction.jsonl',
  'bytes': 1037,
  'sha256': '3D3176A2BE702741661742D7149841258237F7F98D900478409A784F171412BA'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1523-nether-beast-spelling-successor.json',
  'bytes': 18480,
  'sha256': '84588DB4B96572EE72AC2262F4D7E6C5D54F9C661C7089463047AA8FE75D7F0C'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/producer-scoped-qa-1523-nether-beast-successor.json',
  'bytes': 2053,
  'sha256': '69E6B9A7472B37AF4EE8775355557972791F7B25B8D0E795B4EC714CB218B2C3'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1516-cloud-sea-successor.json',
  'bytes': 8964,
  'sha256': '15C4730A46219531F505A6A0A9F25B7605FF203F9BAFCCB23F7ACC1036AB91EE'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/producer-scoped-qa-1516-cloud-sea-successor.json',
  'bytes': 1919,
  'sha256': 'B4E0542D11223EFAA813B1610F40108A0DCCF3FDCF3CAA47E1C36152D5A0C114'},
 {'path': 'data/editorial/m5/local-20261031/v10-1548-1555/local-issues/producer/1548-black-tortoise-successor.json',
  'bytes': 13618,
  'sha256': '30D32EF82690993542EA21EDDF00743936DBD57E6182A5A93DFF5E8232FF62D3'},
 {'path': 'data/editorial/m5/local-20261031/v10-1548-1555/producer-scoped-qa-1548-black-tortoise-successor.json',
  'bytes': 1927,
  'sha256': '6D6E7A2681E4F95C696C9EE154301AD42C2FD0E287C12F706CEE07A9BC6B1601'},
 {'path': 'data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1569-planet-name-successor.md',
  'bytes': 10094,
  'sha256': '1BC71E853697389EEF96797556A1B525311B333120511028EF3E0BDAC7F53892'},
 {'path': 'data/editorial/m5/local-20261031/v10-1564-1571/technical/1569-planet-exact-spans.json',
  'bytes': 16173,
  'sha256': '888E6F20AEB4A7DC4455D117B2AE96D009F7A16E9F8CD1BEBF3DAEAF086A85C8'},
 {'path': 'data/editorial/m5/local-20261031/v10-1564-1571/technical/1569-planet-candidate-qa.json',
  'bytes': 546,
  'sha256': 'DC1625EDC438E68CC8E426A4AF9273644CE72C60879ADF1076690F944E4A4C4D'},
 {'path': 'data/editorial/m5/local-20261031/v10-1572-1579/local-issues/producer/1572-1579-spelling-successors.json',
  'bytes': 18564,
  'sha256': '572D791621D1D7A3290E933A2D60B05C42ED99A31CDB001D5ABDAFE8FAD2DF28'},
 {'path': 'data/editorial/m5/local-20261031/v10-1572-1579/producer-scoped-qa-1572-1579-spelling-successors.json',
  'bytes': 4358,
  'sha256': '4B0C7560D7ED9DA71F2C1ED36C58E56E7D6C1C864DD61C28EDDFD82D88A88CAF'},
 {'path': 'data/editorial/m5/local-20261031/v10-1596-1603/local-issues/producer/1598-shichen-successor.json',
  'bytes': 13763,
  'sha256': '1A9448043082D954371BC8A20F4F33703E26C678623AD5F237AD2E95F6D1A198'},
 {'path': 'data/editorial/m5/local-20261031/v10-1596-1603/producer-scoped-qa-1598-shichen-successor.json',
  'bytes': 2632,
  'sha256': 'AF821E48CC865D55249E882FF24F1648160C8A82C5ABA5F8E8022720CB9127D2'},
 {'path': 'data/editorial/m5/local-20261031/v10-1524-1531/local-issues/producer/1529-1531-source-title-citation-clarification.md',
  'bytes': 3857,
  'sha256': 'C8534EF9B9972D291283D7112180C22C3708A40C15EEC5441F502810F6165BBC'}]
FINAL_CANONICAL_BINDINGS = [{'path': 'data/editorial/m5/local-20261031/v10-1500-1507/production-notes.md',
  'bytes': 99473,
  'sha256': '12ECFF24A1E341057109EFA20521FBBBF39EE37628F7B16AFC79EC82E805F8E6'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/production-notes.md',
  'bytes': 88650,
  'sha256': '8A243D3D4381D077D593890ACE6077DEB532C30850DD6075C328E54B1D327F7E'},
 {'path': 'data/editorial/m5/local-20261031/v10-1548-1555/production-notes.md',
  'bytes': 98102,
  'sha256': '006819F43A1C3A7165DB33F47F23E5DD051FE7966A2BD20ADF5CC22538BDD1AF'},
 {'path': 'data/editorial/m5/local-20261031/v10-1564-1571/production-notes.md',
  'bytes': 157261,
  'sha256': '6EAA517AC00696673652BDE1A4CC5D774B2F8CD1491D69DA73BCF8CE68C4A2AE'},
 {'path': 'data/editorial/m5/local-20261031/v10-1572-1579/production-notes.md',
  'bytes': 84347,
  'sha256': '5D9237E41112B31C341B6041F115743A35ED69515F796B3C13E32F2A7ED60A34'},
 {'path': 'data/editorial/m5/local-20261031/v10-1596-1603/production-notes.md',
  'bytes': 108139,
  'sha256': '183BC3E782A5EA84B68EE96822551E6F3470354261D9772CFD27E167B2634A36'}]
FINAL_NOTES_PREFIXES = [{'path': 'data/editorial/m5/local-20261031/v10-1500-1507/production-notes.md',
  'bytes': 96460,
  'sha256': '2912B913D6D7B0E4F55F67584D695DFB3A6E1581D2C9231B4D101144674291A9'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/production-notes.md',
  'bytes': 78765,
  'sha256': 'D096D630DE54D0F5462B8E2056304B176EDAFAB589D7C09B339E2C950E638116'},
 {'path': 'data/editorial/m5/local-20261031/v10-1548-1555/production-notes.md',
  'bytes': 91778,
  'sha256': 'FB69BF277A5C88B85E9ED1CA2037D0D9270BFB19DC1CA37B0BB87428D2B19E10'},
 {'path': 'data/editorial/m5/local-20261031/v10-1564-1571/production-notes.md',
  'bytes': 154293,
  'sha256': '69B9C03CC8A7C42AC23DC15239870CC27E8F0C6A22498E66408ED49695CBEA71'},
 {'path': 'data/editorial/m5/local-20261031/v10-1572-1579/production-notes.md',
  'bytes': 78269,
  'sha256': '9C8EB44F8568083AD173942D6EEB4525B4864354BE6C3133AA4E171045632E87'},
 {'path': 'data/editorial/m5/local-20261031/v10-1596-1603/production-notes.md',
  'bytes': 101748,
  'sha256': '3C5CA0E9FF874CBC5F00D92A73798476803FBC0853CB15F234A722071B4EB7D3'},
 {'path': 'data/editorial/m5/local-20261031/v10-1516-1523/production-notes.md',
  'bytes': 84153,
  'sha256': 'A6815BEE86AA35D49F0A10A1959F183315575044B32A9ADD19B6EE77E7AA3B60'}]
FINAL_NAMED_ROOT_INPUTS = [{'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022.producer.reading.json',
  'bytes': 240478,
  'sha256': '92A87563ADF92B4A0600B480D780B8EC95A7A82904797683EACBA09166AB6CFA'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022-counter/counter-review.json',
  'bytes': 93187,
  'sha256': 'B3A7FFB171DF74CD1463E5AA26AC5072F4BC0B59396096AE2E93DF5ABC387FC8'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022-adjudication/adjudication.json',
  'bytes': 258349,
  'sha256': '08F7F6E7EA0B4FA00451AD6FDBAD33327E58A9F2DCD24119BE523A776787E8BA'},
 {'path': 'data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md',
  'bytes': 114646,
  'sha256': 'B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE'},
 {'path': 'data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md',
  'bytes': 22621,
  'sha256': '4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022.producer.reading.json',
  'bytes': 1947311,
  'sha256': '5B4B5D773860E527B2348423C178DB64E519071D25EBA6F76B37E3E8CD8CFF06'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022-counter/counter-review.json',
  'bytes': 31097,
  'sha256': '075E52C8D4C69802E9A17C3A20EE564223F5D7FB514A665C2436A9B1402B6087'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022-adjudication/adjudication.json',
  'bytes': 78387,
  'sha256': '3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md',
  'bytes': 42619,
  'sha256': '51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/producer-inherited.md',
  'bytes': 122921,
  'sha256': '0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md',
  'bytes': 6654,
  'sha256': '0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013/conditional-forms-and-local-limits.jsonl',
  'bytes': 0,
  'sha256': 'E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855'},
 {'path': 'data/editorial/m5/local-20261031/v10-1540-1547/local-issues/producer/1542-1544-four-symbols-P.md',
  'bytes': 16521,
  'sha256': '91E2894497A1FFE61B97CDC3A0FFAB3A272C24DFD007F40EE37B161C8A32D335'},
 {'path': 'data/editorial/m5/local-20261031/v10-1540-1547/local-issues/counter-review/1542-1544-four-symbols-C.md',
  'bytes': 16630,
  'sha256': '2D5E129878A70444440F4AA2EE1238E745F9566F4D60D6DB80454F07D0143001'},
 {'path': 'data/editorial/m5/local-20261031/v10-1540-1547/local-issues/adjudication/1542-1544-four-symbols-P2-A.md',
  'bytes': 23737,
  'sha256': 'EC2FAEF1B1C4E608C249E4B7F31D0281B3D60DB2E042D4626272ACF84978D4E2'},
 {'path': 'data/editorial/m5/local-20261031/v10-1540-1547/production-notes.md',
  'bytes': 99455,
  'sha256': '7404C8D2DCDE549C2E677DEA31FFC7B85F4EDD87B5D1027FA60ED7772423CB51'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.cultural-20261022.producer.json',
  'bytes': 606711,
  'sha256': '3379C1C3F4013FFBB4216F15731018200F7FB9C9D6988F051D33559843B2625B'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.cultural-20261022-counter/counter-review.json',
  'bytes': 9442,
  'sha256': '16CF6D566DDFF55D9E6BEAB1B562CB50378CBA9DB4D9761C4B73A98DA2D27D53'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.cultural-20261022-adjudication/adjudication.json',
  'bytes': 18106,
  'sha256': '2BB806B41EF8574183924C3AD7A47E0E3C4FFD25B6EE949EB1369694750248D0'},
 {'path': 'data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md',
  'bytes': 5712,
  'sha256': 'EBDE8B591C8C3389D6E35003532A67C6E5880C37B0329E7B279A579CE4CEF885'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-m2-20261015/complete-package-condition-carriers.jsonl',
  'bytes': 998720,
  'sha256': 'F201626BAD551F07CD935015E04F5E37D1BCAAE1163A9FC858C8055BBE984C81'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022.producer.reading.json',
  'bytes': 1659486,
  'sha256': 'BE1F82187D184280A685CB1043C979A839CD8EE9A74D4774943546A29EEF4511'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022-adjudication/adjudication.json',
  'bytes': 147054,
  'sha256': 'EDA46B39BBF684565392E57376C1EE9CBFAB107E56A5C342B3B4949DB72D206C'},
 {'path': 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-producer.md',
  'bytes': 33245,
  'sha256': '16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9'},
 {'path': 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-item-index.tsv',
  'bytes': 267502,
  'sha256': 'C0FE404AF887B498C69B32543EEB2C51A53573EC4A3910496240C6EC5364C280'},
 {'path': 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md',
  'bytes': 13044,
  'sha256': '0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/producer.md',
  'bytes': 48814,
  'sha256': '255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-final.md',
  'bytes': 15082,
  'sha256': 'F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/item-review.md',
  'bytes': 18507,
  'sha256': '2E89571B087B709F6C7D985E1411031CD2911DAA973B5EAE32DEB429BF0057BA'},
 {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/counter-review.md',
  'bytes': 11809,
  'sha256': '22856D944FEF458D0A556DECB885F96486E06B5E94A029DE3AE1321655D7FE1A'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json',
  'bytes': 272961,
  'sha256': 'C8F7D232A69BEBBAAEEB4FDFC2072E744BAB5ABA860C585DC509BA3A45A696D4'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022-counter/counter-review.json',
  'bytes': 123083,
  'sha256': '6CA67EBC9D670DCCDD7CB3A8A11109795530CE91A52836616FAEEAA2465BDBF1'},
 {'path': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022-adjudication/adjudication.json',
  'bytes': 305580,
  'sha256': 'CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10'},
 {'path': 'data/editorial/m5/local-20261031/v10-1524-1531/production-notes.md',
  'bytes': 89591,
  'sha256': 'B79643EEF9B5E9DAE7990E479ED9F6B84045B1FFDC010F55A42FB9F0AC9A0962'}]
FINAL_PROTECTED_UNCHANGED = [{'path': 'translation/en/units/SU-001529.json',
  'bytes': 17114,
  'sha256': '42A04F96F30E6A53BC13D48368A1F8334F0DA9EE4085F6DDB7C8E3FE627E5935'},
 {'path': 'translation/en/units/SU-001531.json',
  'bytes': 18016,
  'sha256': '09F0E5DC347A0A8311CB2DA96E027BF204C63D8DCCA98FBBB7E9118EFCD8F1C5'},
 {'path': 'data/editorial/m5/local-20261031/v10-1508-1515/production-SU-001510.md',
  'bytes': 17323,
  'sha256': '9C5CD70CC3C15439E1901C9D4E788DDAF6A99B194FE9C87498058A437DC25F39'}]
FINAL_REVISION_RECIPES = [{'source_unit_id': 'SU-001505',
  'producer_task_id': '/root/resume_1331_1338_drafts',
  'old': {'bytes': 19542, 'sha256': 'B5A36BA91F97958AA93FA15462E28A0485071C6B2E07DD083D28A02980D97EFA'},
  'new': {'bytes': 19544, 'sha256': '136B33CF154FCFE46F7A2CE06D22F79D29F191395AAE2158C802B85F4D4E0987'},
  'changed_fields': [{'field': 'segments[0].en',
                      'old': 'Meanwhile, the netherbeast stood with all its fur bristling, roaring furiously '
                             'at the cultivators ahead as though it could hardly wait to charge them.',
                      'new': 'Meanwhile, the nether beast stood with all its fur bristling, roaring furiously '
                             'at the cultivators ahead as though it could hardly wait to charge them.'},
                     {'field': 'segments[53].en',
                      'old': 'Just then, the frightened, aggrieved netherbeast came rushing back to his side. '
                             'Its eyes brimmed with grievance, as though reproaching him for leaving so '
                             "abruptly and giving it a fright it still hadn't recovered from.",
                      'new': 'Just then, the frightened, aggrieved nether beast came rushing back to his side. '
                             'Its eyes brimmed with grievance, as though reproaching him for leaving so '
                             "abruptly and giving it a fright it still hadn't recovered from."}],
  'raw_spans': [{'old_offset': 391, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 16511, 'old': 'netherbeast', 'new': 'nether beast'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1500-1507/technical/1505-1506-nether-beast-exact-spans.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1500-1507/local-issues/producer/1505-1506-nether-beast-spelling-successor.md',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1500-1507/technical/1505-1506-nether-beast-qa.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001506',
  'producer_task_id': '/root/resume_1331_1338_drafts',
  'old': {'bytes': 23318, 'sha256': '83A5E5A1411C47B4C8B62158D94FE9060BB861062A31F43F251ECE138D821D9F'},
  'new': {'bytes': 23320, 'sha256': '9F855510A56A602F0CF590ADF16862F80C27976DBE929BC572F57663BE4DE33F'},
  'changed_fields': [{'field': 'segments[15].en',
                      'old': '“This netherbeast is somewhat different from what I remember. It swallowed that '
                             "golden storm. I hope you'll watch it closely. The golden bell was clearly sent "
                             'by the Ancient Immortal Domain in preparation for this war, yet Shuidaozi ruined '
                             'it!”',
                      'new': '“This nether beast is somewhat different from what I remember. It swallowed that '
                             "golden storm. I hope you'll watch it closely. The golden bell was clearly sent "
                             'by the Ancient Immortal Domain in preparation for this war, yet Shuidaozi ruined '
                             'it!”'},
                     {'field': 'segments[19].en',
                      'old': 'Wang Lin clasped his hands to them all. He looked up at Mu Bingmei, meditating '
                             'with closed eyes within the illusory sky, then looked away. He put away the '
                             'netherbeast, Lingdong, and Zhou Jin, took his leave, and departed.',
                      'new': 'Wang Lin clasped his hands to them all. He looked up at Mu Bingmei, meditating '
                             'with closed eyes within the illusory sky, then looked away. He put away the '
                             'nether beast, Lingdong, and Zhou Jin, took his leave, and departed.'}],
  'raw_spans': [{'old_offset': 5263, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 6806, 'old': 'netherbeast', 'new': 'nether beast'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1500-1507/technical/1505-1506-nether-beast-exact-spans.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1500-1507/local-issues/producer/1505-1506-nether-beast-spelling-successor.md',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1500-1507/technical/1505-1506-nether-beast-qa.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001510',
  'producer_task_id': '/root/resume_1315_1322_drafts',
  'old': {'bytes': 19616, 'sha256': '83BDDDD34824735509E66C1C5982268F00F02130AB40108407C5C37C1E84A0FE'},
  'new': {'bytes': 19611, 'sha256': '8FE760500A45AC210A1C57ACEFFAB1A446CEFBB65F1683EB4E59A18191CA28CF'},
  'changed_fields': [{'field': 'segments[8].en',
                      'old': "Clad in red, Hongshanzi wore an exceedingly grave expression. Shuidaozi's golden "
                             'storm had brought an unforeseen turn to the war. Though the Netherworld Beast '
                             'had ultimately swallowed it, Hongshanzi had long since prepared himself to fight '
                             'to the death!',
                      'new': "Clad in red, Hongshanzi wore an exceedingly grave expression. Shuidaozi's golden "
                             'storm had brought an unforeseen turn to the war. Though the nether beast had '
                             'ultimately swallowed it, Hongshanzi had long since prepared himself to fight to '
                             'the death!'}],
  'raw_spans': [{'old_offset': 2855,
                 'old': "Clad in red, Hongshanzi wore an exceedingly grave expression. Shuidaozi's golden "
                        'storm had brought an unforeseen turn to the war. Though the Netherworld Beast had '
                        'ultimately swallowed it, Hongshanzi had long since prepared himself to fight to the '
                        'death!',
                 'new': "Clad in red, Hongshanzi wore an exceedingly grave expression. Shuidaozi's golden "
                        'storm had brought an unforeseen turn to the war. Though the nether beast had '
                        'ultimately swallowed it, Hongshanzi had long since prepared himself to fight to the '
                        'death!'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1508-1515/current-forms-02/correction.jsonl',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1508-1515/production-current-forms-02.md',
  'qa_path': None,
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001516',
  'producer_task_id': '/root/resume_1323_1330_drafts',
  'old': {'bytes': 18828, 'sha256': '5ABD8475D1070E7CBFF8C449DE81A99273C13E2FF78EEA84DD60FF5D9591F92A'},
  'new': {'bytes': 18824, 'sha256': '805516012C8746A35EAB67A8E10B9B63966D782D39C1CCFCD637FDF7B0B04985'},
  'changed_fields': [{'field': 'segments[8].en',
                      'old': 'Amid the grievous losses the Sea of Clouds cultivators had suffered, this was '
                             'life blazing at its most brilliant.',
                      'new': 'Amid the grievous losses the Cloud Sea cultivators had suffered, this was life '
                             'blazing at its most brilliant.'}],
  'raw_spans': [{'old_offset': 3343, 'old': 'Sea of Clouds', 'new': 'Cloud Sea'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1516-cloud-sea-successor.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1516-cloud-sea-successor.json',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1516-1523/producer-scoped-qa-1516-cloud-sea-successor.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001523',
  'producer_task_id': '/root/resume_1323_1330_drafts',
  'old': {'bytes': 18818, 'sha256': '9EAFCEEC05135E348A8B2BDE8ED3864EA893FA4A51ABC1604F395538A409F6F7'},
  'new': {'bytes': 18825, 'sha256': '66DFF67BF44CD990F9FED5E8DCAD6545CBA170E5405F556FD9B007EA61DEB57B'},
  'changed_fields': [{'field': 'chapter_title_en',
                      'old': 'The Netherbeast Awakens',
                      'new': 'The Nether Beast Awakens'},
                     {'field': 'segments[37].en',
                      'old': 'But at that moment, the netherbeast, which had slept ever since swallowing the '
                             'golden storm, felt the same pain strike its sleeping mind through its life-bond '
                             'with Wang Lin. Under that agony, it suddenly awoke!',
                      'new': 'But at that moment, the nether beast, which had slept ever since swallowing the '
                             'golden storm, felt the same pain strike its sleeping mind through its life-bond '
                             'with Wang Lin. Under that agony, it suddenly awoke!'},
                     {'field': 'segments[38].en',
                      'old': 'The instant it woke, a dark light flew from Wang Lin’s body. At first it was '
                             'small, but in the blink of an eye it expanded without limit. The netherbeast’s '
                             'enormous body appeared amid the chaotic, collapsing stars!',
                      'new': 'The instant it woke, a dark light flew from Wang Lin’s body. At first it was '
                             'small, but in the blink of an eye it expanded without limit. The nether beast’s '
                             'enormous body appeared amid the chaotic, collapsing stars!'},
                     {'field': 'segments[39].en',
                      'old': 'In the terrible pain flooding its mind, the netherbeast seemed to forget its '
                             'fear. It gave a low, heaven-shaking roar and threw its closed mouth wide open. '
                             'Not to swallow—but to release a torrent of golden light with its roar!',
                      'new': 'In the terrible pain flooding its mind, the nether beast seemed to forget its '
                             'fear. It gave a low, heaven-shaking roar and threw its closed mouth wide open. '
                             'Not to swallow—but to release a torrent of golden light with its roar!'},
                     {'field': 'segments[41].en',
                      'old': 'It spat out the storm it had swallowed but not yet had time to digest. From '
                             'afar, nothing could be seen in this region of space but rapidly spreading gold. '
                             'As the netherbeast kept spewing, the entire golden storm roared forth, rushing '
                             'straight toward the Great Realm-Sealing Formation!',
                      'new': 'It spat out the storm it had swallowed but not yet had time to digest. From '
                             'afar, nothing could be seen in this region of space but rapidly spreading gold. '
                             'As the nether beast kept spewing, the entire golden storm roared forth, rushing '
                             'straight toward the Great Realm-Sealing Formation!'},
                     {'field': 'segments[42].en',
                      'old': 'The storm was powerful enough to destroy a star domain. Few could withstand it. '
                             'Outside the sealing formation, even the Ruling Venerable’s expression changed '
                             'drastically at the sight. When he saw the netherbeast, his eyes bulged with '
                             'excitement and horror!',
                      'new': 'The storm was powerful enough to destroy a star domain. Few could withstand it. '
                             'Outside the sealing formation, even the Ruling Venerable’s expression changed '
                             'drastically at the sight. When he saw the nether beast, his eyes bulged with '
                             'excitement and horror!'},
                     {'field': 'segments[53].en',
                      'old': 'After spitting out the golden storm, the netherbeast opened its mouth just as '
                             'the destructive shock swept toward it. It swallowed Wang Lin and the bow '
                             'together, then dissolved, shrank to a mustard seed, and vanished.',
                      'new': 'After spitting out the golden storm, the nether beast opened its mouth just as '
                             'the destructive shock swept toward it. It swallowed Wang Lin and the bow '
                             'together, then dissolved, shrank to a mustard seed, and vanished.'}],
  'raw_spans': [{'old_offset': 202, 'old': 'Netherbeast', 'new': 'Nether Beast'},
                {'old_offset': 12411, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 12882, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 13141, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 13787, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 14252, 'old': 'netherbeast', 'new': 'nether beast'},
                {'old_offset': 17897, 'old': 'netherbeast', 'new': 'nether beast'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1523-nether-beast-spelling-successor.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1523-nether-beast-spelling-successor.json',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1516-1523/producer-scoped-qa-1523-nether-beast-successor.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001548',
  'producer_task_id': '/root/resume_1323_1330_drafts',
  'old': {'bytes': 18192, 'sha256': '3389DB2B4A97B647F1644E996A45BACA538BE7DE1A00EA3BADF03B568C749017'},
  'new': {'bytes': 18196, 'sha256': 'D18E757B0F4480296B538FFC34DB76D06D75A7413C5E4187985E9EDCDB06EC33'},
  'changed_fields': [{'field': 'segments[5].en',
                      'old': 'The peak bearing Qingshui floated in midair, separate from the seven-colored '
                             'forefinger. As his soul was freed from the Dark Warrior, the finger had slowly '
                             'faded from the Seven-Hued Realm.',
                      'new': 'The peak bearing Qingshui floated in midair, separate from the seven-colored '
                             'forefinger. As his soul was freed from the Black Tortoise, the finger had slowly '
                             'faded from the Seven-Hued Realm.'},
                     {'field': 'segments[24].en',
                      'old': "When the petrified Dark Warrior's back had broken and a hundred thousand spikes "
                             "had pierced him, Wang Lin had used the Light-Form Shield and Ancient God's "
                             'Protection. It had all been hidden amid the sky-filling spikes, invisible to '
                             'anyone outside.',
                      'new': "When the petrified Black Tortoise's back had broken and a hundred thousand "
                             'spikes had pierced him, Wang Lin had used the Light-Form Shield and Ancient '
                             "God's Protection. It had all been hidden amid the sky-filling spikes, invisible "
                             'to anyone outside.'}],
  'raw_spans': [{'old_offset': 1953, 'old': 'Dark Warrior', 'new': 'Black Tortoise'},
                {'old_offset': 8455, 'old': 'Dark Warrior', 'new': 'Black Tortoise'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1548-1555/local-issues/producer/1548-black-tortoise-successor.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1548-1555/local-issues/producer/1548-black-tortoise-successor.json',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1548-1555/producer-scoped-qa-1548-black-tortoise-successor.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001569',
  'producer_task_id': '/root/resume_1331_1338_drafts',
  'old': {'bytes': 20571, 'sha256': 'BA2F7F5062F4CEE7A65CE200A097860CAC81298D9C71C497F2698363AC930956'},
  'new': {'bytes': 20751, 'sha256': '0F7B98735D36EACF18B6845845F66F728783007DA32149CE76AB3061474F246E'},
  'changed_fields': [{'field': 'segments[0].en',
                      'old': 'Beyond Suzaku, space was no longer darkness pricked with brilliant stars. Blue '
                             'light suffused it, turning it wholly blue!',
                      'new': 'Beyond Vermilion Bird Planet, space was no longer darkness pricked with '
                             'brilliant stars. Blue light suffused it, turning it wholly blue!'},
                     {'field': 'segments[2].en',
                      'old': 'Or rather, a sky had appeared beyond Suzaku!',
                      'new': 'Or rather, a sky had appeared beyond Vermilion Bird Planet!'},
                     {'field': 'segments[3].en',
                      'old': 'It should have been impossible, yet it had suddenly become real. Where was the '
                             'starfield beyond Suzaku now? An astonishing Dao art seemed to have enveloped the '
                             'entire planet, dragging it out of the Inner Realm and into a world of '
                             'unimaginable vastness!',
                      'new': 'It should have been impossible, yet it had suddenly become real. Where was the '
                             'starfield beyond Vermilion Bird Planet now? An astonishing Dao art seemed to '
                             'have enveloped the entire planet, dragging it out of the Inner Realm and into a '
                             'world of unimaginable vastness!'},
                     {'field': 'segments[5].en',
                      'old': 'Within this blue world lay nothingness, save for a single cultivation planet '
                             'between heaven and earth. That planet was Suzaku.',
                      'new': 'Within this blue world lay nothingness, save for a single cultivation planet '
                             'between heaven and earth. That planet was Vermilion Bird Planet.'},
                     {'field': 'segments[6].en',
                      'old': "Wang Lin's expression changed abruptly. An icy light blazed in his eyes. The "
                             'instant his spiritual consciousness swept across Suzaku, his face darkened '
                             'further. At that moment, his spiritual consciousness could find not a single '
                             'living thing on the planet!',
                      'new': "Wang Lin's expression changed abruptly. An icy light blazed in his eyes. The "
                             'instant his spiritual consciousness swept across Vermilion Bird Planet, his face '
                             'darkened further. At that moment, his spiritual consciousness could find not a '
                             'single living thing on the planet!'},
                     {'field': 'segments[7].en',
                      'old': 'Not only cultivators and mortals, but even plants and beasts had vanished '
                             'utterly, as though they had evaporated. It seemed that Wang Lin alone remained '
                             'on all of Suzaku!',
                      'new': 'Not only cultivators and mortals, but even plants and beasts had vanished '
                             'utterly, as though they had evaporated. It seemed that Wang Lin alone remained '
                             'on all of Vermilion Bird Planet!'},
                     {'field': 'segments[8].en',
                      'old': 'The living things on Suzaku had not died. Nor had they disappeared. It was Wang '
                             'Lin who had disappeared!',
                      'new': 'The living things on Vermilion Bird Planet had not died. Nor had they '
                             'disappeared. It was Wang Lin who had disappeared!'},
                     {'field': 'segments[9].en',
                      'old': 'Suzaku remained where it was, in the starfield of the Inner Realm. Its countless '
                             'living creatures went about their everyday affairs. Zhou Wutai still sat on the '
                             'vermilion bird statue, drinking in silence. The many cultivators were still '
                             "caught up in their excitement at the Venerable's return.",
                      'new': 'Vermilion Bird Planet remained where it was, in the starfield of the Inner '
                             'Realm. Its countless living creatures went about their everyday affairs. Zhou '
                             'Wutai still sat on the vermilion bird statue, drinking in silence. The many '
                             "cultivators were still caught up in their excitement at the Venerable's return."},
                     {'field': 'segments[11].en',
                      'old': 'It was as though a mirror had reflected Suzaku, dividing it into two. One '
                             'remained in the Inner Realm, whole and unchanged. The other held no living '
                             'creatures. In its deathly stillness, only Wang Lin remained, within that immense '
                             'world.',
                      'new': 'It was as though a mirror had reflected Vermilion Bird Planet, dividing it into '
                             'two. One remained in the Inner Realm, whole and unchanged. The other held no '
                             'living creatures. In its deathly stillness, only Wang Lin remained, within that '
                             'immense world.'},
                     {'field': 'segments[14].en',
                      'old': 'Such a Dao art could rival the workings of creation! His face grim, Wang Lin '
                             'stepped forward into the rolling clouds, pierced them like a sharp sword, and '
                             'emerged from this divided-off Suzaku!',
                      'new': 'Such a Dao art could rival the workings of creation! His face grim, Wang Lin '
                             'stepped forward into the rolling clouds, pierced them like a sharp sword, and '
                             'emerged from this divided-off Vermilion Bird Planet!'},
                     {'field': 'segments[15].en',
                      'old': 'As he emerged, the boundless blue radiance surged up blindingly from the world '
                             'outside Suzaku, as though it could penetrate all emptiness.',
                      'new': 'As he emerged, the boundless blue radiance surged up blindingly from the world '
                             'outside Vermilion Bird Planet, as though it could penetrate all emptiness.'},
                     {'field': 'segments[16].en',
                      'old': 'He stood within that world, with the deathly silent Suzaku behind him. Before '
                             'him stretched a vastness whose limits neither his eyes nor his spiritual '
                             'consciousness could reach. It seemed truly boundless!',
                      'new': 'He stood within that world, with the deathly silent Vermilion Bird Planet behind '
                             'him. Before him stretched a vastness whose limits neither his eyes nor his '
                             'spiritual consciousness could reach. It seemed truly boundless!'}],
  'raw_spans': [{'old_offset': 407, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 865, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 1109, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 1727, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 2001, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 2435, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 2604, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 2828, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 3600, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 4601, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 4836, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'},
                {'old_offset': 5080, 'old': 'Suzaku', 'new': 'Vermilion Bird Planet'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1564-1571/technical/1569-planet-exact-spans.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1569-planet-name-successor.md',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1564-1571/technical/1569-planet-candidate-qa.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001572',
  'producer_task_id': '/root/resume_1323_1330_drafts',
  'old': {'bytes': 19417, 'sha256': 'AD5C3980E8AF6C65A3AE55345E379976DB84B9F8D496A61436ED8E0D721D06A0'},
  'new': {'bytes': 19418, 'sha256': 'A26A592B6A58CE00914F17AEE533B9BCE8E0A639E0300634877E1BE01D512075'},
  'changed_fields': [{'field': 'segments[10].en',
                      'old': 'He had tried the teleportation jade slip the mysterious woman had given him, '
                             'hoping to reach the rift in the Cloud Sea, but it had no effect here. He had '
                             'tried to summon the netherbeast. That too had failed. A power he could not break '
                             'pervaded this sealed place, cutting off even his connection to the beast.',
                      'new': 'He had tried the teleportation jade slip the mysterious woman had given him, '
                             'hoping to reach the rift in the Cloud Sea, but it had no effect here. He had '
                             'tried to summon the nether beast. That too had failed. A power he could not '
                             'break pervaded this sealed place, cutting off even his connection to the '
                             'beast.'}],
  'raw_spans': [{'old_offset': 3702, 'old': '', 'new': ' '}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1572-1579/local-issues/producer/1572-1579-spelling-successors.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1572-1579/local-issues/producer/1572-1579-spelling-successors.json',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1572-1579/producer-scoped-qa-1572-1579-spelling-successors.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001579',
  'producer_task_id': '/root/resume_1323_1330_drafts',
  'old': {'bytes': 14578, 'sha256': 'B2C27FE3DA89AF79F9EBF5373CA68E7FB98F28D43253AF6B0182322098CC69C8'},
  'new': {'bytes': 14578, 'sha256': '2457955A1B3A211ADCC43870FC141E994021F2A118B4A0D1D914C7AE16303E44'},
  'changed_fields': [{'field': 'segments[35].en',
                      'old': 'Three Dao Fruits flew out. He drew them toward him, and they shrank into three '
                             'streaks of light, carrying a vast, unimaginable welter of disparate Dao intents '
                             'into his mouth.',
                      'new': 'Three Dao Fruits flew out. He drew them toward him, and they shrank into three '
                             'streaks of light, carrying a vast, unimaginable welter of disparate Dao-intents '
                             'into his mouth.'}],
  'raw_spans': [{'old_offset': 11442, 'old': ' ', 'new': '-'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1572-1579/local-issues/producer/1572-1579-spelling-successors.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1572-1579/local-issues/producer/1572-1579-spelling-successors.json',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1572-1579/producer-scoped-qa-1572-1579-spelling-successors.json',
  'net_new_source_paragraphs': 0},
 {'source_unit_id': 'SU-001598',
  'producer_task_id': '/root/resume_1323_1330_drafts',
  'old': {'bytes': 18586, 'sha256': 'D439DB1E687715F0E5E52B55BAC5960154F0F4F139BAA83B54AACA5B10A38C28'},
  'new': {'bytes': 18586, 'sha256': 'C974918532B87B083407894ABF50853F00591292C52E1E53565D04B9011C3490'},
  'changed_fields': [{'field': 'segments[0].en',
                      'old': 'Two hours later, the illusory scene slowly faded before the people on the '
                             "merchant ship, faded from Wang Lin's eyes. The mortal sailors fell silent, each "
                             'still shaken.',
                      'new': 'A shichen later, the illusory scene slowly faded before the people on the '
                             "merchant ship, faded from Wang Lin's eyes. The mortal sailors fell silent, each "
                             'still shaken.'}],
  'raw_spans': [{'old_offset': 367, 'old': 'Two hours', 'new': 'A shichen'}],
  'proof_path': 'data/editorial/m5/local-20261031/v10-1596-1603/local-issues/producer/1598-shichen-successor.json',
  'explanation_path': 'data/editorial/m5/local-20261031/v10-1596-1603/local-issues/producer/1598-shichen-successor.json',
  'qa_path': 'data/editorial/m5/local-20261031/v10-1596-1603/producer-scoped-qa-1598-shichen-successor.json',
  'net_new_source_paragraphs': 0}]
# Root identified necessary1470 note/1471 wording successors after the current
# snapshot. Until their exact retained direct interfaces are supplied, final
# preparation must not silently freeze the older complete-looking population.
CURRENT_REQUIRED_SUCCESSOR_BINDINGS=(
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/production-notes.md','bytes':65433,'sha256':'6AD9CDBD96567EF75D86E2B4F33434EDB0A7684E51F87464E095448C525E636F'},
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/local-issues/producer/1470-note-identity-clarification.json','bytes':5278,'sha256':'ABFD8545A1064754E0D4972BAF8BB86729E77C2E332D9EA180F67DDD7077FD10'},
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/local-issues/producer/1471-glimpsing-successor.json','bytes':8946,'sha256':'0779F7E71D0E7CBC190B95340099401D48ACA7C107789BE8E66CFA41EF38DB04'},
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/producer-scoped-qa-1471-glimpsing-successor.json','bytes':2135,'sha256':'9247A9900083D64A5F10845DFEB2AB06A7ADCD9C906DFC6C7E481C7624FC7C15'},
)
# Exact observed allocation/author contract; no history or alias discovery.
def batch_for_unit(uid):
 require(uid in IDS,'Unit outside exact V10 scope '+str(uid))
 lo=1468+((int(uid[3:])-1468)//8)*8
 return lo,lo+7

def expected_author(uid):
 lo,_=batch_for_unit(uid)
 if lo in (1476,1508,1532,1556,1580):return '/root/resume_1315_1322_drafts'
 if lo in (1484,1500,1524,1540,1564,1588):return '/root/resume_1331_1338_drafts'
 return '/root/resume_1323_1330_drafts'

def owner_for_notes(inputs,path):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();declarations=[]
 header=lines[:next((i for i,line in enumerate(lines) if line.startswith('## ')),len(lines))]
 label=r'(?:Original body author|task_id|Actual (?:(?:original|continuing) )?(?:literary )?(?:producer(?: task_id)?|author|task)|Producer|Author|P|作者|实际作者|真实(?:原)?作者|实际\s*P|真实\s*producer|接续制作／自核)'
 pattern=re.compile(r'^'+label+r'(?:\s*[:：]\s*|\s+)(?:(?:\*\*)?dot(?:\*\*)?,?\s*)?`?('+TASK_PATTERN+r')`?(?=$|[\s.,;:。；，])',re.I)
 for n,line in enumerate(lines,1):
  if line.startswith('## '):break
  match=pattern.match(line)
  if re.match(r'^'+label+r'(?:\s*[:：]\s*|\s+)',line,re.I):
   require(match,'Malformed explicit producer declaration in '+path)
  if match:declarations.append({'line':n,'text':line,'task_id':match.group(1)})
 require(declarations,'No explicit original producer declaration in '+path)
 require(len({x['task_id'] for x in declarations})==1,'Conflicting explicit producer declarations in '+path)
 scalar={key:[line[len(key)+1:].strip() for line in header if line.startswith(key+':')] for key in ('role','stage','formal_target')}
 if any(line.startswith('task_id:') for line in header):
  require(scalar['role']==['producer'] and scalar['stage']==['M5'],'Structured notes producer role/stage differs '+path)
  require(scalar['formal_target']==[path],'Structured production-note formal_target differs '+path)
 first=declarations[0]
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'notes_producer_task_id':first['task_id'],
         'owner_header_line':first['line'],'owner_header_text':first['text'],'producer_declarations':declarations,
         'boundary':'Explicit signer of this production evidence, not automatically the sole author of all inherited prose.'}

def volume_metadata(inputs, units):
 manifest_path='data/editorial/m5/local-20261028/metadata/input-manifest.json'
 raw=inputs.read(manifest_path);meta=json.loads(raw)
 require(digest(raw)=='F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA','Retained TR-META manifest changed')
 inputs.check(meta['output']);doc=json.loads(inputs.read(meta['output']['path']))
 require(doc['status']=='draft','Inherited metadata is no longer the locked M5 draft')
 source=[x for x in meta['source_metadata']['items'] if x['source_id']=='V10-H']
 target=[x for x in doc['segments'] if 'V10-H' in x['source_ids']]
 require(len(source)==len(target)==1 and target[0]['source_ids']==['V10-H'] and target[0]['en'].strip(),'Missing/ambiguous V10 metadata mapping')
 require(source[0]['zh_critical']=='第十卷 '+units['SU-001468']['volume_title_zh']
         and digest(source[0]['zh_critical'].encode())==source[0]['critical_sha256'],'V10 generated heading/source hash mismatch')
 require(len({units[x]['volume_title_zh'] for x in IDS})==1,'V10 unit volume-title drift')
 return {'manifest':{'path':manifest_path,'sha256':digest(raw),'bytes':len(raw)},'output':meta['output'],
         'source':source[0],'target':target[0],'status':doc['status'],
         'boundary':'Existing TR-META draft/producer inherited unchanged; no new title translation or metadata approval.'}

def notes_for_unit(inputs,uid,saved=None):
 """Only required current edges from exact first line; later history is inert."""
 lo,hi=batch_for_unit(uid);n=int(uid[3:])
 if saved is None:return []
 require(isinstance(saved,str),'Unexpected V10 notes edge '+uid)
 first=saved.partition('\n')[0];prefix='M5 producer rationale: '
 first=first[len(prefix):] if first.startswith(prefix) else first
 edges=first.split('; ')
 expected_multi=n in (1556,1557)
 require(len(edges)==(2 if expected_multi else 1) and len(set(edges))==len(edges),'Wrong number/duplicate V10 first-note edges '+uid)
 for index,edge in enumerate(edges):
  inputs.path(edge)
  match=re.fullmatch(rf'data/editorial/m5/local-20261031/v10-{lo}-{hi}/([^/]+[.]md)',edge)
  require(match,'Unexpected V10 notes edge '+uid)
  name=match.group(1)
  expected=f'production-{uid}.md'
  if expected_multi:
   require(name==(expected if index==0 else 'production-current-forms-01.md'),'Wrong unit/current-forms edge order '+uid)
  else:require(name in ('production-notes.md',expected),'Wrong unit or unsupported V10 production-note filename '+uid)
  require(inputs.path(edge).is_file(),'Formal unit refers to absent production notes '+uid)
 return edges

def evidence_lines(inputs,path,fragments):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();selected=[]
 for fragment in fragments:
  found=[{'line':i,'text':line} for i,line in enumerate(lines,1) if fragment in line]
  require(len(found)==1,'Missing or ambiguous explicit responsibility evidence '+path+' :: '+fragment)
  selected.extend(found)
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'declarations_as_saved':selected}

def required_current_successors(inputs,documents):
 """Exact root-identified direct current edges, never recursive history parsing."""
 for binding in CURRENT_REQUIRED_SUCCESSOR_BINDINGS:inputs.check(binding)
 note_binding,clar_binding,delta_binding,qa_binding=CURRENT_REQUIRED_SUCCESSOR_BINDINGS
 note_raw=inputs.read(note_binding['path'])
 require(digest(note_raw[:60271])=='8A2B4AFB41BE1AA68704D3EFFED78DC7E146F4E1E0EEC800D74BA1A93D9B6790','Original60271-byte notes prefix changed')
 clar=json.loads(inputs.read(clar_binding['path']));delta=json.loads(inputs.read(delta_binding['path']));qa=json.loads(inputs.read(qa_binding['path']))
 author='/root/resume_1323_1330_drafts'
 for doc,binding in ((clar,clar_binding),(delta,delta_binding),(qa,qa_binding)):
  require(doc['producer_task_id']==author and doc['formal_target']==binding['path'],'Exact current successor original author/target differs')
 require(clar['original_notes']['locked_prefix']=={'bytes':60271,'sha256':'8A2B4AFB41BE1AA68704D3EFFED78DC7E146F4E1E0EEC800D74BA1A93D9B6790'} and clar['original_notes']['path']==note_binding['path'],'Clarification predecessor notes differs')
 require(note_raw.decode().splitlines()[187]==clar['original_notes']['exact_original_line'],'Original signed clarification line not retained')
 inputs.check(clar['formal_1470_unchanged'])
 for anchor in clar['exact_anchors']:
  selected=[x for x in documents['SU-001470']['segments'] if x['source_paragraph_ids']==[anchor['source']['paragraph_id']]]
  require(selected==[anchor['existing_formal_segment']],'1470 unchanged carrier/note differs')
 root_inputs=delta['inputs']
 require(len(root_inputs)==4,'Unexpected narrow successor current-root direct input count')
 for binding in root_inputs:inputs.check(binding)
 require(qa['raw_proof']=={'formal_path':delta_binding['path'],'bytes':delta_binding['bytes'],'sha256':delta_binding['sha256']},'1471 QA direct proof binding differs')
 require(qa['candidate']['sha256']==delta['new_complete_candidate']['sha256'] and qa['candidate']['bytes']==delta['new_complete_candidate']['bytes'],'1471 QA proposed exact carrier differs')
 require(qa['native_report']['valid'] and not qa['native_report']['errors'] and not qa['native_report']['warnings'],'1471 saved narrow QA invalid')
 # validation-only report flags do not adjudicate actual user authorization.
 require(qa['native_report']['validation_only'] is True,'1471 saved narrow QA mode differs')
 raw=inputs.read('translation/en/units/SU-001471.json');sha=digest(raw)
 old,new=delta['old_complete_candidate'],delta['new_complete_candidate']
 require((sha,len(raw)) in ((old['sha256'],old['bytes']),(new['sha256'],new['bytes'])),'1471 current bytes are neither exact predecessor nor offered successor')
 applied=(sha,len(raw))==(new['sha256'],new['bytes'])
 offset=delta['raw_single_span']['old_offset_zero_based_bytes']
 if applied:
  require(raw[offset:offset+3]==b'ing','1471 successor exact raw span differs')
  old_raw=raw[:offset]+b'e'+raw[offset+3:]
  require((digest(old_raw),len(old_raw))==(old['sha256'],old['bytes']),'1471 successor changes protected bytes beyond exact raw span')
 else:
  require(raw[offset:offset+1]==b'e','1471 predecessor exact raw span differs')
  new_raw=raw[:offset]+b'ing'+raw[offset+1:]
  require((digest(new_raw),len(new_raw))==(new['sha256'],new['bytes']),'1471 offered successor reconstruction differs')
 doc=documents['SU-001471'];segment=doc['segments'][18]
 require(segment['source_paragraph_ids']==['SU-001471-P0019'] and 'notes' not in segment and segment['en']==delta['new_complete_en' if applied else 'old_complete_en'],'1471 complete carrier/note state differs')
 require(doc['notes']=='M5 producer rationale: '+note_binding['path'],'1471 original first notes edge changed')
 return {'bindings':list(CURRENT_REQUIRED_SUCCESSOR_BINDINGS),'accepted_root_direct_inputs':root_inputs,
  'original_notes_prefix':clar['original_notes']['locked_prefix'],'producer_task_id':author,
  '1470_rationale_only':{'evidence':clar_binding,'kind_as_saved':clar['kind'],'source_anchor_context':['SU-001470-P0015','SU-001470-P0019'],'body_changed':False},
  '1471_bounded_span':{'evidence':delta_binding,'qa_evidence':qa_binding,'kind_as_saved':delta['kind'],'source_paragraph_ids':['SU-001471-P0019'],'current_formal_successor_bytes_applied':applied,'old_formal_identity':old,'new_formal_identity':new},
  'pending_formal_successor_source_unit_ids':[] if applied else ['SU-001471'],
  'boundary':'Exact signed necessary current interfaces only. Old note prefix and original author retained;1470 changes rationale only;1471 changes one author-owned span, not whole-chapter authorship. Offered/applied byte state is not a claim of author confirmation, literary acceptance or user authorization. Pinned historical uses and arbitrary body addresses are not live runtime dependencies.'}

def require_final_successor_state(current):
 require(not current['pending_formal_successor_source_unit_ids'],'1471 exact required successor not formally applied; no final V10 preparation')

def _final_field(document,field):
 if field=='chapter_title_en':return document['chapter_title_en']
 match=re.fullmatch(r'segments\[([0-9]+)\][.]en',field)
 require(match,'Unexpected exact final changed field')
 return document['segments'][int(match.group(1))]['en']

def validate_final_recipe(inputs,recipe):
 uid=recipe['source_unit_id'];require(recipe['producer_task_id']==expected_author(uid),'Exact successor original author mismatch '+uid)
 path=f'translation/en/units/{uid}.json';raw=inputs.read(path);doc=json.loads(raw)
 require((digest(raw),len(raw))==(recipe['new']['sha256'],recipe['new']['bytes']),'Final exact current JSON differs '+uid)
 for change in recipe['changed_fields']:require(_final_field(doc,change['field'])==change['new'],'Complete changed carrier differs '+uid)
 spans=recipe['raw_spans'];require(spans==sorted(spans,key=lambda s:s['old_offset']),'Final raw spans not in source byte order')
 previous_end=0;old_raw=raw;delta=0
 # New offsets include length deltas from all preceding old-coordinate spans.
 located=[]
 for span in spans:
  old=span['old'].encode();new=span['new'].encode();offset=span['old_offset']
  require(offset>=previous_end,'Overlapping exact final raw spans '+uid);previous_end=offset+len(old)
  new_offset=offset+delta;require(raw[new_offset:new_offset+len(new)]==new,'Exact current raw span differs '+uid)
  located.append((new_offset,old,new));delta+=len(new)-len(old)
 for offset,old,new in reversed(located):old_raw=old_raw[:offset]+old+old_raw[offset+len(new):]
 require((digest(old_raw),len(old_raw))==(recipe['old']['sha256'],recipe['old']['bytes']),'Protected bytes changed outside exact declared spans '+uid)
 old_doc=json.loads(old_raw)
 for change in recipe['changed_fields']:require(_final_field(old_doc,change['field'])==change['old'],'Complete predecessor carrier differs '+uid)
 require(doc['notes']==old_doc['notes'],'Original first notes pointer changed '+uid)
 if recipe['qa_path']:
  saved=json.loads(inputs.read(recipe['qa_path']));report=saved.get('native_report',saved)
  rows=[x for x in report['files'] if x['source_unit_id']==uid]
  require(len(rows)==1 and rows[0]['status']=='draft' and rows[0]['segments']==len(doc['segments']) and rows[0]['complete_source_coverage'] and rows[0]['empty_english_segments']==0 and rows[0]['title_translated'],'Exact saved narrow QA population differs '+uid)
  candidates=saved.get('candidates',[saved['candidate']] if 'candidate' in saved else [])
  if candidates:require(any((c['sha256'],c['bytes'])==(recipe['new']['sha256'],recipe['new']['bytes']) for c in candidates),'Exact saved narrow QA carrier hash differs '+uid)
 return {'task_id':recipe['producer_task_id'],'kind':'Exact original-author bounded current-root successor, no whole-chapter reauthorship',
  'affected_source_paragraph_ids':[f"{uid}-P{int(re.fullmatch(r'segments\[([0-9]+)\][.]en',x['field']).group(1))+1:04d}" for x in recipe['changed_fields'] if x['field']!='chapter_title_en'],
  'chapter_title_changed':any(x['field']=='chapter_title_en' for x in recipe['changed_fields']),
  'evidence':next(x for x in FINAL_LOCAL_BINDINGS if x['path']==recipe['proof_path']),
  'explanation':next(x for x in FINAL_LOCAL_BINDINGS if x['path']==recipe['explanation_path']),
  'qa':next((x for x in FINAL_LOCAL_BINDINGS if x['path']==recipe['qa_path']),None),
  'old_full_json':recipe['old'],'new_full_json':recipe['new'],'exact_raw_span_count':len(spans),'net_new_source_paragraphs':0,
  'boundary':'Exact frozen proof transcribed and inversely reconstructed; all unlisted raw bytes including annotations and first note edge retained. Original personal readings/conditions remain with original task, not tool author/root/volume P.'}

def final_current_successors(inputs):
 for binding in FINAL_LOCAL_BINDINGS+FINAL_CANONICAL_BINDINGS+FINAL_NAMED_ROOT_INPUTS+FINAL_PROTECTED_UNCHANGED:inputs.check(binding)
 for binding in FINAL_NOTES_PREFIXES:
  raw=inputs.read(binding['path']);require(digest(raw[:binding['bytes']])==binding['sha256'],'Previously signed note prefix changed '+binding['path'])
 for binding in FINAL_CANONICAL_BINDINGS:
  signer=owner_for_notes(inputs,binding['path'])['notes_producer_task_id']
  batch=int(Path(binding['path']).parent.name.split('-')[1]);require(signer==expected_author(f'SU-{batch:06d}'),'Final canonical original signer differs')
 # Only explicit selected role headers are authorship; no arbitrary name mining.
 for name,expected in (
  ('1505-1506-nether-beast-spelling-successor.md','/root/resume_1331_1338_drafts'),
  ('1569-planet-name-successor.md','/root/resume_1331_1338_drafts'),
  ('production-current-forms-02.md','/root/resume_1315_1322_drafts'),
  ('1529-1531-source-title-citation-clarification.md','/root/resume_1331_1338_drafts')):
  binding=next(x for x in FINAL_LOCAL_BINDINGS if Path(x['path']).name==name)
  require(owner_for_notes(inputs,binding['path'])['notes_producer_task_id']==expected,'Final thin explanation author differs')
 for binding in FINAL_LOCAL_BINDINGS:
  if binding['path'].endswith('.json'):
   record=json.loads(inputs.read(binding['path']))
   for role_field in ('producer_task_id','actual_producer_task_id','actual_producer'):
    if role_field in record:
     batch=int(Path(binding['path']).parts[4].split('-')[1]);require(record[role_field]==expected_author(f'SU-{batch:06d}'),'Final proof/QA declared original author differs')
   report=record.get('native_report',record if 'translation_files' in record else None)
   if report:require(report['valid'] and not report['errors'] and not report['warnings'] and report['validation_only'] is True,'Final saved narrow native QA invalid')
 per_unit={recipe['source_unit_id']:validate_final_recipe(inputs,recipe) for recipe in FINAL_REVISION_RECIPES}
 require(len(per_unit)==10,'Expected ten additional exact successors plus existing1471')
 return {'bindings':FINAL_LOCAL_BINDINGS,'canonical_bindings':FINAL_CANONICAL_BINDINGS,'retained_notes_prefixes':FINAL_NOTES_PREFIXES,
  'named_current_root_inputs':FINAL_NAMED_ROOT_INPUTS,'protected_unchanged':FINAL_PROTECTED_UNCHANGED,'per_unit':per_unit,
  'citation_only_clarification':next(x for x in FINAL_LOCAL_BINDINGS if '1529-1531-source-title' in x['path']),
  'net_new_source_paragraphs':0,'boundary':'Bounded final actual-layout input checks only, not a lifecycle registry, literary judgment or new reading. Existing1471 plus these ten full current JSONs are protected.1529/1531 clarification changes neither title/prose nor canonical note bytes. No bookboy,1581 rationale or1569封尊 arbitrary blocker is introduced; no global/history/alias scan.'}

def responsibility_for_unit(inputs,uid,edges,owners,paragraph_count,document,supplementary=None):
 base=owners[edges[0]]['notes_producer_task_id']
 require(base==expected_author(uid),'Original V10 author differs from exact allocated responsibility '+uid)
 evidence=[owners[e] for e in edges];contributions=[]
 if len(edges)==2:
  successor=owners[edges[1]]['notes_producer_task_id']
  require(successor==base,'Current forms original author responsibility differs '+uid)
  path=str(Path(edges[1]).parent/'current-forms-01/corrections.jsonl');raw=inputs.read(path)
  require((digest(raw),len(raw))==('A473C72907AD7B00999ED192A439081F1E7F719E99147D30640A41F88F247C52',7047),'Exact retained current-forms delta changed')
  rows=[json.loads(line) for line in raw.splitlines()]
  expected={'SU-001556':[45,50,53,54,55,56],'SU-001557':[6,43,47]}
  require(len(rows)==9 and all([int(x['source_paragraph_id'].split('-P')[1]) for x in rows if x['source_unit_id']==u]==ps for u,ps in expected.items()),'Current forms exact delta anchors/order differ')
  selected=[x for x in rows if x['source_unit_id']==uid]
  for row in selected:
   require(digest(row['old_en'].encode())==row['old_en_sha256'] and digest(row['new_en'].encode())==row['new_en_sha256'],'Current forms string hashes differ')
   segments=[x for x in document['segments'] if row['source_paragraph_id'] in x['source_paragraph_ids']]
   require(len(segments)==1 and segments[0]['source_paragraph_ids']==[row['source_paragraph_id']] and segments[0]['en']==row['new_en'],'Current forms target carrier differs '+uid)
  contributions.append({'task_id':successor,'kind':'declared current-root restoration / separate ordinary wording; no whole-chapter reauthorship',
      'affected_source_paragraph_ids':[x['source_paragraph_id'] for x in selected],
      'evidence':{'path':path,'sha256':digest(raw),'bytes':len(raw),'unit_records_as_saved':selected},
      'boundary':'Full signed successor governs nine bounded changes; original notes and valid full checks remain unchanged. Mechanical transcription, not a literary judgment.'})
 if supplementary and uid in ('SU-001470','SU-001471'):
  record=supplementary['1470_rationale_only' if uid=='SU-001470' else '1471_bounded_span']
  require(supplementary['producer_task_id']==base,'Narrow successor original author differs')
  evidence.append(record['evidence'])
  if 'qa_evidence' in record:evidence.append(record['qa_evidence'])
  contributions.append({'task_id':base,'kind':record['kind_as_saved'],
   'affected_source_paragraph_ids':record.get('source_paragraph_ids',[]),
   'evidence':record['evidence'],
   'current_formal_successor_bytes_applied':record.get('current_formal_successor_bytes_applied'),
   'boundary':'1470 rationale-only clarification does not change any target paragraph;1471 exact single-span accepted-root restoration retains original chapter author. Full signed record governs conditions, not this mechanical transcription.'})
 return {'base_producer_task_id':base,'current_production_task_id':owners[edges[-1]]['notes_producer_task_id'],
  'base_source_paragraph_groups':[{'task_id':base,'source_paragraph_ids':[f'{uid}-P{i:04d}' for i in range(1,paragraph_count+1)],'paragraphs':paragraph_count}],
  'bounded_revision_contributions':contributions,'explicit_responsibility_evidence':evidence,
  'required_first_note_paths':edges,
  'boundary':'Base chapter author retained. Required current note edges and any declared bounded successor are distinct. Full locked original notes preserve all local P/C/A conditions and responsibility; no recursive path mining, literary acceptance or fresh-read claim.'}

def inventory(root):
 inputs=v.Inputs(root);template=json.loads(inputs.read(TEMPLATE))
 source_binding=next(x for x in template['inputs'] if x['path']==v.UNITS);inputs.check(source_binding)
 source_rows=[json.loads(line) for line in inputs.read(v.UNITS).splitlines()]
 require([x['source_unit_id'] for x in source_rows if x['source_unit_id'] in IDS]==IDS,'V10 retained source order differs')
 units={r['source_unit_id']:r for r in source_rows}
 plan_raw=inputs.read('data/editorial/translation-volume-plan.tsv')
 plan=[r for r in csv.DictReader(io.StringIO(plan_raw.decode()),delimiter='\t') if r['checkpoint_id']==SCOPE]
 require(len(plan)==1 and plan[0]['first_source_unit']==IDS[0] and plan[0]['last_source_unit']==IDS[-1]
   and int(plan[0]['expected_units'])==136 and int(plan[0]['expected_paragraphs'])==8010,'Current V10 volume-plan boundary differs')
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as h:
  selected_rows=[r for r in csv.DictReader(h,delimiter='\t') if r['source_unit_id'] in IDS]
 require(len(selected_rows)==len({r['source_unit_id'] for r in selected_rows}),'Duplicate V10 status row')
 status={r['source_unit_id']:r for r in selected_rows};files=[];notes={};groups=defaultdict(list)
 successor_documents={uid:json.loads(inputs.read(f'translation/en/units/{uid}.json')) for uid in ('SU-001470','SU-001471')}
 supplementary=required_current_successors(inputs,successor_documents)
 final_current=final_current_successors(inputs)
 for uid in IDS:
  path=f'translation/en/units/{uid}.json';present=inputs.path(path).is_file();u=units[uid]
  row={'source_unit_id':uid,'path':path,'installed':present,'paragraph_count':u['paragraph_count'],'source_critical_sha256':u['critical_sha256'],'has_source_title':bool(u['title_zh']),'status_row':status.get(uid)}
  saved=None;doc=None
  if present:
   raw=inputs.read(path);doc=json.loads(raw);saved=doc.get('notes')
   row.update(sha256=digest(raw),bytes=len(raw),saved_status=doc.get('status'),saved_notes=saved)
   require(doc['source_unit_id']==uid and doc['source_critical_sha256']==u['critical_sha256'],'Unit identity/source mismatch '+uid)
   require(isinstance(saved,str) and saved,'Formal V10 unit missing production-notes pointer '+uid)
  edges=notes_for_unit(inputs,uid,saved)
  for edge in edges:
   if edge not in notes:notes[edge]=owner_for_notes(inputs,edge)
  rr=responsibility_for_unit(inputs,uid,edges,notes,u['paragraph_count'],doc,supplementary) if edges else None
  if rr and uid in final_current['per_unit']:
   contribution=final_current['per_unit'][uid]
   require(rr['base_producer_task_id']==contribution['task_id'],'Final bounded successor cannot reassign original chapter author')
   rr['bounded_revision_contributions'].append(contribution)
  if rr and uid in ('SU-001529','SU-001531'):
   rr['explicit_responsibility_evidence'].append(final_current['citation_only_clarification'])
  row.update(expected_notes_paths=edges,expected_notes_path=edges[0] if edges else None,
    original_author_task_id=rr['base_producer_task_id'] if rr else None,notes_producer_task_ids=[notes[e]['notes_producer_task_id'] for e in edges],production_responsibility=rr)
  files.append(row);groups[row['original_author_task_id']].append(row)
 paragraph_authors=defaultdict(list)
 for row in files:
  if row['production_responsibility']:
   for g in row['production_responsibility']['base_source_paragraph_groups']:paragraph_authors[g['task_id']].extend(g['source_paragraph_ids'])
 installed_paragraphs=sum(x['paragraph_count'] for x in files if x['installed'])
 flat=[p for ids in paragraph_authors.values() for p in ids]
 require(len(flat)==len(set(flat))==installed_paragraphs,'Duplicate/incomplete installed paragraph attribution')
 result={'artifact':'TR-V10 UNFROZEN presence/responsibility inventory, NOT complete QA or final input manifest',
  'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'mechanical_preparer_task_id':MECHANICAL_PREPARER,'designated_volume_producer_task_id':ACTUAL_PRODUCER,
  'current_required_successors':supplementary,'pending_formal_successor_source_unit_ids':supplementary['pending_formal_successor_source_unit_ids'],
  'final_current_successors':final_current,'final_preparation_state':'Final specific interfaces mechanically bound; actual full prepare/installer and separate independent audit NOT run by this task',
  'scope_id':SCOPE,'expected_units':136,'expected_paragraphs':8010,'expected_titles':136,'source_units_without_titles':[x['source_unit_id'] for x in files if not x['has_source_title']],
  'source_units_binding':source_binding,'volume_plan_row':plan[0],'formal_draft_units':sum(x['installed'] for x in files),
  'saved_status_counts':{s:sum(x.get('saved_status')==s for x in files) for s in sorted({x.get('saved_status') for x in files if x['installed']})},
  'missing_formal_source_unit_ids':[x['source_unit_id'] for x in files if not x['installed']],
  'expected_paragraphs_checked':sum(x['paragraph_count'] for x in files),'installed_source_paragraphs':installed_paragraphs,
  'unknown_original_author_source_unit_ids':[x['source_unit_id'] for x in files if x['original_author_task_id'] is None],'files':files,
  'original_source_paragraph_author_groups':[{'task_id':a,'source_paragraph_ids':ids,'paragraphs':len(ids)} for a,ids in paragraph_authors.items()],
  'volume_metadata_input':volume_metadata(inputs,units),'production_notes_inputs':list(notes.values()),
  'original_author_groups':[{'task_id':a,'source_unit_ids':[x['source_unit_id'] for x in rs],'units':len(rs),'paragraphs':sum(x['paragraph_count'] for x in rs),'installed_units':sum(x['installed'] for x in rs),'installed_paragraphs':sum(x['paragraph_count'] for x in rs if x['installed']),'evidence_notes_paths':sorted({e for x in rs for e in x['expected_notes_paths']})} for a,rs in groups.items()],
  'notes_reader_boundary':'Only exact saved first-line current edges. All complete notes retained unchanged. Historical body addresses are provenance, not recursively required runtime dependencies.',
  'boundary':'Point-in-time presence/source-identity/explicit responsibility inventory only. Missing units stay unattributed and incomplete; candidate/local A cannot supply absent formal drafts. Mechanical preparer is not literary P; root alone writes/allocates/commits. Validation-only false formal-entry flag is not a statement about user authorization.'}
 require(len(files)==136 and result['expected_paragraphs_checked']==8010 and sum(x['has_source_title'] for x in files)==136 and result['source_units_without_titles']==[],'V10 source denominator/title mismatch')
 verify_code_dependencies();inputs.verify();return result

def selected_status(inputs):
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as f:
  reader=csv.DictReader(f,delimiter='\t');header=reader.fieldnames;rows=[r for r in reader if r['source_unit_id'] in IDS]
 require(len(rows)==136 and len({r['source_unit_id'] for r in rows})==136,'V10 ledger coverage/uniqueness differs');rows.sort(key=lambda r:IDS.index(r['source_unit_id']));out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows);return out.getvalue().encode()

def scoped_source_contract(p,units,paragraphs):
 require([x.source_unit_id for x in units]==IDS,'Retained V10 source order differs')
 require(len(paragraphs)==EXPECTED_PARAGRAPHS and sum(bool(x.title_zh) for x in units)==EXPECTED_TITLES,'V10 source paragraph/title denominator differs')
 for unit in units:
  own=[x for x in paragraphs if x.source_unit_id==unit.source_unit_id]
  require([x.paragraph_id for x in own]==[f'{unit.source_unit_id}-P{n:04d}' for n in range(1,unit.paragraph_count+1)],'Retained V10 paragraph count/order differs: '+unit.source_unit_id)
  require(all(p.sha256_text(x.zh_critical)==x.critical_sha256 for x in own),'Retained V10 paragraph content/hash differs: '+unit.source_unit_id)

def scoped_target_validation(p,corpus,scope,translation_dir,status_path,documents):
 require(scope=={'scope_id':SCOPE,'kind':'volume','volume_id':'V10','source_unit_ids':IDS},'Exact native V10 scope differs')
 require([x.get('source_unit_id') for x in documents]==IDS,'V10 subject documents must be exact source order')
 require(all(doc.get('source_critical_sha256')==unit.critical_sha256 for doc,unit in zip(documents,corpus.units)),'V10 target source hash differs')
 report=p.validate_translation_units(corpus,translation_dir=p.Path(translation_dir),status_path=p.Path(status_path),formal_entry_authorized=False,validation_only=True)
 require(report['valid'] and not report['warnings'],'Actual V10 unit validator: '+repr(report['errors']+report['warnings']))
 require(report['translation_files']==EXPECTED_UNITS and report['status_counts']=={'draft':EXPECTED_UNITS},'V10 draft population differs')
 require(sum(x['source_paragraphs_covered'] for x in report['files'])==EXPECTED_PARAGRAPHS and all(x['complete_source_coverage'] and not x['empty_english_segments'] and x['title_translated'] for x in report['files']),'V10 incomplete paragraph/title coverage')
 subject=p.translation_work_package_subject_sha256(milestone_id='M5',scope=scope,documents=documents)
 return report,subject

def read_exact_r1_manifest(inputs):
 raw=inputs.read(R1_MANIFEST)
 require((digest(raw),len(raw))==(R1_SHA256,R1_BYTES),'Exact retained r1 manifest bytes differ')
 baseline=json.loads(raw)
 require(baseline['prepared_at_utc']==R1_PREPARED_AT_UTC and baseline['m5_subject_sha256']==R1_SUBJECT,'Retained r1 actual preparation/subject differs')
 require(baseline['proposed_domain_path']==R1_MANIFEST,'Retained r1 domain differs')
 require(baseline['prepared_by']==TECHNICAL_TOOL_AUTHOR_TASK_ID and baseline['mechanical_preparer_task_id']==TECHNICAL_TOOL_AUTHOR_TASK_ID and 'technical_tool_author_task_id' not in baseline,'Unexpected r1 metadata shape; not this exact correction')
 return baseline

def exact_r2_metadata(baseline):
 # Do not alter the real original preparation time or any substantive value.
 corrected=dict(baseline)
 corrected.update(prepared_by='/root',mechanical_preparer_task_id='/root',
  technical_tool_author_task_id=TECHNICAL_TOOL_AUTHOR_TASK_ID,proposed_domain_path=DOMAIN)
 return corrected

def validate_r2_manifest(inputs,manifest):
 expected=exact_r2_metadata(read_exact_r1_manifest(inputs))
 require(json.dumps(manifest,ensure_ascii=False,sort_keys=True,separators=(',',':'))==json.dumps(expected,ensure_ascii=False,sort_keys=True,separators=(',',':')),'r2 must be exact r1 metadata-only successor at the one fixed r2 domain')
 return manifest

def r2_manifest_for_current(inputs,current,domain_path):
 require(domain_path==DOMAIN,'Only exact fixed r2 domain is permitted')
 baseline=read_exact_r1_manifest(inputs)
 require(current['prepared_by']=='/root' and current['mechanical_preparer_task_id']=='/root' and current['proposed_domain_path']==DOMAIN,'Current r2 candidate executor/domain metadata differs')
 # Existing native current-state validation still precedes this conversion.
 # Its newly observed timestamp is not copied over the actual original time.
 ignored=R2_ALLOWED_FIELDS|{'prepared_at_utc'}
 require(set(current)-ignored==set(baseline)-ignored,'Current native candidate schema differs from exact r1')
 for key in set(baseline)-ignored:
  require(current[key]==baseline[key],'Current native candidate differs from exact r1 substantive field: '+key)
 corrected=exact_r2_metadata(baseline)
 return validate_r2_manifest(inputs,corrected)

def content_candidate(root, temp, producer, domain_path):
    p, inputs = import_locked_pipeline(root), v.Inputs(root)
    require(producer==ACTUAL_PRODUCER, 'Root-designated true V10 volume producer differs; mechanical preparer is not P')
    inputs.path(domain_path)
    require(domain_path==DOMAIN,'Root must supply exact retained V10 manifest domain')
    missing = [x for x in IDS if not inputs.path(f'translation/en/units/{x}.json').is_file()]
    require(not missing, 'V10 incomplete: missing formal units ' + ', '.join(missing))
    current=required_current_successors(inputs,{uid:json.loads(inputs.read(f'translation/en/units/{uid}.json')) for uid in ('SU-001470','SU-001471')})
    require_final_successor_state(current)
    final_current_successors(inputs)
    template = json.loads(inputs.read(TEMPLATE))
    bindings = []
    for old in template['inputs']:
        path = old['path']
        # Immutable retained source originals keep the original explicit locks.
        if path in (v.UNITS, v.PARAS, 'data/source/history/zh-critical-B180D6461297.txt'):
            inputs.check(old)
        raw_sha, size = inputs.identity(path)
        row = {'path': path, 'sha256': raw_sha, 'bytes': size}
        inputs.check(row); bindings.append(row)
    pilot = json.loads(inputs.read('data/editorial/pilot-approval.json'))
    style = json.loads(inputs.read('data/editorial/style-freeze.json'))
    require(pilot['status'] == 'approved' and style['status'] == 'frozen',
            'Current M4 pilot/style are not approved/frozen')
    all_units = [p.SourceUnit(**json.loads(line)) for line in inputs.path(v.UNITS).open(encoding='utf-8')]
    units = [x for x in all_units if x.source_unit_id in IDS]
    require([x.source_unit_id for x in units] == IDS, 'Retained V10 source order differs')
    paragraphs, all_refs = [], []
    with inputs.path(v.PARAS).open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            if row['source_unit_id'] in IDS:
                paragraph = p.Paragraph(**row)
                require(p.sha256_text(paragraph.zh_critical) == paragraph.critical_sha256,
                        'Source paragraph content/hash differs')
                paragraphs.append(paragraph); all_refs.append(paragraph)
            else:
                all_refs.append(SimpleNamespace(source_unit_id=row['source_unit_id']))
    scoped_source_contract(p,units,paragraphs)
    corpus = p.Corpus(volumes=[], units=units, paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
    plan_corpus = p.Corpus(volumes=[], units=all_units, paragraphs=all_refs, paratext_paragraphs=[], coverage={})
    plan = p.validate_translation_volume_plan(plan_corpus)
    require(plan['valid'], 'Actual volume-plan validator: ' + repr(plan['errors']))
    scope = next(x for x in p.translation_work_package_scopes(plan, {'items': []}) if x['scope_id'] == SCOPE)
    status = selected_status(inputs); status_path = temp / 'v10-status.tsv'; status_path.write_bytes(status)
    selected = temp / 'v10-units'; selected.mkdir()
    documents, files = [], []
    for unit in units:
        path = f'translation/en/units/{unit.source_unit_id}.json'; raw = inputs.read(path); doc = json.loads(raw)
        require(doc['source_critical_sha256'] == unit.critical_sha256, 'V10 unit source hash differs: ' + path)
        documents.append(doc)
        files.append({'path': path, 'sha256': digest(raw), 'bytes': len(raw),
                      'source_critical_sha256': unit.critical_sha256, 'paragraph_count': unit.paragraph_count,
                      'production_notes_pointer_as_saved': doc.get('notes', '')})
        (selected / (unit.source_unit_id + '.json')).symlink_to(inputs.path(path))
    report,subject=scoped_target_validation(p,corpus,scope,selected,status_path,documents)
    inv=inventory(root);counts={x['source_unit_id']:x['paragraph_count'] for x in inv['files']}
    for binding in inv['production_notes_inputs']:inputs.check(binding)
    for row in inv['files']:
        responsibility=row['production_responsibility']
        if responsibility:
            for binding in responsibility['explicit_responsibility_evidence']:inputs.check(binding)
            for contribution in responsibility['bounded_revision_contributions']:
                if 'evidence' in contribution:inputs.check(contribution['evidence'])
    require(not inv['unknown_original_author_source_unit_ids'],'Final V10 authorship notes still absent')
    for row in (inv['volume_metadata_input']['manifest'],inv['volume_metadata_input']['output']):inputs.check(row)
    direct=[x['source_unit_id'] for x in inv['files'] if all(g['task_id']==producer for g in x['production_responsibility']['base_source_paragraph_groups'])];inherited=[x for x in IDS if x not in direct]
    direct_paragraphs=[p for g in inv['original_source_paragraph_author_groups'] if g['task_id']==producer for p in g['source_paragraph_ids']]
    inherited_paragraphs=[p for g in inv['original_source_paragraph_author_groups'] if g['task_id']!=producer for p in g['source_paragraph_ids']]
    groups=[x for x in inv['original_author_groups'] if x['task_id']!=producer]
    manifest={'schema_version':1,'artifact':'TR-V10 M5 exact volume input preparation','prepared_by':MECHANICAL_PREPARER,'mechanical_preparer_task_id':MECHANICAL_PREPARER,'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'proposed_domain_path':domain_path,'scope':scope,'m5_subject_sha256':subject,'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, exact scope, 136 actual documents in source order)','summary':{'expected_units':136,'formal_draft_units':136,'expected_paragraphs':8010,'covered_paragraphs':8010,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),'required_chapter_titles':136,'source_units_without_titles':inv['source_units_without_titles'],'required_chapter_titles_present':True},'inputs':bindings,'files':files,'scoped_status_evidence':{'source_path':'data/alignment/status.tsv','selected_rows':136,'selection':'V10 source-order rows; original header; UTF-8/LF TSV','selected_tsv_sha256':digest(status),'selected_tsv_bytes':len(status)},'volume_metadata_input':inv['volume_metadata_input'],'current_required_successors':inv['current_required_successors'],'final_current_successors':inv['final_current_successors'],'production_responsibility':{'producer_task_id_supplied_by_root':producer,'direct_production_source_unit_ids':direct,'direct_units':len(direct),'direct_paragraphs':len(direct_paragraphs),'direct_source_paragraph_ids':direct_paragraphs,'inherited_source_unit_ids':inherited,'inherited_units':len(inherited),'inherited_paragraphs':len(inherited_paragraphs),'inherited_source_paragraph_ids':inherited_paragraphs,'base_source_paragraph_author_groups':inv['original_source_paragraph_author_groups'],'inherited_author_groups':groups,'original_author_groups':inv['original_author_groups'],'production_notes_inputs':inv['production_notes_inputs'],'per_unit_responsibility':[{'source_unit_id':x['source_unit_id'],**x['production_responsibility']} for x in inv['files']],'boundary':'Mechanical base-unit authorship partition only; mixed and local contributions remain explicitly in per_unit_responsibility, so whole-unit count is NOT exclusive authorship. Actual volume P must supply own real reading/judgment/freeze. No claim of personal whole-volume translation or reread; bounded amendments do not transfer base authorship.'},'metadata_boundary':'TR-META and existing V01–V09 controls/receipts remain untouched; no old-volume unit QA invoked.','limits':'External mechanical candidate only; not literary P, receipt allocation, formal acceptance/installation, M5 PROJECT or M6/M7.'}
    manifest=r2_manifest_for_current(inputs,manifest,domain_path)
    require(len(direct)+len(inherited)==136 and set(direct).isdisjoint(inherited),'V10 authorship partition mismatch');inputs.verify();import_locked_pipeline(root);require(selected_status(inputs)==status,'V10 ledger drift during preparation');return p,inputs,corpus,plan,report,selected,status,manifest

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',required=True);parser.add_argument('--output');parser.add_argument('--prepare-manifest',action='store_true');parser.add_argument('--producer-task-id');parser.add_argument('--input-manifest-path',default=DEFAULT_DOMAIN);args=parser.parse_args();root=Path(args.repo).resolve()
 if args.prepare_manifest:
  require(args.producer_task_id and args.input_manifest_path and args.output,'Prepare requires root-supplied actual producer, exact domain path and external output')
  with tempfile.TemporaryDirectory(prefix='v10-input-preview-') as td:result=content_candidate(root,Path(td),args.producer_task_id,args.input_manifest_path)[-1]
 else:result=inventory(root)
 raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
 if args.output:
  out=Path(args.output).resolve();require(not out.is_relative_to(root),'Output must remain outside formal repo');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw)
 print(json.dumps({'prepared_manifest':bool(args.prepare_manifest),'output':args.output,'bytes':len(raw),'sha256':digest(raw),'expected_units':136,'expected_paragraphs':8010,'formal_units':result.get('formal_draft_units',136),'missing':result.get('missing_formal_source_unit_ids',[]),'subject_sha256':result.get('m5_subject_sha256'),'no_formal_write_or_receipt':True}))
if __name__=='__main__':main()

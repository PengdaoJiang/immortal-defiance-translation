"""Read-only fail-closed pre-execution capacity planning; never deletes or builds.

A passing planning gate is not a backup/recovery proof. Refresh after root fixes
scope/target, before actual writes, and after outputs establish exact sizes.
"""
from pathlib import Path
import argparse, datetime, hashlib, json, os, subprocess, tarfile
HERE=Path(__file__).resolve().parent;W=HERE.parent;B=W/'backups'
FULL=Path('[historical staging path omitted]')

def observe():
 config=json.loads((HERE/'inputs-twentyfourth-plus-eight.json').read_bytes());assert len(config['archives'])==9,'Final actual standalone24+eight inputs required; no incomplete planning PASS'
 versions={}
 for ix,row in enumerate(config['archives']):
  if ix==0:
   meta=json.loads((B/(Path(row['path']).name.removesuffix('.tar.gz')+'-manifest.json')).read_bytes())
  else:
   with tarfile.open(row['path'],'r:gz') as t:meta=json.load(t.extractfile('RESTORE-WIP.json'))
  for f in meta['files']:versions[(f['path'],f['sha256'].lower())]=f['bytes']
 # The original full bundle has no prerequisites; fetch materializes this PACK.
 with FULL.open('rb') as f:
  assert f.readline()==b'# v2 git bundle\n'
  while (line:=f.readline()).strip():assert not line.startswith(b'-'),'Original full bundle must have no prerequisite'
  pack_offset=f.tell();assert f.read(4)==b'PACK'
 baseline_pack=FULL.stat().st_size-pack_offset
 inherited_bytes=sum(versions.values())
 paths=[W/'independent-twentyfourth-20261101-133000.git',W/'independent-twentyfourth-remote-20261101-133000.git',W/'independent-twentyfourth-wip-20261101-133000',W/'independent-twentyfourth-remote-wip-20261101-133000']
 proof=HERE/'CAPACITY-PRIOR24-MEASUREMENTS.json';proof_raw=proof.read_bytes()
 assert hashlib.sha256(proof_raw).hexdigest()=='0661bdce75931c5c2d804cbe392705518338a262e2248679b077443fd809de0d'
 prior_measurements={r['path']:r['allocated_bytes'] for r in json.loads(proof_raw)['retained_prior_four_restore_footprints']}
 footprints=[]
 for p in paths:
  if p.exists():
   assert p.is_dir() and not p.is_symlink()
   size=int(subprocess.check_output(['du','-s','-B1',str(p)]).split()[0]);source='current_read_only_du'
  else:
   # Explicit later authorized cleanup must not make planning depend on old
   # recovery trees. Historical measurement is a budget, never restore proof.
   size=prior_measurements[str(p)];source='locked_historical_measurement_for_budget_only_not_restore_input'
  footprints.append({'path':str(p),'allocated_bytes':size,'measurement_source':source})
 measured_prior=sum(x['allocated_bytes'] for x in footprints)
 # All distinct authoritative old WIP bytes must survive twice; use logical
 # member bytes, not compressed tar size. This excludes metadata/block overhead.
 restore_payload_floor=2*(baseline_pack+inherited_bytes)
 # Retain local whole + local binary parts + downloaded binary parts + remote
 # assembled whole, plus one raw verification copy of each predicted archive.
 # Prior compressed outputs + every actual input delta form a planning estimate,
 # never a claim that future compression or new live scope is already bounded.
 prior_cumulative=json.loads((B/'BUILD-cumulative-twentyfourth-20261101-133000.json').read_bytes())['bytes']
 archive_forecast=prior_cumulative+sum(x['bytes'] for x in config['archives'])
 reserve=256*1024*1024
 planning_required=max(restore_payload_floor,measured_prior)+5*archive_forecast+reserve
 st=os.statvfs(W);free=st.f_bavail*st.f_frsize
 return {'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'read_only':True,'actual_backup_made':False,'available_bytes':free,'mandatory_new_independent_bare_count':2,'mandatory_new_pure_WIP_restore_count':2,'original_full_bundle':str(FULL),'baseline_pack_payload_bytes_each':baseline_pack,'distinct_authoritative_old_WIP_path_hash_versions':len(versions),'inherited_WIP_member_payload_bytes_each':inherited_bytes,'two_bare_two_WIP_payload_floor_bytes_excluding_new_cumulative_packs_and_overhead':restore_payload_floor,'retained_prior_four_restore_footprints':footprints,'prior_four_restore_allocated_bytes':measured_prior,'compressed_archive_planning_estimate_bytes':archive_forecast,'retained_transport_and_raw_check_copies_budget_multiplier':5,'reserve_bytes':reserve,'planning_required_available_bytes':planning_required,'planning_shortfall_bytes':max(0,planning_required-free),'payload_floor_shortfall_bytes':max(0,restore_payload_floor-free),'gate':'BLOCKED_INSUFFICIENT_CAPACITY' if free<planning_required else 'PLANNING_PASS_REFRESH_BEFORE_EXECUTION','this_preparation_grants_no_delete_authority':True,'this_script_performed_no_deletion':True,'isolation_not_weakened':True,'limits':'No actual output bound or completion proof. Current root-frozen live additions/new formal commits may grow requirements. Root must re-evaluate exact current archive/restore/transport sizes and safety margin before execution. Do not use active-repo objects, alternates, hardlinks, existing restore directories or remove retained proof to bypass gate.'}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);p.add_argument('--require-pass',action='store_true');a=p.parse_args()
 assert a.report.is_absolute() and a.report.parent==HERE and not a.report.exists()
 r=observe()
 with a.report.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
 print(json.dumps(r,indent=2))
 if a.require_pass and r['gate']!='PLANNING_PASS_REFRESH_BEFORE_EXECUTION':raise SystemExit(3)
if __name__=='__main__':main()

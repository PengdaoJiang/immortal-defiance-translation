"""Successor adding the eight direct edges named by the effective BA representation."""
import repair_species_standard_packages as r

r.OUT=r.WORK/'standard-packages-species-repair-v4'
for item in r.js(r.WORK/'standard-packages-species-repair-v3/qa.json')['unresolved_bounded_reference_edges']:
    r.ADDITIONS[item['path']]=item['sha256']
if __name__=='__main__':r.main()

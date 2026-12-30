"""Import only reviewed numerical exports from the research root supplied as argv[1]."""
import csv, sys
from pathlib import Path
root = Path(sys.argv[1])
data = Path(__file__).resolve().parent / 'data'
def load(file):
    with (root / (file+'.csv')).open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))
def save(key, rows, omit=()):
    keys = [k for k in rows[0] if k not in omit]
    assert not any('/' in str(r[k]) for r in rows for k in keys)
    with (data/(key+'.csv')).open('w',newline='') as out:
        writer=csv.DictWriter(out,keys,extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
spin='research_010/03_SP33/spin18_review/'
for key in ['lowest_observed','all_runs','ads_forces','seed_check','model_comparison']:
    save('spin28_'+key,load(spin+key),['source'])
models='HyFF/models/'
early=[]
for file in ['HyFF/evaluation/M5/summary',models+'M2/transfer33/summary_10',models+'M2b/summary']:
    for r in load(file):
        if r['split']=='test' and r['species']=='all' and r['model'] in ['M0','M1','M2best','M2b_best','M3','M4','M5a','M5b'] and not any(a['model']==r['model'] for a in early):
            early.append(r)
save('sp33_early',early)
for key in ['all_test','force_components','ads_errors','scan_energies','test_metrics']:
    rows=load(models+'M8_ads10/'+key)
    if key in ['scan_energies','test_metrics','ads_errors']:
        rows.extend(r for r in load(models+'M7/'+key) if r['model']=='M7')
    save('d1761_'+key,rows)
save('m9_epochs',load(models+'M9/convergence/epochs'),['peak_reserved_GiB'])
for key in ['forces','summary']:
    save('extra_'+key,load('HyFF/evaluation/O059_092/'+key),['weights_sha256'])
save('v2_status',load('surface/SP100_v2/status'),['current_path','outcar_sha256'])

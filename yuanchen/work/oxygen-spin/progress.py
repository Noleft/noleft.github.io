"""Data checks and presentation for the expanded spin and transfer experiments."""
from statistics import mean
from collections import Counter

def progress(read,table,vals,mae):
    runs=read('spin28_all_runs')
    lowest=read('spin28_lowest_observed')
    assert len(runs)==32 and len({r['id'] for r in lowest})==len(lowest)==28
    for r in lowest:
        assert float(r['E2'])==min(float(a['E2']) for a in runs if a['id']==r['id'])
    spin=[]
    for r in read('spin28_model_comparison'):
        g,m,i=r['species'],r['model'],r['ISPIN']
        force=mean(float(a[m+i]) for a in read('spin28_ads_forces') if a['species']==g)
        assert abs(force-float(r['mean_force_error']))<1e-6
        spin.append([g,m,i,force,float(r['pair_energy_MAE'])])
    early={r['model']:r for r in read('sp33_early')}
    history=[]
    for m in ['M0','M1','M2best','M2b_best','M3','M4','M5a','M5b']:
        r=early[m]
        assert r['frames']=='10'
        history.append([m]+vals(r,'ads_vector_MAE_eV_A F_MAE_eV_A pair_MAE_eV'))
    comp={(r['model'],r['subset']):r for r in read('d1761_force_components')}
    def vector(m,g):
        return float(comp[m,g]['vector_MAE_eV_A'])
    score=[]
    for r in read('d1761_all_test'):
        m=r['model']
        assert (r['frames'],r['ads_atoms'])==('22','29')
        v=[vector(m,k) for k in ['SP33','SP100','all']]
        assert abs((12*v[0]+17*v[1])/29-v[2])<1e-6
        assert abs(v[2]-float(r['ads_MAE_eV_A']))<1e-6
        score.append([m]+v+vals(r,'ads_max_eV_A force_components_MAE_eV_A'))
    scan=[]
    for g,name in [('move_O','O migration'),('split_GaO','Ga–O separation'),('ads_Ga','Ga B1')]:
        for m in ['M0','M6','M7','M8']:
            points=[r for r in read('d1761_scan_energies') if (r['subset'],r['model'])==(g,m)]
            error=mae(points,'pred_eV','DFT_eV')
            recorded=next(r for r in read('d1761_test_metrics') if (r['subset'],r['model'])==(g,m))
            assert abs(error-float(recorded['pair_MAE_eV']))<1e-6
            scan.append([name,m,len(points),error]+vals(comp[m,g],'vector_MAE_eV_A normal_MAE_eV_A in_plane_vector_MAE_eV_A'))
    extra=[]
    for r in read('extra_summary'):
        e={a['id']:float(a['ads_error']) for a in read('extra_forces') if a['model']==r['model']}
        assert abs(mean(e.values())-float(r['ads_MAE']))<1e-6
        extra.append([r['model'],e['S100_059'],e['S100_092']]+vals(r,'ads_MAE normal_MAE abs_diff'))
    epochs=read('m9_epochs')
    assert [int(r['epoch']) for r in epochs]==list(range(25))
    assert [min(epochs,key=lambda r:float(r[k]))['epoch'] for k in ['valid_loss','ads_plane_eV_A']]==['24','8']
    keys=['ads_vector_eV_A','ads_normal_eV_A','ads_plane_eV_A']
    graph=['<svg role="img" aria-label="M9 validation errors in eV per angstrom by epoch" viewBox="0 0 680 252" style="display:block;width:100%;font:14px Arial">']
    for j in range(5):
        y=205-44*j
        graph.append(f'<path d="M54 {y}H655" stroke="#d5d9db"/><text x="12" y="{y+5}">{.05+.04*j:.2f}</text>')
    for j in range(0,25,4):
        graph.append(f'<text text-anchor="middle" x="{55+25*j}" y="224">{j}</text>')
    for k,label,color,x,dash in zip(keys,['Vector','Normal','In-plane'],['#193f62','#97512e','#4e7868'],[160,303,455],['none','7 3','3 2']):
        pts=' '.join(f"{55+25*j},{205-1100*(float(r[k])-.05):.2f}" for j,r in enumerate(epochs))
        graph.append(f'<g stroke="{color}" stroke-width="2.5" stroke-dasharray="{dash}" fill="none"><polyline points="{pts}"/><path d="M{x} 11h30"/></g><text x="{x+36}" y="16">{label}</text>')
    graph.append('<text x="337" y="246">Epoch</text></svg>')
    status=read('v2_status')
    assert len({r['uid'] for r in status})==len(status)==100
    assert Counter(r['failed_stage'] for r in status)=={'':80,'nonmag':12,'spin':8}
    ready=[r for r in status if r['status']=='finished']
    assert Counter(r['species'] for r in ready)=={'Ga':33,'O':27,'GaO':20}
    comparison = '<div class="grid">'
    ceiling = max(max(row[1:3]) for row in score)
    for column, name in [(1,'SP33 · 10 frames'),(2,'SP100 · 12 frames')]:
        comparison += f'<article><h3>{name}</h3>'
        for row in score:
            color = 'On' if row[0] in ('M0','M8') else 'Off'
            comparison += f'<div class="bar"><span>{row[0]}</span><div><i class="{color}" style="width:{row[column]/ceiling*100:.3f}%"></i></div>{row[column]:.3f}</div>'
        comparison += '</article>'
    overview = '<div class="legend"><span>M0 · Pretrained</span><span>M8 · Fine-tuned</span></div>'
    top = max(vector(m,k) for m in ('M0','M8') for k in ('SP33','SP100','all'))
    for k, label in [('SP33','Original 10'),('SP100','Added 12'),('all','All 22')]:
        overview += f'<div class="subset"><span>{label}</span><div>'
        for m in ('M0','M8'):
            val=vector(m,k)
            overview += f'<div class="series {m}" aria-label="{m} {val:.3f}"><i style="width:{100*val/top:.2f}%"></i><b>{val:.3f}</b></div>'
        overview += '</div></div>'
    return dict(overview_plot=overview,comparison=comparison+'</div>',
        expanded=table('System|Model|ISPIN|Force error|Pair MAE',spin),
        seeds=table('ID|M (2)|M (0.5)|ΔE|Fy (2)|Fy (0.5)',([r['id']]+vals(r,'mag_from2 mag_from05 E05_minus_E2 Fy_from2 Fy_from05') for r in read('spin28_seed_check'))),
        early=table('Model|Adsorbate|All components|Pair MAE',history),
        transfer=table('Model|SP33|SP100|Combined|Maximum|All components',score),
        scans=table('Scan|Model|Frames|Pair MAE|Vector|Normal|In-plane',scan),
        external=table('Model|059|092|Mean|Normal|Pair error',extra),
        curve=''.join(graph),
        epoch_table=table('Epoch|Step|Validation loss|Vector|Normal|In-plane',([r['epoch'],r['step'],f"{float(r['valid_loss']):.5f}"]+vals(r,' '.join(keys)) for r in epochs if int(r['epoch']) in [0,8,10,24])))

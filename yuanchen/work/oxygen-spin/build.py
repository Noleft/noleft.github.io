"""Build the public report from reviewed CSV exports."""
from pathlib import Path
from statistics import mean,median
from itertools import combinations
from html import escape
import csv,math,os
os.chdir(Path(__file__).resolve().parent)
def read(key):
    return list(csv.DictReader(open('data/'+key+'.csv',encoding='utf-8-sig')))
E,F,O,S,P,H=map(read,['dpa4_energies','dpa4_forces','oxygen_spin9_energies','oxygen_spin9_spin9','planned','hyff_spin_spin_pairs'])
models=['DPA','HyFF']
def mae(rows,m,ref):
    errors=[float(r[m])-float(r[ref]) for r in rows]
    return mean(abs(a-b) for a,b in combinations(errors,2))
def fmt(v):
    return f'{v:.3f}' if isinstance(v,float) else escape(str(v))
def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(k)+'</th>' for k in headers.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+fmt(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def vals(r,keys):
    return [float(r[k]) for k in keys.split()]
def label(r):
    return r['id'].zfill(2)+' · '+r['site']
def index(rows):
    d={int(r['id']):r for r in rows}
    assert len(d)==len(rows)
    return d
sites=index(E)
assert index(O).keys()==index(S).keys()
for r in S:
    e=index(O)[int(r['id'])]
    assert e['site']==r['site']==sites[int(r['id'])]['site']
    assert abs(float(e['DFT2'])-float(e['DFT1'])-float(r['dE_eV']))<1e-5
for r in F:
    for m in models:
        norm=math.sqrt(sum((float(r[m+'_'+a])-float(r['DFT_'+a]))**2 for a in 'xyz'))
        assert abs(norm-float(r[m+'_err']))<1e-5
base=[]
for g in dict.fromkeys(r['species'] for r in E):
    group=[r for r in E if r['species']==g]
    for m in models:
        errors=[float(r[m+'_err']) for r in F if r['species']==g and r['ISPIN']=='1']
        assert len(errors)==len(group)*{'Ga':1,'O':1,'GaO':2,'clean':0}[g]
        base.append([g,m,len(group),len(errors),mean(errors) if errors else '—',max(errors,default='—'),mae(group,m,'DFT')])
stats=[]
for m in models:
    for i in ['1','2']:
        v=[float(r[m+i]) for r in S]
        stats.append([m,'Off' if i=='1' else 'On',mean(v),median(v),max(v),mae(O,m,'DFT'+i)])
def bars(col,title):
    limit=max(r[col] for r in stats)
    return '<article><h3>'+title+'</h3>'+''.join(f'<div class="bar"><span>{r[0]} · {r[1]}</span><div><i class="{r[1]}" style="width:{100*r[col]/limit:.3f}%"></i></div>{fmt(r[col])}</div>' for r in stats)+'</article>'
def sensitivity():
    for m in models:
        for exclude in [False,True]:
            keep=lambda r:not exclude or int(r['id'])!=30
            v=[float(r[m+'2']) for r in S if keep(r)]
            yield [m,'Except 30' if exclude else 'All',len(v),mean(v),median(v),mae(list(filter(keep,O)),m,'DFT2')]
def vector(r,m):
    return ' / '.join(f'{float(r[m+"_"+a]):.4f}' for a in 'xyz')
def oxygen():
    for r in O:
        yield [label(r)]+[float(r[k])-float(index(O)[8][k]) for k in ['DFT1','DFT2']+models]
def pairrows():
    for a,b in combinations(O,2):
        yield [a['id']+' − '+b['id']]+[float(a[k])-float(b[k]) for k in ['DFT1','DFT2']+models]
def sitechart():
    limit=max(float(r[m+'2']) for r in S for m in models)
    for r in S:
        yield '<div class="site"><strong>'+escape(label(r))+'</strong>'
        for m in models:
            v=float(r[m+'2'])
            yield f'<div class="bar"><span>{m}</span><div><i class="{m}" style="width:{v/limit*100}%"></i></div>{v:.3f}</div>'
        yield '</div>'
v08={r['source']:vals(r,'Fx Fy Fz') for r in read('oxygen_spin9_forces') if int(r['id'])==8}
res=[a-b for a,b in zip(v08['DPA'],v08['DFT2'])]
err=math.sqrt(sum(x*x for x in res))
assert abs(err-float(index(S)[8]['DPA2']))<1e-6
def triple(v):
    return '('+', '.join(f'{x:.6f}' for x in v)+')'
def gap(k):
    return float(index(O)[8][k])-float(index(O)[9][k])
def reversals(key):
    return sum((float(a[key])-float(b[key])) *
               (float(a['DFT2'])-float(b['DFT2'])) < 0
               for a,b in combinations(O,2))
def agreements(key):
    return sum((float(a[key])-float(b[key])) *
               (float(a['DFT2'])-float(b['DFT2'])) > 0
               for a,b in combinations(O,2))
fields=dict(
    flips=reversals('DFT1'),dpa_agree=agreements('DPA'),hyff_agree=agreements('HyFF'),
    force_tex=rf"""\begin{{aligned}}
    \mathbf r &= {triple(v08['DPA'])}\\
    &\quad -{triple(v08['DFT2'])}\\
    &= {triple(res)}\,\mathrm{{eV}}/\text{{Å}},\\
    \lVert\mathbf r\rVert_2 &= {err:.6f}\,\mathrm{{eV}}/\text{{Å}}.
    \end{{aligned}}""",
    energy_tex=rf"""\begin{{aligned}}
    \Delta E_{{08,09}}^{{\mathrm{{DPA}}}}&={gap('DPA'):.6f}\,\mathrm{{eV}},\\
    \Delta E_{{08,09}}^{{(2)}}&={gap('DFT2'):.6f}\,\mathrm{{eV}},\\
    |\delta_{{08,09}}|&=|{gap('DPA'):.6f}-{gap('DFT2'):.6f}|\\
    &\approx {abs(gap('DPA')-gap('DFT2')):.6f}\,\mathrm{{eV}}.
    \end{{aligned}}""",
    force_example=f"r = {triple(v08['DPA'])}<br>　− {triple(v08['DFT2'])}<br>　= {triple(res)} eV/Å<br>‖r‖₂ = {err:.6f} eV/Å",
    energy_example=f"DPA: {gap('DPA'):.6f} eV　·　DFT (2): {gap('DFT2'):.6f} eV<br>|δ₀₈,₀₉| = |{gap('DPA'):.6f} − {gap('DFT2'):.6f}| ≈ {abs(gap('DPA')-gap('DFT2')):.6f} eV",

    chart=''.join(sitechart()),
    vectors=table('O site|Source|Fx|Fy|Fz',([label(r),r['source']]+vals(r,'Fx Fy Fz') for r in read('oxygen_spin9_forces'))),
    count=len(E),paired=len(S),planned=len(P),pairs=len(O)*(len(O)-1)//2,
    plots=bars(2,'Mean force error · eV/Å')+bars(5,'Pair energy MAE · eV/cell'),
    stats=table('Model|Spin|Mean F error|Median|Maximum|Pair MAE',stats),
    sensitivity=table('Model|Sample|Sites|Mean F error|Median|Pair MAE',sensitivity()),
    base=table('System|Model|Sites|Atoms scored|Mean F error|Max F error|Pair MAE',base),
    shifts=table('Site|M (μB)|ΔE (eV)|‖ΔF‖|Angle (°)|ΔFy|DPA off|DPA on|HyFF off|HyFF on',([label(r)]+vals(r,'mag_muB dE_eV dF_norm angle_deg dFy DPA1 DPA2 HyFF1 HyFF2') for r in S)),
    oxygen=table('O site|DFT off|DFT on|DPA|HyFF',oxygen()),
    pairtable=table('Site pair|DFT off|DFT on|DPA|HyFF',pairrows()),
    energies=table('System|Site|Zero ID|DFT|DPA|HyFF',([r['species'],label(r),r['reference']]+vals(r,'DFT DPA HyFF') for r in E)),
    forces=table('System|Site|Atom|ISPIN|DFT x / y / z|DPA x / y / z|HyFF x / y / z|DPA error|HyFF error',([r['species'],label(r),r['atom'],r['ISPIN']]+[vector(r,m) for m in ['DFT']+models]+vals(r,'DPA_err HyFF_err') for r in F)),
    control=table('System|Site|Multiplicity|ISPIN|HyFF error|Angle (°)|Cell RMSE',([r['species'],label(r),r['multiplicity'],r['ISPIN']]+vals(r,'err_norm angle_deg all_force_RMSE') for r in H)),
    queue=table('Batch|Site|Initial MAGMOM',([r['batch'],label(r),r['initial_MAGMOM']] for r in P)),
    files=''.join(f'<a download href="{p}">{p.name} ↓</a>' for p in sorted(Path('data').glob('*.csv'))))
from progress import progress
fields.update(progress(read,table,vals,mae))
from string import Template
Path('index.html').write_text(Template(Path('report.html.in').read_text()).substitute(fields))

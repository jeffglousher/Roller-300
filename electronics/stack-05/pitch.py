"""Estimate the sensitivity of the unpowered hang angle to the frame revision.
Use the same masses, material proxy and pitch convention as S03.
"""
from package05 import *
from assess import moment

def run():
    metrics=S3/'metrics.json'
    base=load(metrics)['balance']['K22']['masses_g_x_z']
    del base['K22 carrier']
    cases={}
    sources=[ref(metrics),ref(S3/'assess.py'),ref(Path(__file__))]
    for name,d in [('S04',D4),('S05',D5)]:
        a=load(d/'assembly.json')
        s=load(d/'slices.json')['grams'][name+' assembly Z down']
        sources.extend([ref(d/'assembly.json'),ref(d/'slices.json')])
        x,_,z=a['slot']['xyz_mm']
        m=base|{'Lower frame':[s['grams'],x,z]}
        cases[name]=dict(masses_g_x_z=m,nominal=moment(m),seconds=s['seconds'],
            board_grams={str(g):moment(m|{'G':[g,73,95]}) for g in [25,35,45]})
    old,new=cases.values()
    r=dict(cases=cases,sources=sources,
      material_g=round(old['masses_g_x_z']['Lower frame'][0]-new['masses_g_x_z']['Lower frame'][0],3),
      seconds_saved=round(old['seconds']-new['seconds']),
      estimated_dock_shift_mm=round(new['nominal']['rear_dz_mm']-old['nominal']['rear_dz_mm'],2),
      caveat='Sensitivity only. S03 assumptions, slice mass including brim, solid centroid and no dynamic loads. Measure the complete robot.')
    print(old['nominal'],new['nominal'],new['board_grams'])
    save(D5/'balance.json',r)

if __name__=='__main__':run()

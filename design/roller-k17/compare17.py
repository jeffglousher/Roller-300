"""Reslice the exact previous lid at the same bed location as K17."""
from web17 import K16,BASE,load,sys,D
import plates17 as job

def stock():
    return load(K16/'lands/build.json')['parts']

def main():
    assert __debug__ and sys.argv[1:] in ([],['--build'])
    assert stock()['six']['step']==BASE['files']['cap']
    job.JOBS={'baseline':[('six',128,128)]}
    job.stock=stock
    job.run('baseline',bool(sys.argv[1:]))
    data=load(D/'baseline/verified.json')
    old=data['job']
    new=load(D/'upper/verified.json')['job']
    assert old['settings']==new['settings']
    assert old['paths']['order'][0]['stl']==stock()['six']['stl']
    assert old['paths']['order'][0]['center_mm']==new['paths']['order'][0]['center_mm']
    assert old['paths']['order'][0]['pose']==new['paths']['order'][0]['pose']
    print('savings',[(k,old[k]-new[k],100*(old[k]-new[k])/old[k])for k in ['grams','seconds','estimated_USD']])
if __name__=='__main__':main()

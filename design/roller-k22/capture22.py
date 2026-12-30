"""Finish missing views after the first private desktop changed publication during refresh."""
from carrier22 import *
if __name__=='__main__':
    f=D/'review'
    prior=load(f/'reopen.json')
    r=load(f/'views.json')
    assert prior['model']==r['model'] and prior['views_match'] and prior['reopen']['error_count']==0
    for v in prior['captures']:read(v['photo'])
    read(r['model'])
    follow=D/'finish'
    follow.mkdir()
    save(follow/'views.json',dict(features=r['features'],model=r['model'],first=ref(f/'reopen.json'),script=ref(Path(__file__))))
    show(ROOT/r['model']['path'],follow,[(29,'installed'),(40,'pull'),(30,'wheels')])

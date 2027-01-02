"""Run the frozen comparison and the bench CLI on measured nominal geometry."""
import csv
from io import StringIO
import json
from pathlib import Path
import subprocess

D=Path(__file__).resolve().parent
REVIEW=D/'review'
OLD=REVIEW/'before'


def compare(exe, edges):
    raw = subprocess.check_output([exe, ','.join(map(str, edges))], text=True, cwd=exe.parent)
    print(raw, flush=True)
    tests={}
    for row in raw.splitlines():
        name,*values=row.split()
        if name in ('mixed','established'):
            keys='cases old_wrong_cases new_wrong_cases old_wrong_samples new_wrong_samples held_wrong_samples not_recovered'
        else:
            keys='possible old_reported new_reported old_wrong new_wrong matched old_rpm_mae new_rpm_mae polls old_angle_mae new_projection_mae'
        assert len(values)==len(keys.split())
        r={k:float(v) if '.' in v else int(v) for k,v in zip(keys.split(),values)}
        if name in ('mixed','established'):
            assert r['new_wrong_cases'] < r['old_wrong_cases']
            assert r['new_wrong_samples'] < r['old_wrong_samples']
            assert r['held_wrong_samples']==r['not_recovered']==0
        else:
            assert r['new_wrong']==0 and r['new_reported']>=r['old_reported']*.96
            assert r['new_rpm_mae']<r['old_rpm_mae']
            assert r['polls'] and r['new_projection_mae']<r['old_angle_mae']
        tests[name]=r
    assert set(tests)=={'steady','ramp','hard','offset','mixed','established'}
    return tests


def windows(exe, edges):
    # Every starting edge and direction on the left wheel, with monotonic resets.
    # Check onset, selected angles and invariance to three nominal speeds.
    results=[]
    for rpm in (5,30,60):
        rows=['ns,side,event,seq']
        truth=[]
        seq=0
        for d in (-1,1):
            for start in range(48):
                now=(seq+1)*1_000_000_000
                rows.append(f'{now-1},L,reset,')
                elapsed=0.
                for k in range(9):
                    i=(start+d*k)%48
                    t=now+round(1e9*elapsed/(6*rpm))
                    level='white' if ((i%2==0)==(d==1)) else 'black'
                    rows.append(f'{t},L,{level},{seq}')
                    seq+=1
                    gap=((edges[(i+d)%48]-edges[i])*d)%360
                    if k==0:partial=((edges[i]-edges[(i-d)%48])*d)%360
                    truth.append((d,i,elapsed,partial))
                    elapsed+=gap
        output=subprocess.run([exe],cwd=exe.parent,input='\n'.join(rows)+'\n',text=True,
                              stdout=subprocess.PIPE,check=True).stdout
        events=[v for v in csv.DictReader(StringIO(output)) if v['last_ns']]
        assert len(events)==len(truth)
        lookup=[]
        limits=[0.,0.]
        for base in range(0,len(events),9):
            direction=lock=None
            for k in range(9):
                v=events[base+k]
                d,i,arc,partial=truth[base+k]
                assert bool(v['direction'])==bool(v['rpm'])==bool(v['angle_deg'])
                sign=v['direction'] or v['direction_hint']
                if sign:
                    assert sign==('forward' if d==-1 else 'reverse')
                    if direction is None:
                        direction=k
                        limits[0]=max(limits[0],partial+arc)
                if v['rpm']:
                    assert float(v['rpm'])==-d*rpm
                    assert float(v['angle_deg'])==(-edges[i])%360
                    if lock is None:
                        lock=k
                        limits[1]=max(limits[1],partial+arc)
            assert 4<=direction<=lock and 5<=lock<=8
            lookup.append([direction,lock])
        results.append(dict(lookup=lookup,maximum_degrees_from_arbitrary_start=limits))
    assert results[0]==results[1]==results[2]
    return results[0]


def cli_tests(exe):
    demo=(REVIEW/'demo.csv').read_text(encoding='utf8').splitlines()
    def check(args,rows,ok,contains):
        reply=subprocess.run([exe,*args.split()],cwd=exe.parent,input='\n'.join(rows)+'\n',
                             text=True,capture_output=True)
        assert (reply.returncode==0)==ok and contains in reply.stdout+reply.stderr,reply
    check('--check R forward',demo,True,'1.00 turns')
    check('--check R reverse',demo,False,'opposite direction')
    check('--check R forward',demo[:20]+demo[21:],False,'Row 21')
    check('--check R forward',demo[:-1],False,'at least 49')
    check('--check R coupon',demo[:9],True,'4 white pulses')
    check('--check R coupon',demo[:8],False,'8 edges')
    check('--check R coupon',demo[1:9][::-1],False,'polarity')
    check('--trace R',demo[:9]+['300000000,R,hold,','310000000,R,poll,'],True,'Held')
    check('--trace R',demo+['2100000000,R,poll,'],True,'Quiet')
    check('--trace R',['123,R,white,abc'],False,'per-line sequence')
    return 10


def verify_review(edges,build,replay,register):
    frozen=register(OLD/'verification.json')
    for path in sorted(OLD.iterdir()):
        if path.name in ('verification.json','README.md'): continue
        row=next(r for r in frozen['files'] if r['path'].endswith('/coded/'+path.name))
        import hashlib
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
        register(path)
    assert frozen['angles']==edges
    for p in (REVIEW/'compare.rs',REVIEW/'demo.csv',D/'measure.cmd',D/'review.html'):
        register(p)
    exe=replay.parent/'compare.exe'
    build('review/compare.rs',exe)
    w=windows(replay,edges)
    html=(D/'review.html').read_text(encoding='utf8')
    for tag,value in [('edges',edges),('windows',w['lookup'])]:
        assert json.loads(html.split('const '+tag+'=')[1].split(';')[0])==value
    values=compare(exe,edges)
    chart=(REVIEW/'comparison.html').read_text(encoding='utf8')
    assert json.loads(chart.split('const data=')[1].split(';')[0])==values
    register(REVIEW/'comparison.html')
    return dict(windows=w,bench_checks=cli_tests(replay),comparison=values,
                challenge=review_examples(build,replay,edges))


def review_examples(build,replay,edges):
    old=replay.parent/'old.exe'
    build('review/before/replay.rs',old)
    lines=['ns,side,event,seq']
    def add(times,white):
        base=len(lines)*1_000_000_000
        lines.append(f'{base-1},R,reset,')
        for i,time in enumerate(times):
            color='white' if (i%2==0)==white else 'black'
            lines.append(f'{base+time},R,{color},{i}')
    add([0,25000000,86111111,125000000,160000000,198888889],True)
    add([round((edges[16+k]-edges[16]+1.2*(k%2))*1e9/180) for k in range(6)],True)
    for d in [-1,1]:
        for i in range(48):
            add([round(((edges[(i+d*k)%48]-edges[i])*d%360)*1e9/180) for k in range(6)],
                (i%2==0)!=(d==1))
    def run(binary):
        resp=subprocess.run([binary],input='\n'.join(lines)+'\n',capture_output=True,text=True,
                            cwd=binary.parent,check=True)
        rows=list(csv.DictReader(StringIO(resp.stdout)))
        assert len(rows)==98*7
        return rows
    a,b=run(old),run(replay)
    assert a[6]['direction']=='forward' and float(a[6]['angle_deg'])==187
    assert a[13]['direction']=='reverse' and float(a[13]['angle_deg'])==29.5
    assert sum(bool(r['rpm']) for r in a[14:])==44
    assert all(not (r['rpm'] or r['angle_deg'] or r['direction']) for r in b)
    return dict(inverted_windows=96,old_inverted_locks=44,new_inverted_locks=0,
                mixed_and_bias_false_position_rejected=True)

"""Local X2D preflight for the four existing DS10 source-derived coupons."""
import json
from pathlib import Path
import tempfile
import zipfile

from slice_review import INSTALL, PLANS, STUDY, WORK, read_ref, run_one, sha


def main():
    result_path=WORK/'coupon-slicer-review.json'
    assert not result_path.exists()
    registry=json.loads((STUDY/'DS10-export-register.json').read_text())
    archive_ref=registry['receiving_coupons']
    read_ref(archive_ref)
    result={'physical_release':False,'archive':archive_ref,'rows':[]}
    members={
        'C47-actual-seat':('C47-seat-ID47p2.stl','assembly Z up'),
        'C30-actual-30mm-journal':('C30-journal-D29p8.stl','assembly Z up'),
        'CJ1-keyed-nut-and-washer-well':('CJ1-keyed-nut-washer-well.stl','assembly Z down'),
        'CJ2-mating-housing-fin':('CJ2-housing-mating-fin.stl','outboard down'),
    }
    with zipfile.ZipFile(STUDY/'native/DS10-receiving-coupon-native-exports.zip') as archive:
        for title,(member,orientation) in members.items():
            raw=archive.read(member)
            ref={'archive':archive_ref,'member':member,'bytes':len(raw),'sha256':sha(raw)}
            PLANS[title]=(orientation,True)
            with tempfile.TemporaryDirectory(prefix='coupon-',dir=WORK) as temp:
                folder=Path(temp).resolve()
                assert folder.parent==WORK.resolve()
                try:
                    row=run_one(title,ref,folder,INSTALL/'bambu-studio.exe')
                except Exception as exc:
                    row={'role':title,'status':'inspection error','error':repr(exc),'source':ref}
                result['rows'].append(row)
                print(title,row['status'],row.get('error'),row.get('plate_metadata',{}).get('weight'),flush=True)
    result['complete']=len(result['rows'])==4 and all(r['status']=='sliced' for r in result['rows'])
    result['coupon_limits']='The 8.5 mm seat coupon checks radial diameter and shrinkage locally. It omits the outboard ledge and full housing bridges, so its success cannot qualify the housing.'
    result_path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()

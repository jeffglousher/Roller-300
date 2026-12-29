"""Short exact thread cuts. PETG, same axes and same plate contact as K4 when possible."""
from parts4 import *
def trial(a,export,r):
    for key in ('nut','receiver'):
        ref4=selected4()[key]
        r['inputs'].append(ref4)
        read(ref4)
        b=a.import_ref('K4 '+key,ROOT/ref4['path'])
        if key=='nut':
            a.combine(b,a.ring('Local grip',34,0,128,147),'intersect')
            export('thread-ring',b)
        else:
            a.combine(b,a.ring('Sample length',16,0,122.5,147),'intersect')
            a.combine(b,a.ring('Sample base',26,0,119.5,123.5))
            export('thread-stud',b,'inboard down')
if __name__=='__main__':build(trial)

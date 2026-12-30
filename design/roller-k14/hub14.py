from k14 import *

def socket(a,export,r):
    tool=square(a,'21 mm input',6,4.5,57,69.95)
    bevel(a,tool,69.95,3.2)
    b=old(a,r,'receiver')
    a.combine(b,tool,'cut')
    export('receiver',b,'inboard down')

if __name__=='__main__':build('hub',socket)

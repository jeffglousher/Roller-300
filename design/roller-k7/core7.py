"""Test and reuse the actual K7 thread pair."""
from base7 import *
def make(a,export,r):
    export('thread',male(a),'inboard down')
    export('nut',female(a,PHASE))
if __name__=='__main__':build7(make)

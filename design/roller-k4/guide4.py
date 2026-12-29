"""Temporary assembly guide. Mark the full-diameter end at the receiver before use."""
from parts4 import *
def make(a,export,r):
    guide=turn(a,'Bearing pilot',[(7.2,89),(16.8,89),(17.4,89.6),(17.4,141.4),
                                  (16.8,142),(14,142),(14,101),(6.6,93.6),(6.6,89.6)])
    export('pilot',guide,'inboard down')
if __name__=='__main__':build(make)

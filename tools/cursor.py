"""The traveller: a cursor folded from paper, pointing right. usage: cursor.py out-prefix"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
for i,(a,b) in enumerate((('#f2705a','#c9463c'),('#f7b14e','#d9852f'),('#63b58a','#3b8a69'),('#a58be6','#7a5fc4'),('#6cb4ea','#3f85c4'),('#f6bccb','#dd8fa6'))):
    fresh(); s=new(480,480,64); T,L,R_,N=(1,0,0),(-.78,.62,.0),(-.78,-.62,.0),(-.42,0,.34)
    def facet(p,c):
        o=mesh('f',p,[(0,1,2)],paint(c,.75,vary=.05,scale=3)); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.02
    facet((T,L,N),a); facet((T,N,R_),b)
    for p in ((T,L),(L,N),(N,R_),(R_,T)): rod(p[0],p[1],.02,paint('#fff3e0'))
    rod(T,N,.012,paint('#fff3e0')); light('SUN',(-2,4,5),(0,0,0),3.1,'#fff0dc',.1); air('#cdb6cc',.75); camera((0,0,6),(0,0,0),88); shoot(f'{sys.argv[1]}{i}.png',True)

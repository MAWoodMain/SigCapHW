import cadquery as c,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from pathlib import Path
O=Path(__file__).with_name('generated')
fig=plt.figure(figsize=(15,10),facecolor='#f4f6f8')
ax=fig.add_subplot(221,projection='3d');ax.set_title('Open tray + separate endcaps',loc='left',fontsize=14,pad=12)
colors={'base':'#587d92','lid':'#b6c9d3','mains_endcap':'#dc9d58','signal_endcap':'#6eacaa','inlet_mounting_frame':'#b68b61'}
def draw(ax,shape,color,shift=(0,0,0)):
 v,f=shape.val().tessellate(.15,.2);v=np.array([x.toTuple() for x in v])+np.array(shift);f=np.array(f)
 from matplotlib.colors import to_rgb
 tri=v[f];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
 light=.55+.45*np.abs(normal @ np.array([.25,.45,.86]));cols=np.clip(np.array(to_rgb(color))[None,:]*light[:,None],0,1)
 poly=Poly3DCollection(tri,facecolors=cols,edgecolors='none',linewidths=0);ax.add_collection3d(poly)
for n in ['base','mains_endcap','signal_endcap','inlet_mounting_frame']:
 draw(ax,c.importers.importStep(str(O/(n+'.step'))),colors[n],(-13,0,0) if n=='mains_endcap' else (13,0,0) if n=='signal_endcap' else (-7,0,0) if n=='inlet_mounting_frame' else (0,0,0))
ax.set(xlim=(-20,183),ylim=(-10,130),zlim=(0,65));ax.set_box_aspect((203,140,65));ax.view_init(32,-47);ax.set_axis_off()
ax=fig.add_subplot(222,projection='3d');ax.set_title('Lid, underside + M3 fixings',loc='left',fontsize=14,pad=12)
draw(ax,c.importers.importStep(str(O/'lid.step')),colors['lid']);ax.set(xlim=(0,160),ylim=(-8,128),zlim=(50,65));ax.set_box_aspect((160,136,30));ax.view_init(45,-55);ax.set_axis_off()
# True 2D silhouette from end-panel mesh triangles, shown from outside.
for pos,name,title in [(223,'mains_endcap','Mains faceplate — separate inlet frame'),(224,'signal_endcap','Signal end — BNC, USB, RST, BOOT')]:
 ax=fig.add_subplot(pos);p=c.importers.importStep(str(O/(name+'.step')));v,f=p.val().tessellate(.05,.1);v=np.array([x.toTuple() for x in v]);f=np.array(f)
 from matplotlib.collections import PolyCollection
 ysign=-1 if name=='mains_endcap' else 1
 ax.add_collection(PolyCollection(np.stack((ysign*v[f,1],v[f,2]),axis=-1),facecolors=colors[name],edgecolors='none',linewidths=0))
 ax.set_xlim((-10,130) if ysign==1 else (-130,10));ax.set_ylim(-2,59);ax.set_aspect('equal');ax.set_title(title,loc='left',fontsize=14);ax.axis('off')
 # Draw actual raised geometry on top of the silhouette, without overlay labels.
 mask=np.all(v[f,0] < -2.91,axis=1) if name=='mains_endcap' else np.all(v[f,0] > 163.11,axis=1)
 from matplotlib.colors import to_rgb
 relief=np.array(to_rgb(colors[name]))*.65
 ax.add_collection(PolyCollection(np.stack((ysign*v[f[mask],1],v[f[mask],2]),axis=-1),facecolors=relief,edgecolors='none'))
 ax.text(60 if ysign==1 else -60,-1,'136 mm wide × 55 mm high',ha='center',va='top',fontsize=10)
fig.suptitle('SigCap REV A · H2D printable enclosure',x=.04,ha='left',fontsize=24,fontweight='bold',color='#253442')
fig.text(.04,.915,'Fit prototype • assembled 166 × 136 × 55 mm • captive M3 nuts • five printed enclosure parts',fontsize=12,color='#526779')
fig.text(.04,.02,'Actual 0.6 mm raised markings shown with shading; print in one material. Fit and mains safety still require validation.',fontsize=10,color='#526779')
fig.subplots_adjust(top=.86,bottom=.08,hspace=.25,wspace=.18);fig.savefig(O/'preview.png',dpi=160)

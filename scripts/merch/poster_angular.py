# Poster grape (73x73 beads, glow, navy ground) with the angular leaves of the ministeck grape.
import re, math, statistics, os
R='/Users/petervanrhoon/Desktop/Builds/BrandguideNWFA'
exec(open(R+'/scripts/merch/build.py').read().split("# ---------- 2. renderers")[0])   # GRAPE, GW, GH
src=open(R+'/logos-/goodjuice-marks/goodjuice-grapes-umbrella.svg').read()
P=13.695; PY=13.89   # columns and rows have different pitch in the source
rects=re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="([\d.]+)" fill="#([0-9a-f]{6})"(?: opacity="([\d.]+)")?/>',src)
cells={}; i=0
while i<len(rects)-1:
    a,b=rects[i],rects[i+1]
    if abs(float(a[2])-12.47)<.3 and abs(float(b[2])-9.47)<.3:
        ci=round((float(a[0])-.62)/P); cj=round((float(a[1])-.62)/PY)
        cells[(ci,cj)]=(a[5],b[5],b[6] or '1'); i+=2
    else: i+=1
N=73; NR=72; cx=36.5; cy=36.0
BX0,BX1,BY0,BY1=15,59,7,62        # block that held the original grape
OX,OY=19,10                       # where the new grape sits
# radial background profile from cells outside the block
prof={}
for (ci,cj),v in cells.items():
    if BX0<=ci<BX1 and BY0<=cj<BY1: continue
    prof.setdefault(round(math.hypot(ci+.5-cx,cj+.5-cy)),[]).append(v)
def bg(ci,cj):
    d=round(math.hypot(ci+.5-cx,cj+.5-cy))
    k=min(prof,key=lambda x:abs(x-d)) if d>=min(prof) else None
    if k is None or d<min(prof): return ('f3c516','ffff52','0.45')
    return max(set(prof[k]),key=prof[k].count)
NAVY=('143b70','5077ac','0.45'); GOLD=('f1c519','ffff52','0.45'); GRN=('37a609','73e245','0.45'); WHT=('ffffff','ffffff','0.45')
new=dict(cells)
for cj in range(BY0,BY1):
    for ci in range(BX0,BX1):
        new[(ci,cj)]=bg(ci,cj)
for (gx,gy),v in GRAPE.items():
    new[(gx+OX,gy+OY)]={'n':NAVY,'y':GOLD,'g':GRN}[v]
# one white glint per berry, upper left, like the original
seen=set()
for (gx,gy),v in GRAPE.items():
    if v!='y' or gy<12: continue
    # berry anchor = top-left gold cell with gold to right and below, not seen
    if GRAPE.get((gx-1,gy))!='y' and GRAPE.get((gx,gy-1))!='y' and GRAPE.get((gx+1,gy))=='y':
        new[(gx+OX+1,gy+OY+1)]=WHT
out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000" shape-rendering="geometricPrecision">']
for cj in range(NR):
    for ci in range(N):
        v=new.get((ci,cj))
        if not v: continue
        x=.62+ci*P; y=.62+cj*PY
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="12.47" height="12.64" rx="2.19" fill="#{v[0]}"/><rect x="{x+1.5:.2f}" y="{y+1.52:.2f}" width="9.47" height="3.54" rx="1.32" fill="#{v[1]}" opacity="{v[2]}"/>')
out.append('</svg>')
# the original paints a navy field first; keep it as the base
open(R+'/merch/grape-poster-angular.svg','w').write('<rect width="1000" height="1000" fill="#0c1022"/>'.join([out[0],''.join(out[1:])]))
print(len(cells),len(new))

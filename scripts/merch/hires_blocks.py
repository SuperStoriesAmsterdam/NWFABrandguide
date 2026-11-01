import os
R='/Users/petervanrhoon/Desktop/Builds/BrandguideNWFA'
os.chdir(R+'/merch-print')
exec(open(R+'/scripts/merch/build.py').read().split("# ---------- 3. garments")[0])
out={}
for name,kind,mode in (('disc','badge','light'),('grape','grape','light')):
    body,W,H=mark('bead',kind,mode)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>'
    open(f'blokjes-{name}.svg','w').write(svg); out[name]=(svg,W,H)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for name,(svg,W,H) in out.items():
        w=6000; h=round(6000*H/W)
        pg=b.new_page(viewport={'width':w,'height':h})
        pg.set_content('<body style="margin:0;background:transparent">'+svg.replace('<svg ',f'<svg style="width:{w}px;height:{h}px;display:block" ',1)+'</body>')
        pg.screenshot(path=f'blokjes-{name}-6000.png',omit_background=True,clip={'x':0,'y':0,'width':w,'height':h}); pg.close()
    b.close()

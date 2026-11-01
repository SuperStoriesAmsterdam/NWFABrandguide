import os
R='/Users/petervanrhoon/Desktop/Builds/BrandguideNWFA'
os.chdir(R+'/merch-print')
exec(open(R+'/scripts/merch/build.py').read().split("# ---------- 3. garments")[0])
CHURCH,CW,CH=church_cells(120)   # print master: finer grid than the 64 used on the merch mockups
out={}
for name,kind in (('church','church'),('grape-disc','badge')):
    body,W,H=mark('mini',kind,'dark')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 {W+2} {H+2}" width="{W+2}" height="{H+2}">{body}</svg>'
    open(f'ministeck-{name}.svg','w').write(svg); out[name]=svg
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for name,svg in out.items():
        pg=b.new_page(viewport={'width':6000,'height':6000})
        pg.set_content('<body style="margin:0;background:transparent">'+svg.replace('width="','data-w="',1).replace('height="','data-h="',1).replace('<svg ','<svg style="width:6000px;height:6000px;display:block" ',1)+'</body>')
        pg.screenshot(path=f'ministeck-{name}-6000.png',omit_background=True,clip={'x':0,'y':0,'width':6000,'height':6000}); pg.close()
    b.close()

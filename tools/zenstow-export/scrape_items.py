import subprocess, xml.etree.ElementTree as E, json, re, time, sys
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout
def page(i):
    sh("adb shell uiautomator dump /sdcard/ui.xml"); f=f"items-page-{i:03d}.xml"; sh(f"adb pull /sdcard/ui.xml {f}")
    out=[]
    for n in E.parse(f).iter('node'):
        t=n.get('text') or n.get('content-desc') or ''
        m=re.match(r'^(.*)\n (.*?) > \n (.*)\nx(\d+)$', t, re.S)
        if m:
            y2=int(re.findall(r'\d+',n.get('bounds'))[3]); y1=int(re.findall(r'\d+',n.get('bounds'))[1])
            if y2-y1<150: continue  # partially visible row, skip
            out.append((m[1].strip(), m[2].strip(), m[3].strip(), int(m[4])))
    return out
items=[]; prev=None
for i in range(1,400):
    p=page(i)
    if p==prev: break
    k=min(len(items),len(p))
    while k>0 and items[-k:]!=p[:k]: k-=1
    if k==0 and items and p:
        print("WARN no overlap at page",i, file=sys.stderr)
    items+=p[k:]; prev=p
    sh("adb shell input swipe 540 1900 540 1000 600"); time.sleep(1.2)
json.dump([dict(name=a,room=b,container=c,qty=d) for a,b,c,d in items], open('items.json','w'), indent=1)
print(len(items),"items,",i,"pages")

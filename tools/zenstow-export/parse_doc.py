import re, json, csv, sys
text = open(sys.argv[1]).read()
ROOM = "Kitchen"
out=[]; cont=None
for raw in text.split("\n"):
    line=raw.strip()
    if not line: continue
    h=re.match(r'^(Bottom drawer|Drawer)\s*(?:x)?\s*(\d+)$', line, re.I)
    if h:
        cont=f"{'Bottom drawer' if h[1].lower().startswith('bottom') else 'Drawer'} {h[2]}"; continue
    name, qty, note = line, 1, ""
    m=re.match(r'^(.*?)\s*(?:-|x)\s*(\d+)\s*(packets?)?$', line, re.I)        # "Rice - 3", "Pasta x2", "Noodles x2 packet"
    if m and m[1]: name, qty = m[1], int(m[2])
    else:
        m=re.match(r'^(.*?)\s+-\s+(.+)$', line)                              # "Coffee beans - 550g", "Whey protein - opened"
        if m: name, note = m[1], m[2]
    out.append(dict(room=ROOM, container=cont, name=name.strip(), qty=qty, note=note.strip()))
json.dump(out, open('pantry-items.json','w'), indent=1)
with open('pantry-items.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['room','container','name','qty','note']); w.writeheader(); w.writerows(out)
for r in out: print(f"{r['container']:15} {r['name']:36} {r['qty']:2} {r['note']}")
print(len(out),"items")

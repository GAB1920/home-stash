# Turns web/index.html into the phone app's offline page (android/assets/index.html).
# If data/seed.json exists (it is git-ignored), the app starts with those items;
# otherwise it starts empty and you add or import items in the app.
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'web' / 'index.html').read_text()
seed_file = root / 'data' / 'seed.json'
seed = json.loads(seed_file.read_text()) if seed_file.exists() else []

def must_replace(s, old, new):
    assert s.count(old) == 1, f'expected exactly one: {old[:50]}'
    return s.replace(old, new)

# Save exports through the app into Downloads.
src = must_replace(src, "async function download(filename,text,type){",
  "async function download(filename,text,type){\n  if(window.HomeStashApp){HomeStashApp.saveFile(filename,text,type);return}")
# Phone back button: close a dialog, clear search, or go up one level before leaving the app.
src = must_replace(src, "boot();\n</script>", """window.appBack=function(){
  const open=[...document.querySelectorAll('dialog')].find(d=>d.open);
  if(open){open.close('cancel');return true}
  if($('#search').value){$('#search').value='';render();return true}
  if(route.container){go(route.room);return true}
  if(route.room){go();return true}
  return false};
boot();
</script>""")
head = ('<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<style>html,body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>'
        '</head><body>')
seed_js = '<script>window.SEED=' + json.dumps(seed, ensure_ascii=False).replace('<', '\\u003c') + ';</script>\n'
out_dir = root / 'android' / 'assets'
out_dir.mkdir(exist_ok=True)
(out_dir / 'index.html').write_text(head + seed_js + src + '</body></html>')
print(f'android/assets/index.html written with {len(seed)} starting items')

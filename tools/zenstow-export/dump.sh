#!/bin/bash
# usage: dump.sh outfile.xml  -> dumps screen and prints text nodes
adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 && adb pull /sdcard/ui.xml "$1" >/dev/null 2>&1
python3 -c "
import xml.etree.ElementTree as E,sys
for n in E.parse(sys.argv[1]).iter('node'):
  t=n.get('text') or n.get('content-desc')
  c=n.get('clickable')=='true'
  if t or c: print(repr(t), n.get('class').split('.')[-1], n.get('resource-id').split('/')[-1], n.get('bounds'), 'CLICK' if c else '', 'SCROLL' if n.get('scrollable')=='true' else '')
" "$1"

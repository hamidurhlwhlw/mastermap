from pathlib import Path
import xml.etree.ElementTree as ET
p=Path(__file__).resolve().parents[1]
ET.parse(p/'app/src/main/AndroidManifest.xml')
s=(p/'app/src/main/assets/index.html').read_text()
assert 'REAL_QS' in s and 'DOMContentLoaded' in s
assert 'android.permission.INTERNET' not in (p/'app/src/main/AndroidManifest.xml').read_text()
assert (p/'app/src/main/res/drawable-nodpi/app_icon.png').is_file()
assert 'shouldInterceptRequest' in (p/'app/src/main/java/bd/shobdokosh/offline/MainActivity.java').read_text()
print('PASS: XML, bundled app, offline permission policy, icon, local asset interception')

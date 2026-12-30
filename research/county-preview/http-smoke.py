from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.request import urlopen
from functools import partial
from threading import Thread
import json,sys,tempfile,shutil
src=Path(sys.argv[1]).resolve()
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with tempfile.TemporaryDirectory() as t:
    shutil.copytree(src,Path(t)/'ssf')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=t))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        root=f'http://127.0.0.1:{server.server_port}/ssf/'
        data=json.loads((src/'assets/county-directory.js').read_text().removeprefix('window.SSFCountyDirectory=').removesuffix(';'))
        for p in ['START.html','explore-map.html?country=US&state=FL','assets/status.js','assets/status.css','assets/county-index.js','assets/county-page.js','assets/county-directory.js','assets/county-editions.js','review.html','find-help.html?area=volusia']+['find-help.html?area=fl-'+g for g in data]+['county.html?state=FL&county='+g for g in data]:
            with urlopen(root+p,timeout=3) as r:assert r.status==200 and r.read(),p
        print('HTTP project-subpath smoke passed for all 67 county URLs and key assets; no browser rendering.')
    finally:server.shutdown();server.server_close()

from cfg import *
from pathlib import Path
import concurrent.futures,subprocess,sys
obj=Path('../obj');obj.mkdir(exist_ok=True)
files=[Path(o[o[k]['fileRef']]['path']).name for b in t['buildPhases'] if o[b]['isa']=='PBXSourcesBuildPhase' for k in o[b]['files'] if 'fileRef' in o[k]]
allp=[f for d in ('itlwm','itl80211','include','AirportItlwm') for f in Path(d).rglob('*') if f.is_file()]
def build(n):
 src,=[f for f in allp if f.name==n]
 out=obj/(n+'.o')
 if out.exists() and out.stat().st_mtime>max(src.stat().st_mtime,Path('../cc.sh').stat().st_mtime) and not sys.argv[1:]:return 0
 with (obj/(n+'.log')).open('w') as log:
  return subprocess.call(['bash','../cc.sh','-c',str(src),'-o',str(out)],stdout=log,stderr=log)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 errors=sum(pool.map(build,sys.argv[1:] or files));print(len(files),'total',errors,'failures');sys.exit(bool(errors))

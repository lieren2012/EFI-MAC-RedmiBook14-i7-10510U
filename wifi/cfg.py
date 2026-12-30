import json
p=json.load(open('../project.json'));o=p['objects'];project=o[p['rootObject']];t=next(u for u in o.values() if u['isa']=='PBXNativeTarget' and u['name']=='AirportItlwm-Tahoe')
def cfg(x):return next(o[k]['buildSettings'] for k in o[x['buildConfigurationList']]['buildConfigurations'] if o[k]['name']=='Release')
c={**cfg(project),**cfg(t)}
if __name__=='__main__':
 for k,v in c.items():
  if any(i in k for i in ('GCC','OTHER','SEARCH','VERSION','DEPLOYMENT','LANGUAGE','MODULE','PREFIX','INFO','LINK','SDK','OPTIMIZATION')) and 'WARN' not in k:print(k,v)
 for b in t['buildPhases']:
  print(o[b]['isa'],len(o[b].get('files',[])),o[b].get('shellScript','')[:160])

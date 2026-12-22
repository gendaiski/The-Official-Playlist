"""Optional VFS-only storage adaptation: preserve image files and runtime config.
Use only on the isolated evaluation host. Original release tags remain in compose.yml.
"""
import hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parent
images=['ghcr.io/libretime/libretime-worker:4.5.0','rabbitmq:3.13-alpine','ghcr.io/libretime/icecast:2.4.4','postgres:15','ghcr.io/libretime/libretime-nginx:4.5.0','ghcr.io/libretime/libretime-api:4.5.0','ghcr.io/libretime/libretime-analyzer:4.5.0','ghcr.io/libretime/libretime-legacy:4.5.0','ghcr.io/libretime/libretime-playout:4.5.0']
records=json.loads((ROOT/'private'/'image-provenance.json').read_text()) if (ROOT/'private'/'image-provenance.json').exists() else []
for src in images:
 dst='local/evaluation-'+src.rsplit('/',1)[-1]
 if subprocess.run(['docker','image','inspect',dst],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:continue
 if subprocess.run(['docker','image','inspect',src],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:subprocess.run(['docker','pull',src],check=True,stdout=subprocess.DEVNULL)
 info=json.loads(subprocess.check_output(['docker','image','inspect',src]))[0];c=info['Config'];changes=[]
 for field in ['Entrypoint','Cmd','Shell','Volumes']:
  if c.get(field):changes += ['--change',{'Entrypoint':'ENTRYPOINT','Cmd':'CMD','Shell':'SHELL','Volumes':'VOLUME'}[field]+' '+json.dumps(list(c[field]) if field=='Volumes' else c[field])]
 for field,instruction in [('User','USER'),('WorkingDir','WORKDIR'),('StopSignal','STOPSIGNAL')]:
  if c.get(field):changes += ['--change',instruction+' '+c[field]]
 for item in c.get('Env') or []:
  k,v=item.split('=',1);changes+=['--change','ENV '+k+'='+json.dumps(v).replace('\\t','\t')]
 for k,v in (c.get('Labels') or {}).items():changes+=['--change','LABEL '+json.dumps(k)+'='+json.dumps(v).replace('\\t','\t')]
 for port in c.get('ExposedPorts') or {}:changes+=['--change','EXPOSE '+port]
 hc=c.get('Healthcheck')
 if hc:
  if hc['Test'][0]=='NONE':line='HEALTHCHECK NONE'
  else:
   options=[]
   for k,arg in [('Interval','interval'),('Timeout','timeout'),('StartPeriod','start-period'),('StartInterval','start-interval')]:
    if hc.get(k):options.append('--'+arg+'='+str(hc[k])+'ns')
   if hc.get('Retries'):options.append('--retries='+str(hc['Retries']))
   test=json.dumps(hc['Test'][1:]) if hc['Test'][0]=='CMD' else hc['Test'][1]
   line='HEALTHCHECK '+' '.join(options)+' CMD '+test
  changes+=['--change',line]
 cid=subprocess.check_output(['docker','create',src],text=True).strip()
 try:
  export=subprocess.Popen(['docker','export',cid],stdout=subprocess.PIPE)
  result=subprocess.run(['docker','import',*changes,'-',dst],stdin=export.stdout,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);export.stdout.close();assert export.wait()==0
  if result.returncode:raise RuntimeError(result.stderr)
  new=json.loads(subprocess.check_output(['docker','image','inspect',dst]))[0]
  for k in ['Entrypoint','Cmd','User','WorkingDir','Env','ExposedPorts','Volumes','Healthcheck','StopSignal']:
   assert (c.get(k) or None)==(new['Config'].get(k) or None),(src,k)
  records.append({'upstream':src,'original_image_id':info['Id'],'original_repo_digests':info['RepoDigests'],'local_image':dst,'local_image_id':new['Id'],'runtime_config_verified':True})
 finally:subprocess.run(['docker','rm','-v',cid],check=True,stdout=subprocess.DEVNULL)
 subprocess.run(['docker','image','rm',src],check=True,stdout=subprocess.DEVNULL)
 (ROOT/'private'/'image-provenance.json').write_text(json.dumps(records,indent=2))
 print('Prepared '+dst,flush=True)

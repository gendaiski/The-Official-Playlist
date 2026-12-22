"""Configure the local station through LibreTime's Django management command."""
import pathlib,json,subprocess
root=pathlib.Path(__file__).resolve().parent
values=dict(line.split('=',1) for line in (root/'.env').read_text().splitlines() if '=' in line)
code="from libretime_api.core.models import User, Preference\nu=User.objects.get(username='admin')\nu.set_password("+repr(values['DEMO_ADMIN_PASSWORD'])+")\nu.first_name='Ahmed'\nu.last_name='Radio Lab'\nu.save()\nPreference.objects.update_or_create(key='station_name', defaults={'value':'Ahmed Radio Lab'})\nprint('Station configured; default admin password replaced.')\n"
args=['docker','compose','--env-file',str(root/'.env'),'-f',str(root/'compose.yml')]
if subprocess.check_output(['docker','info','--format','{{.Driver}}'],text=True).strip()=='vfs':args+=['-f',str(root/'compose.vfs.yml')]
args+=['exec','-T','api','libretime-api','shell']
subprocess.run(args,input=code,text=True,check=True)

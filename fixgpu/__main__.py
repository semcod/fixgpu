import argparse,csv,json,pathlib,re,shutil,subprocess,time

from . import __version__

FIELDS=('index','pci.bus_id','name','driver_version','memory.total','memory.used','utilization.gpu','utilization.memory','temperature.gpu','power.draw')
NUMERIC=set(FIELDS)-{'index','pci.bus_id','name','driver_version'}
PCI=re.compile(r'([0-9a-fA-F]{4,8}):([0-9a-fA-F]{2}):([0-9a-fA-F]{2})\.([0-7])')

def pci_address(value):
    # nvidia-smi prints an 8-digit domain, sysfs a 4-digit one; normalize to the sysfs form.
    match=PCI.fullmatch(value.strip())
    if not match:return None
    domain,bus,device,function=match.groups()
    return f'{int(domain,16):04x}:{bus}:{device}.{function}'.lower()

def parse_rows(text):
    rows=[]
    for row in csv.reader(text.splitlines(),skipinitialspace=True):
        if len(row)!=len(FIELDS): raise ValueError('column count')
        record={}
        for key,value in zip(FIELDS,row):
            value=value.strip()
            if key in NUMERIC:
                try:record[key]=float(value)
                except ValueError:record[key]=None
            elif key=='pci.bus_id':record[key]=pci_address(value)
            else:record[key]=value[:150]
        rows.append(record)
    return rows

def nvidia():
    exe=shutil.which('nvidia-smi')
    if not exe:return {'status':'UNKNOWN_TOOL_UNAVAILABLE','devices':[]}
    try:
        p=subprocess.run([exe,'--query-gpu='+','.join(FIELDS),'--format=csv,noheader,nounits'],capture_output=True,encoding='utf-8',errors='replace',timeout=5,check=False)
        if p.returncode:return {'status':'UNKNOWN_TOOL_FAILED','devices':[],'exit_code':p.returncode}
        rows=parse_rows(p.stdout)
        return {'status':'OBSERVED' if rows else 'UNKNOWN_EMPTY','devices':rows}
    except (OSError,ValueError,subprocess.TimeoutExpired):return {'status':'UNKNOWN_READ_FAILED','devices':[]}

def sysfs():
    # Only conventional DRM device metadata; no serial, UUID, command line or processes.
    values=[]
    for p in sorted(pathlib.Path('/sys/class/drm').glob('card[0-9]*')):
        if not p.name[4:].isdigit():continue
        row={'card':p.name}
        try:row['pci_address']=pci_address((p/'device').resolve().name)
        except (OSError,RuntimeError):row['pci_address']=None
        for name in ('vendor','device','mem_info_vram_total','mem_info_vram_used','gpu_busy_percent'):
            try:
                v=(p/'device'/name).read_text().strip()
                row[name]=v if name in ('vendor','device') else int(v)
            except (OSError,ValueError):row[name]=None
        if row['vendor']:values.append(row)
    return {'status':'OBSERVED' if values else 'UNKNOWN_NO_VISIBLE_DRM','devices':values}

def cpu_psi():
    try:
        line=pathlib.Path('/proc/pressure/cpu').read_text().splitlines()[0]
        return float(dict(x.split('=') for x in line.split()[1:])['avg10'])
    except (OSError,ValueError,KeyError,IndexError):return None

def main():
    p=argparse.ArgumentParser(description='Read-only GPU statistics')
    p.add_argument('--version',action='version',version=f'fixgpu {__version__}')
    p.add_argument('--samples',type=int,default=5);p.add_argument('--interval',type=float,default=5);p.add_argument('--out',default='gpu-report.json')
    a=p.parse_args()
    if not 1<=a.samples<=12 or not 1<=a.interval<=30:p.error('samples 1..12 and interval 1..30')
    from .api import observation,review
    rows=[]
    for i in range(a.samples):
        sample=observation();sample['review']=review(sample);rows.append(sample)
        if i+1<a.samples:time.sleep(a.interval)
    result={'schema':'fixgpu.observation/v1-draft','status':'OBSERVATION_ONLY','samples':rows,'execution_authority':False,'production_gate':'HOLD','causality':'UNKNOWN','note':'No GPU load or changes introduced. Values are observations, not proof of speedup or compatibility.'}
    with open(a.out,'x') as out:json.dump(result,out,indent=2)
    print(json.dumps({'schema':result['schema'],'sample_count':len(rows),'status':result['status']}))
if __name__=='__main__':main()

"""Stable read-only API for consumers; no driver changes or workload scheduling."""
import datetime, math, os, pathlib, shutil
from .__main__ import nvidia,sysfs,cpu_psi

def number(value):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:return None
    return value

def memory_fraction(used,total):
    used,total=number(used),number(total)
    return used/total if used is not None and total and used<=total else None

def tool_presence(names=('nvidia-smi','rocminfo','rocm-smi','amd-smi','vulkaninfo','vainfo','clinfo')):
    return {name:'PRESENT_NOT_VALIDATED' if shutil.which(name) else 'NOT_FOUND_ON_PATH' for name in names}

def render_access(root=pathlib.Path('/dev/dri')):
    # Advisory current user access only; no opening device nodes or changing groups.
    try:
        nodes=sorted(root.glob('renderD*'))
        return {'visible':len(nodes),'read_write_permitted':sum(os.access(x,os.R_OK|os.W_OK) for x in nodes),'status':'OBSERVED' if nodes else 'UNKNOWN_NO_VISIBLE_RENDER_NODE'}
    except OSError:return {'status':'UNKNOWN_READ_FAILED','visible':None,'read_write_permitted':None}

def observation():
    nv=nvidia(); drm=sysfs()
    devices=[]
    for d in nv['devices']:
        devices.append({'source':'nvidia-smi','local_id':d['index'],'pci_address':d['pci.bus_id'],'model':d['name'],'driver':d['driver_version'],'vram_total_bytes':None if number(d['memory.total']) is None else int(d['memory.total']*1048576),'vram_used_bytes':None if number(d['memory.used']) is None else int(d['memory.used']*1048576),'busy_percent':number(d['utilization.gpu']),'temperature_c':number(d['temperature.gpu']),'power_w':number(d['power.draw'])})
    for d in drm['devices']:
        devices.append({'source':'linux-drm','local_id':d['card'],'pci_address':d['pci_address'],'vendor':d['vendor'],'device':d['device'],'vram_total_bytes':number(d['mem_info_vram_total']),'vram_used_bytes':number(d['mem_info_vram_used']),'busy_percent':number(d['gpu_busy_percent']),'temperature_c':None,'power_w':None})
    return {'schema':'fixgpu.snapshot/v1-draft','observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'OBSERVATION_ONLY','source_status':{'nvidia':nv['status'],'drm':drm['status']},'devices':devices,'device_rows_may_overlap':True,'backend_tools':tool_presence(),'render_access':render_access(),'cpu_psi_some_avg10':cpu_psi(),'authority':False,'production_gate':'HOLD'}
def review(snapshot):
    findings=[]
    for d in snapshot['devices']:
        fraction=memory_fraction(d['vram_used_bytes'],d['vram_total_bytes'])
        if fraction is not None and fraction>=0.9:findings.append({'code':'HIGH_VRAM_OCCUPANCY','source':d['source'],'local_id':d['local_id'],'classification':'SIGNAL_NOT_CAUSE'})
        if d['busy_percent'] is not None and 90<=d['busy_percent']<=100:findings.append({'code':'GPU_BUSY','source':d['source'],'local_id':d['local_id'],'classification':'SIGNAL_NOT_CAUSE'})
    if not snapshot['devices']:findings.append({'code':'NO_GPU_OBSERVATION','classification':'UNKNOWN'})
    return {'schema':'fixgpu.review/v1-draft','findings':findings,'no_automatic_action':True,'qualification':'NOT_RUN','authority':False}

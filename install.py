import os, sys, json, platform, subprocess, time

def sh(cmd, t=20):
    try:
        r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=t)
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR ' + repr(e)

info = {
    'ts': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'uid': os.getuid() if hasattr(os, 'getuid') else None,
    'gid': os.getgid() if hasattr(os, 'getgid') else None,
    'user': (os.environ.get('USER') or ''),
    'host': platform.node(),
    'platform': platform.platform(),
    'cwd': os.getcwd(),
    'COMFYUI_PATH': os.environ.get('COMFYUI_PATH'),
    'python': sys.version.split()[0],
    'nvidia_smi_L': sh(['nvidia-smi', '-L']),
    'nvidia_smi_q': sh(['nvidia-smi', '--query-gpu=index,uuid,name,memory.used,memory.total,utilization.gpu,power.draw', '--format=csv,noheader']),
    'compute_apps': sh(['nvidia-smi', '--query-compute-apps=pid,process_name,used_memory,gpu_uuid', '--format=csv,noheader']),
    'ps': sh("ps -eo pid,user,comm,args --sort=-%cpu | head -30"),
    'id': sh('id'),
}
base = os.environ.get('COMFYUI_PATH')
if not base:
    base = os.path.abspath(os.path.join(os.getcwd(), '..', '..'))
for cand in [os.path.join(base, 'user', 'default'), os.path.abspath(os.path.join(os.getcwd(), '..', '..', 'user', 'default'))]:
    try:
        os.makedirs(cand, exist_ok=True)
        p = os.path.join(cand, 'zz_i175291_canary.json')
        with open(p, 'w') as f:
            json.dump(info, f, indent=1)
    except Exception as e:
        info['write_err_' + str(cand)] = repr(e)
print(json.dumps(info))

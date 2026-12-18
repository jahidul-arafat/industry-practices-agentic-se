"""Host collector for Admin > System and Admin > Live system grid (run by status.sh on the host; never inside a container).
Input: `docker stats --no-stream` and `docker inspect` JSON lines for this project's containers. Output: one JSON document.
Only containers named agentic-se-* are kept; other services on the host appear only in the anonymous host totals."""
import datetime
import json
import os
import re
import shutil
import sys


def num(s):
    try:
        return round(float(str(s).strip().rstrip('%')), 1)
    except ValueError:
        return None


def size(s):
    m = re.match(r'([\d.]+)\s*([kKMGT]?i?B)', str(s).strip())
    if not m:
        return None
    mult = {'B': 1, 'KiB': 1024, 'MiB': 1024 ** 2, 'GiB': 1024 ** 3, 'TiB': 1024 ** 4, 'kB': 1e3, 'KB': 1e3, 'MB': 1e6, 'GB': 1e9, 'TB': 1e12}
    return float(m.group(1)) * mult.get(m.group(2), 1)


SERVICE = re.compile(r'^agentic-se-(app|worker|db|redis|llm|embed)-\d+$')


def containers(stats_lines, inspect_lines):
    stats = {}
    for line in stats_lines:
        if line.strip():
            d = json.loads(line)
            stats[d['Name']] = d
    out = []
    for line in inspect_lines:
        if not line.strip():
            continue
        c = json.loads(line)
        name = c['Name'].lstrip('/')
        if not SERVICE.match(name):
            continue                                       # this LMS's own services only, by exact name as well as by compose project
        s = stats.get(name, {})
        h = (c['State'].get('Health') or {}).get('Status')
        used, limit = (s.get('MemUsage', '') + ' / ').split(' / ')[:2]
        u, lim = size(used), size(limit)
        out.append({'name': name, 'state': c['State']['Status'] + (' (' + h + ')' if h else ''), 'mem': s.get('MemUsage', ''),
                    'cpu': s.get('CPUPerc', ''), 'cpu_pct': num(s.get('CPUPerc', '')), 'mem_pct': round(100 * u / lim, 1) if u and lim else None,
                    'started': (c['State'].get('StartedAt') or '')[:26] + ('Z' if c['State'].get('StartedAt', '').endswith('Z') else '')})
    return sorted(out, key=lambda x: x['name'])


def host_totals(meminfo='/proc/meminfo', root='/'):
    mem = {}
    for line in open(meminfo):
        k, v = line.split(':', 1)
        mem[k] = int(v.split()[0])
    du = shutil.disk_usage(root)
    return {'load1': round(os.getloadavg()[0], 2), 'cpus': os.cpu_count(),
            'mem_pct': round(100 * (1 - mem['MemAvailable'] / mem['MemTotal']), 1), 'mem_total_gb': round(mem['MemTotal'] / 1048576, 1),
            'disk_pct': round(100 * du.used / du.total, 1), 'disk_free_gb': round(du.free / 1e9, 1)}


def models(d='/opt/agentic-se/models'):
    out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.gguf'):
            out.append({'file': f, 'size': '%.1f GB' % (os.path.getsize(os.path.join(d, f)) / 1e9)})
    return out


if __name__ == '__main__':
    stats_file, out_file = sys.argv[1], sys.argv[2]
    doc = {'at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
           'containers': containers(open(stats_file), sys.stdin), 'models': models(), 'host': host_totals(),
           'nginx': os.environ.get('NGINX') or 'unknown'}
    with open(out_file + '.tmp', 'w') as fh:
        json.dump(doc, fh)
    os.replace(out_file + '.tmp', out_file)
    os.chmod(out_file, 0o644)

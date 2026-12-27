"""Verify the archive and rerun each finite check from its directory."""
import hashlib
from pathlib import Path
import subprocess
import sys
root=Path(__file__).resolve().parent
if sys.version_info<(3,10):
    raise SystemExit('Use Python 3.10 or newer')
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
        raise SystemExit(f'File changed: {name}')
print('PASS   archive contents',flush=True)
for name in ['scale','balance','check']:
    data=subprocess.check_output([sys.executable,'-I',str(root/f'{name}.py')],cwd=root)
    if data.replace(b'\r\n',b'\n')!=(root/f'{name}.log').read_bytes().replace(b'\r\n',b'\n'):
        raise SystemExit(f'Output changed: {name}')
    print(data.decode().strip(),flush=True)
print('PASS   all logs reproduced')

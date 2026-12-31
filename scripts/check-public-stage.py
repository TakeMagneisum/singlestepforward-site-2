"""Run public HTML checks against the exact Pages build, without publishing."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
domain = root / 'CNAME'
if domain.is_symlink() or (domain.exists() and domain.read_bytes() not in
        (b'singlestepforward.com', b'singlestepforward.com\n', b'singlestepforward.com\r\n')):
    raise SystemExit('Unexpected source CNAME')
if (root/'assets/CNAME').exists() or (root/'assets/CNAME').is_symlink():
    raise SystemExit('Unexpected assets/CNAME')
check = sys.argv[1]
if check not in ('validate-demo-links.py','phase3-nav.py','phase4-template.py','phase7-source.py'):
    raise SystemExit('Unknown public stage check')
with tempfile.TemporaryDirectory() as tmp:
    site = Path(tmp)/'site'
    subprocess.run([sys.executable, root/'deployment/build-pages.py', '--out', site], check=True)
    if any(p.name.lower() == 'cname' for p in site.rglob('*')):
        raise SystemExit('CNAME forbidden in staged site')
    # Use the original script's relative paths in a disposable copy of the build.
    (site/'scripts').mkdir()
    script = shutil.copyfile(root/'scripts'/check, site/'scripts'/check)
    subprocess.run([sys.executable, script, *sys.argv[2:]], cwd=site, check=True)
    # Also retain repository-wide link and privacy scans for archived HTML.
    # The source domain was checked above. Keep it outside the demo copy.
    if check in ('validate-demo-links.py', 'phase7-source.py'):
        source = Path(tmp)/'source'
        def ignore(folder, names):
            return {'.git', 'CNAME'} if Path(folder) == root else set()
        shutil.copytree(root, source, symlinks=True, ignore=ignore)
        subprocess.run([sys.executable, source/'scripts'/check, *sys.argv[2:],
                        *(['--source-tree'] if check == 'phase7-source.py' else [])],
                       cwd=source, check=True)

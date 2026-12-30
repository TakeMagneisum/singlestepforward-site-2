"""Build the private county browsing preview from the existing pinned production snapshot."""
import argparse, tempfile, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--out',required=True,type=Path);args=p.parse_args()
out=args.out.resolve()
if out.exists() or root==out or root in out.parents:raise SystemExit('Choose a fresh output directory outside the master.')
with tempfile.TemporaryDirectory() as td:
    base=Path(td)/'base'
    subprocess.run([sys.executable,str(root/'scripts/phase8f2.py'),'build','--mode','production','--out',str(base)],check=True,cwd=root)
    subprocess.run([sys.executable,str(root/'research/county-preview/build.py'),str(base),str(out)],check=True,cwd=root)

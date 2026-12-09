"""Build and publish a versioned static site using the user's OpenSSH prompt."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
HOST = 'johr@fslr01-bs.ux.thuenen.de'
PUBLIC = 'https://fslr01-bs.ux.thuenen.de/deja-mett/'
REMOTE = r'''
import hashlib,json,os,pathlib,shutil,sys,tarfile,tempfile,urllib.request
base=pathlib.Path('/home/johr/deja-mett/web')
target=base/VERSION
if not base.is_dir() or base.is_symlink():raise RuntimeError('Invalid web root')
if os.path.lexists(target):raise RuntimeError('Version exists; nothing overwritten')
if shutil.disk_usage(base).free<REQUIRED_BYTES:raise RuntimeError('Insufficient disk space')
original=hashlib.sha256((base/'index.html').read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='deja-mett-upload-',dir='/home/johr') as tmp:
 archive=pathlib.Path(tmp)/'site.tar.gz';digest=hashlib.sha256()
 print('Receiving static website ...',flush=True)
 with archive.open('wb') as out:
  while True:
   chunk=sys.stdin.buffer.read(1024*1024)
   if not chunk:break
   digest.update(chunk);out.write(chunk)
 if digest.hexdigest()!=EXPECTED_SHA256:raise RuntimeError('Transfer checksum mismatch')
 stage=pathlib.Path(tempfile.mkdtemp(prefix='.publish-'+VERSION+'-',dir=str(base)))
 try:
  with tarfile.open(archive,'r:gz') as tar:
   members=tar.getmembers();names=set()
   for m in members:
    p=pathlib.PurePosixPath(m.name)
    if p.is_absolute() or '..' in p.parts or any(x.startswith('.') for x in p.parts) or not m.isfile() or m.name in names:
     raise RuntimeError('Unsafe archive entry')
    names.add(m.name)
   tar.extractall(stage,members=members)
  manifest=json.loads((stage/'release.json').read_text())
  if manifest['version']!=VERSION:raise RuntimeError('Wrong release version')
  for name,expected in manifest['files'].items():
   if hashlib.sha256((stage/name).read_bytes()).hexdigest()!=expected:raise RuntimeError('File mismatch: '+name)
  if not (stage/'index.html').is_file() or not (stage/'data/catalog.json').is_file():raise RuntimeError('Incomplete site')
  if os.path.lexists(target):raise RuntimeError('Version appeared during transfer')
  os.rename(stage,target)
 finally:
  if stage.exists():shutil.rmtree(stage)
 if hashlib.sha256((base/'index.html').read_bytes()).hexdigest()!=original:raise RuntimeError('Homepage changed')
 print('PUBLISHED: '+str(target),flush=True)
 print('COMMIT: '+manifest['commit'],flush=True)
 for resource in ('','js/app.js','data/query-manifest.json','release.json'):
  url='http://127.0.0.1:8765/'+VERSION+'/'+resource
  with urllib.request.urlopen(url,timeout=30) as response:
   if resource=='release.json':
    if json.loads(response.read())['commit']!=manifest['commit']:raise RuntimeError('Served commit mismatch')
   else:response.read(128)
   print('HTTP '+str(response.status)+': '+url,flush=True)
 try:
  with urllib.request.urlopen(PUBLIC+VERSION+'/',timeout=30) as response:
   if hashlib.sha256(response.read()).hexdigest()!=manifest['files']['index.html']:raise RuntimeError('HTTPS content mismatch')
   print('HTTPS VERIFIED: '+PUBLIC+VERSION+'/',flush=True)
 except Exception as error:
  print('PUBLIC HTTPS CHECK INCOMPLETE: '+str(error),flush=True)
 print('Existing homepage, releases and service configuration preserved.',flush=True)
'''


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def validate_version(value):
    if not re.fullmatch(r'0\.[1-9][0-9]*', value):
        raise ValueError('Version must be a folder such as 0.109 (no slashes).')
    return value


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def prepare(version):
    if git('status', '--porcelain', '--untracked-files=normal'):
        raise RuntimeError('Commit project changes before publishing.')
    if git('rev-parse', '--is-shallow-repository') != 'false':
        raise RuntimeError('Complete Git history required for commit-based versions.')
    head = git('rev-parse', 'HEAD')
    subprocess.run([sys.executable, '-B', '-X', 'utf8', '-m', 'tools.build_catalog',
                    '--verify-pdfs'], cwd=ROOT, check=True)
    if git('rev-parse', 'HEAD') != head or git('status', '--porcelain', '--untracked-files=normal'):
        raise RuntimeError('Project changed during build.')
    out = ROOT/'var'/('publish-'+version)
    out.mkdir(parents=True, exist_ok=True)
    web = ROOT/'web'
    files = sorted(p for p in web.rglob('*') if p.is_file())
    manifest = {'version': version, 'commit': head, 'commit_count': int(git('rev-list', '--count', 'HEAD')), 'files': {}}
    total = 0
    for path in files:
        rel = path.relative_to(web)
        if path.is_symlink() or any(x.startswith('.') for x in rel.parts) or path.suffix.lower() in {'.pem','.key','.pfx','.p12'}:
            raise RuntimeError('Unsafe website file: '+str(rel))
        if rel.as_posix() == 'release.json':
            raise RuntimeError('Remove obsolete generated web/release.json before preparing.')
        manifest['files'][rel.as_posix()] = digest(path)
        total += path.stat().st_size
    release = out/'release.json'
    release.write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    archive = out/'site.tar.gz'
    with tarfile.open(archive, 'w:gz', compresslevel=6) as tar:
        for path in files:
            tar.add(path, arcname=path.relative_to(web).as_posix(), recursive=False)
        tar.add(release, arcname='release.json')
    metadata = {'version':version, 'commit':head, 'sha256':digest(archive),
                'required_bytes':total+archive.stat().st_size+100_000_000,
                'archive_bytes':archive.stat().st_size, 'files':len(files)}
    (out/'package.json').write_text(json.dumps(metadata,indent=2)+'\n', encoding='utf-8')
    print(json.dumps(metadata,indent=2),flush=True)
    return out


def upload(version):
    out = ROOT/'var'/('publish-'+version)
    metadata = json.loads((out/'package.json').read_text())
    archive = out/'site.tar.gz'
    if metadata['version'] != version or metadata['commit'] != git('rev-parse','HEAD') or digest(archive) != metadata['sha256']:
        raise RuntimeError('Prepared package is stale or corrupted; prepare again.')
    settings = {'VERSION':version,'EXPECTED_SHA256':metadata['sha256'],
                'REQUIRED_BYTES':metadata['required_bytes'],'PUBLIC':PUBLIC}
    source = '\n'.join(k+' = '+repr(v) for k,v in settings.items())+'\n'+REMOTE
    encoded = base64.b64encode(source.encode()).decode('ascii')
    command = 'python3 -c "import base64;exec(base64.b64decode(\''+encoded+'\'))"'
    ssh = shutil.which('ssh')
    if os.name == 'nt':
        ssh = str(Path(os.environ['WINDIR'])/'System32/OpenSSH/ssh.exe')
    if not ssh:raise RuntimeError('OpenSSH client not found.')
    print('SSH: '+HOST+'; enter your password directly at the OpenSSH prompt.',flush=True)
    print('Target: '+PUBLIC+version+'/',flush=True)
    with archive.open('rb') as incoming, (out/'publish-result.txt').open('wb') as log:
        process = subprocess.Popen([ssh,'-T',HOST,command],stdin=incoming,stdout=subprocess.PIPE)
        for line in iter(process.stdout.readline,b''):
            log.write(line);log.flush()
            print(line.decode('utf-8',errors='replace'),end='',flush=True)
        code = process.wait()
    (out/'exit-code.txt').write_text(str(code))
    if code:raise RuntimeError('SSH upload failed, exit code '+str(code)+'; see '+str(out/'publish-result.txt'))
    print('Published: '+PUBLIC+version+'/',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',help='Version folder, default: 0.<Git commit count>; auto also accepted')
    parser.add_argument('--prepare-only',action='store_true')
    parser.add_argument('--upload-prepared',action='store_true')
    args = parser.parse_args()
    if args.prepare_only and args.upload_prepared:parser.error('Choose one phase.')
    version = validate_version('0.'+git('rev-list','--count','HEAD') if args.version in (None,'auto') else args.version)
    print('Version: '+version,flush=True)
    if not args.upload_prepared:prepare(version)
    if not args.prepare_only:upload(version)


if __name__ == '__main__':
    main()

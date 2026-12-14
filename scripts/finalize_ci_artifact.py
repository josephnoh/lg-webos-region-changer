"""Finalize verified CI app binaries without collecting licenses from the local runtime."""
import argparse
import os
from pathlib import Path, PurePosixPath
import plistlib
import posixpath
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile

APP_NAME='LG webOS Region Changer.app'
VERSION='0.1.1'

def validate_archive(path):
    with zipfile.ZipFile(path) as archive:
        for entry in archive.infolist():
            name=PurePosixPath(entry.filename)
            if name.is_absolute() or '..' in name.parts or not name.parts or name.parts[0]!=APP_NAME:
                raise SystemExit('Unexpected app archive path')
            if stat.S_ISLNK(entry.external_attr>>16):
                target=archive.read(entry).decode('utf-8')
                resolved=posixpath.normpath(posixpath.join(str(name.parent),target))
                if target.startswith('/') or not (resolved==APP_NAME or resolved.startswith(APP_NAME+'/')):
                    raise SystemExit('App archive link escapes its bundle')
        if archive.testzip() is not None:
            raise SystemExit('App archive integrity check failed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--arch',choices=['arm64','x86_64'],required=True)
    parser.add_argument('--output',type=Path,default=Path('dist'))
    args=parser.parse_args()
    validate_archive(args.input)
    args.output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='region-ci-final-') as temporary:
        stage=Path(temporary)/'stage';stage.mkdir()
        subprocess.run(['ditto','-x','-k',str(args.input.resolve()),str(stage)],check=True)
        app=stage/APP_NAME
        # License inventory belongs to the CI-built interpreter and native extensions.
        if not (app/'Contents/Resources/licenses/inventory.json').is_file():
            raise SystemExit('CI license inventory missing')
        resources=app/'Contents/Resources'
        for name in ['README.md','README_KR.md','README_EN.md','DISCLAIMER.md','LICENSE','THIRD_PARTY_NOTICES.md']:
            (resources/name).write_bytes(Path(name).read_bytes())
        for name in ['docs','screenshots']:
            shutil.copytree(name,resources/name,dirs_exist_ok=True)
        for name in ['LICENSE','THIRD_PARTY_NOTICES.md']:
            (resources/'licenses'/name).write_bytes(Path(name).read_bytes())
        # Inspect the declared minimum of every bundled Mach-O, not the wheel filename.
        magic={bytes.fromhex(value) for value in ['feedface','cefaedfe','feedfacf','cffaedfe','cafebabe','bebafeca','cafebabf','bfbafeca']}
        minimums=[]
        for binary in app.rglob('*'):
            if binary.is_symlink() or not binary.is_file(): continue
            with binary.open('rb') as stream: signature=stream.read(4)
            if signature not in magic: continue
            output=subprocess.check_output(['otool','-l',str(binary)],text=True)
            kind=None
            for line in output.splitlines():
                fields=line.split()
                if len(fields)==2 and fields[0]=='cmd': kind=fields[1]
                if len(fields)==2 and ((kind=='LC_BUILD_VERSION' and fields[0]=='minos') or (kind=='LC_VERSION_MIN_MACOSX' and fields[0]=='version')):
                    version=tuple(int(part) for part in fields[1].split('.'))
                    minimums.append(version)
                    if version>(15,0,0) and version!=(15,0):
                        raise SystemExit('Bundled library requires newer than macOS 15')
        if not minimums: raise SystemExit('No bundled Mach-O minimum OS records found')
        info=app/'Contents/Info.plist'
        with info.open('rb') as stream: data=plistlib.load(stream)
        data['LSMinimumSystemVersion']='15.0'
        data['CFBundleShortVersionString']=VERSION
        with info.open('wb') as stream: plistlib.dump(data,stream)
        subprocess.run(['xattr','-cr',str(app)],check=True)
        subprocess.run(['codesign','--force','--deep','--sign','-',str(app)],check=True)
        subprocess.run(['codesign','--verify','--deep','--strict',str(app)],check=True)
        arch=subprocess.check_output(['lipo','-archs',str(app/'Contents/MacOS/LG webOS Region Changer')],text=True).strip()
        if arch!=args.arch: raise SystemExit('Unexpected app architecture')
        # Local simulator only. No TV endpoint or credentials are supplied.
        env={key:value for key,value in os.environ.items() if not key.startswith(('PYTHON','QT_','DYLD_'))}
        env['PATH']='/usr/bin:/bin'
        smoke=Path(temporary)/'smoke';smoke.mkdir()
        result=subprocess.run(['arch','-'+args.arch,str(app/'Contents/MacOS/LG webOS Region Changer'),'--demo','--smoke'],
                              cwd=smoke,env=env,timeout=40,capture_output=True)
        if result.returncode or not (smoke/'build/gui-preview.png').is_file():
            raise SystemExit('Final standalone simulator smoke failed')
        Path('build').mkdir(exist_ok=True)
        Path('build/gui-public-'+args.arch+'.png').write_bytes((smoke/'build/gui-preview.png').read_bytes())
        os.symlink('/Applications',stage/'Applications')
        (stage/'읽어주세요.md').write_bytes(Path('README.md').read_bytes())
        for name in ['README.md','README_EN.md','README_KR.md','LICENSE','DISCLAIMER.md']:
            (stage/name).write_bytes(Path(name).read_bytes())
        shutil.copytree('docs',stage/'docs'); shutil.copytree('screenshots',stage/'screenshots')
        (stage/'THIRD_PARTY_NOTICES.md').write_bytes(Path('THIRD_PARTY_NOTICES.md').read_bytes())
        base=args.output/f'LG-webOS-Region-Changer-{VERSION}-{args.arch}'
        subprocess.run(['ditto','-c','-k','--keepParent','--norsrc',str(app),str(base)+'.app.zip'],check=True)
        subprocess.run(['hdiutil','create','-volname','LG webOS Region Changer','-srcfolder',str(stage),'-ov','-format','UDZO',str(base)+'.dmg'],check=True)
        subprocess.run(['hdiutil','verify',str(base)+'.dmg'],check=True,stdout=subprocess.DEVNULL)
        print(args.arch+': final app signature, architecture, native simulator and DMG verified')

if __name__=='__main__':
    main()

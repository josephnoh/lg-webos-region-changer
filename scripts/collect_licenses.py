"""Collect installed dependency notices and identify remaining native-license review."""
import importlib.metadata as md
import hashlib
import json
import re
import shutil
import ssl
import sys
import sysconfig
import urllib.error
import urllib.request
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def runtime_distributions():
    """Follow active requirements for this interpreter, excluding unrequested extras."""
    pending = []
    for line in Path('requirements.txt').read_text().splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            pending.append(Requirement(line))
    found = {}
    expanded = {}
    while pending:
        requirement = pending.pop()
        extras = set(requirement.extras) | {''}
        if requirement.marker and not any(requirement.marker.evaluate({'extra': extra}) for extra in extras):
            continue
        name = canonicalize_name(requirement.name)
        if name in expanded and extras <= expanded[name]:
            continue
        try:
            distribution = md.distribution(requirement.name)
        except md.PackageNotFoundError:
            raise SystemExit('Missing runtime dependency: ' + requirement.name) from None
        found[name] = distribution
        expanded.setdefault(name, set()).update(extras)
        for value in distribution.requires or []:
            child = Requirement(value)
            if not child.marker or any(child.marker.evaluate({'extra': extra}) for extra in extras):
                # Its marker describes the parent extras, already evaluated above.
                child.marker = None
                pending.append(child)
    return [found[name] for name in sorted(found)]


def copy_distribution_notices(distribution, out):
    name = distribution.metadata['Name']
    target = out / name
    target.mkdir(exist_ok=True)
    copied = []
    for entry in distribution.files or []:
        if not any(word in str(entry).lower() for word in ('license', 'copying', 'notice')):
            continue
        source = Path(distribution.locate_file(entry))
        if source.is_file():
            # Wheel record paths can contain ../; never preserve them as output paths.
            filename = re.sub(r'[^A-Za-z0-9._-]', '_', str(entry).replace('../', ''))
            destination = target / filename
            shutil.copyfile(source, destination)
            copied.append(destination.relative_to(out).as_posix())
    return sorted(copied)


def copy_python_notices(out):
    prefix = Path(sys.base_prefix)
    stdlib = Path(sysconfig.get_path('stdlib'))
    candidates = [
        prefix / 'LICENSE.txt', prefix / 'LICENSE', prefix / 'LICENSE.html',
        prefix / 'Resources' / 'English.lproj' / 'Documentation' / 'License.html',
        stdlib / 'LICENSE.txt', stdlib / 'LICENSE',
    ]
    for pattern in ('share/doc/python*/LICENSE*', 'share/doc/python*/copyright',
                    'share/licenses/python*/LICENSE*'):
        candidates.extend(sorted(prefix.glob(pattern)))
    target = out / 'Python'
    target.mkdir()
    copied = []
    seen = set()
    for source in candidates:
        if source.is_file() and source.resolve() not in seen:
            seen.add(source.resolve())
            destination = target / (str(len(copied) + 1) + '-' + source.name)
            shutil.copyfile(source, destination)
            copied.append(destination.relative_to(out).as_posix())
    if not copied:
        raise SystemExit('Matching CPython license text was not found; include it before packaging.')
    return copied


def versioned_notices(category, version, urls, out):
    """Use matching cached texts, or retrieve exact-version upstream notice files."""
    cached = Path('licenses') / category / version
    target = out / category / version
    target.mkdir(parents=True, exist_ok=True)
    records = []
    manifest = json.loads((cached / 'SOURCES.json').read_text()) if (cached / 'SOURCES.json').is_file() else None
    if manifest and manifest['version'] != version:
        raise SystemExit('Supplemental notice version mismatch: ' + category)
    for filename, url in urls.items():
        source = cached / filename
        if source.is_file():
            content = source.read_bytes()
            expected = next((item for item in manifest['files'] if item['file'] == filename), None) if manifest else None
            if not expected or hashlib.sha256(content).hexdigest() != expected['sha256']:
                raise SystemExit('Supplemental notice checksum mismatch: ' + category + '/' + filename)
            url = expected['url']
        else:
            try:
                request = urllib.request.Request(url, headers={'User-Agent': 'LG-webOS-Region-Changer-notice-collector'})
                with urllib.request.urlopen(request, timeout=30) as response:
                    content = response.read(2 * 1024 * 1024 + 1)
                if len(content) > 2 * 1024 * 1024:
                    raise ValueError('notice too large')
            except (OSError, ValueError, urllib.error.URLError) as error:
                raise SystemExit('Cannot obtain matching ' + category + ' ' + version +
                                 ' notice ' + filename + ' (' + type(error).__name__ + ').') from None
        (target / filename).write_bytes(content)
        records.append({'file': filename, 'url': url, 'sha256': hashlib.sha256(content).hexdigest()})
    (target / 'SOURCES.json').write_text(json.dumps({'component': category, 'version': version, 'files': records}, indent=2) + '\n')
    return [(target / filename).relative_to(out).as_posix() for filename in urls]


def native_notices(distributions, inventory, out):
    versions = {canonicalize_name(d.metadata['Name']): d.version for d in distributions}
    pyside_version = versions['pyside6']
    for name in ('pyside6-essentials', 'pyside6-addons', 'shiboken6'):
        if versions[name] != pyside_version:
            raise SystemExit('PySide6/shiboken6 notice versions must match.')
    pyside_files = ['Apache-2.0.txt', 'BSD-3-Clause.txt', 'GFDL-1.3-no-invariants-only.txt',
                    'GPL-2.0-only.txt', 'GPL-3.0-only.txt', 'LGPL-3.0-only.txt',
                    'LicenseRef-Qt-Commercial.txt', 'Qt-GPL-exception-1.0.txt']
    pyside_notices = versioned_notices('PySide6', pyside_version, {
        name: 'https://raw.githubusercontent.com/pyside/pyside-setup/v' + pyside_version + '/LICENSES/' + name
        for name in pyside_files
    }, out)
    for item in inventory:
        if canonicalize_name(item['name']) in ('pyside6', 'pyside6-essentials', 'pyside6-addons', 'shiboken6'):
            item['notices'].extend(pyside_notices)
    qt_sources = json.loads(Path('licenses/Qt/SOURCES.json').read_text())
    if qt_sources['version'] != pyside_version:
        raise SystemExit('Qt attribution texts do not match the installed PySide6 version.')
    shutil.copytree('licenses/Qt', out / 'Qt')

    python_version = sys.version.split()[0]
    python_notices = versioned_notices('Python', python_version, {
        'History-and-License.rst': 'https://raw.githubusercontent.com/python/cpython/v' + python_version + '/Doc/license.rst',
    }, out)
    next(item for item in inventory if item['name'] == 'Python')['notices'].extend(python_notices)

    from cryptography.hazmat.backends.openssl.backend import backend
    openssl = {}
    for used_by, text in [('Python ssl', ssl.OPENSSL_VERSION), ('cryptography', backend.openssl_version_text())]:
        match = re.match(r'OpenSSL ([3-9][0-9]*\.[0-9]+\.[0-9]+)\b', text)
        if not match:
            raise SystemExit('Unsupported native TLS version; matching notices required for ' + used_by + '.')
        openssl.setdefault(match.group(1), []).append(used_by)
    native = []
    for version, used_by in sorted(openssl.items()):
        notices = versioned_notices('OpenSSL', version, {
            name: 'https://raw.githubusercontent.com/openssl/openssl/openssl-' + version + '/' + name
            for name in ('LICENSE.txt', 'AUTHORS.md')
        }, out)
        native.append({'component': 'OpenSSL', 'version': version, 'used_by': used_by, 'notices': notices})

    rust_source = Path('licenses/Rust')
    rust_manifest = json.loads((rust_source / 'SOURCES.json').read_text())
    for component in ('cryptography', 'bcrypt'):
        if not any(lock['component'] == component and lock['version'] == versions[component]
                   for lock in rust_manifest['locks']):
            raise SystemExit('Matching Rust dependency notices required for ' + component + ' ' + versions[component] + '.')
    for crate in rust_manifest['crates']:
        if not crate.get('notice_files') and not crate.get('excluded_binary_targets'):
            raise SystemExit('Rust crate notice missing: ' + crate['name'] + ' ' + crate['version'])
        for name in crate.get('notice_files', []):
            if not (rust_source / (crate['name'] + '-' + crate['version']) / name).is_file():
                raise SystemExit('Rust crate notice file missing: ' + crate['name'])
    shutil.copytree(rust_source, out / 'Rust')
    native.append({'component': 'Rust registry dependencies', 'source_manifest': 'Rust/SOURCES.json',
                   'scope': 'matching source lockfile superset; includes build-only and other-platform crates'})
    for distribution in distributions:
        if canonicalize_name(distribution.metadata['Name']) not in ('cryptography', 'bcrypt'):
            continue
        commits = set()
        for entry in distribution.files or []:
            if str(entry).endswith(('.so', '.pyd', '.dylib')):
                content = Path(distribution.locate_file(entry)).read_bytes()
                commits.update(value.decode() for value in re.findall(rb'[\\/]rustc[\\/]([a-f0-9]{40})[\\/]', content))
        if not commits:
            raise SystemExit('Cannot identify Rust standard-library revision for ' + distribution.metadata['Name'] +
                             '; supply matching binary attribution before publishing it.')
        for commit in sorted(commits):
            notices = versioned_notices('Rust/stdlib', commit, {
                name: 'https://raw.githubusercontent.com/rust-lang/rust/' + commit + '/' + name
                for name in ('LICENSE-APACHE', 'LICENSE-MIT', 'COPYRIGHT')
            }, out)
            native.append({'component': 'Rust standard library', 'revision': commit,
                           'used_by': distribution.metadata['Name'], 'notices': notices})
    return native


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'build/licenses')
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    inventory = []
    distributions = runtime_distributions()
    for distribution in distributions:
        name = distribution.metadata['Name']
        notices = copy_distribution_notices(distribution, out)
        inventory.append({
            'name': name, 'version': distribution.version, 'scope': 'installed-runtime-dependency',
            'license': distribution.metadata.get('License-Expression') or distribution.metadata.get('License', 'See notices'),
            'notices': notices,
        })

    try:
        pyinstaller = md.distribution('PyInstaller')
    except md.PackageNotFoundError:
        raise SystemExit('PyInstaller must be installed to collect the bootloader license.') from None
    bootloader_notices = copy_distribution_notices(pyinstaller, out)
    if not any('copying' in name.lower() for name in bootloader_notices):
        raise SystemExit('PyInstaller COPYING text, including its bootloader exception, was not found.')
    inventory.append({
        'name': 'PyInstaller', 'version': pyinstaller.version, 'scope': 'frozen-application-bootloader',
        'license': pyinstaller.metadata.get('License-Expression') or pyinstaller.metadata.get('License', 'See COPYING'),
        'notices': bootloader_notices,
    })
    inventory.append({
        'name': 'Python', 'version': sys.version.split()[0], 'scope': 'embedded-interpreter',
        'license': 'See matching CPython license and bundled third-party notices',
        'notices': copy_python_notices(out),
    })
    for name in ('LICENSE', 'THIRD_PARTY_NOTICES.md'):
        shutil.copyfile(name, out / name)
    native = native_notices(distributions, inventory, out)
    missing = [item['name'] for item in inventory if not item['notices']]
    if missing:
        raise SystemExit('Dependency notice texts missing: ' + ', '.join(missing))
    (out / 'inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')
    (out / 'REVIEW_REQUIRED.json').write_text(json.dumps({
        'status': 'matching-notice-materials-collected',
        'native_components': native,
        'items': [],
        'scope': 'Collected notice materials are matched to installed versions. Verify the final frozen artifact '
                 'contains the recorded components and dynamically replaceable LGPL libraries; this is not a complete native SBOM. '
                 'Apple system libraries are not redistributed. Missing known notice materials fail collection.',
    }, indent=2) + '\n')
    print('Bundled license files:', len([p for p in out.rglob('*') if p.is_file()]))
    print('Matching dependency/native notice materials collected; final artifact scope recorded in REVIEW_REQUIRED.json.')


if __name__ == '__main__':
    main()

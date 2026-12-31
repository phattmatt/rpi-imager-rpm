#!/usr/bin/env python3
"""Validate a release tag and built packages before preparing publication files."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import urllib.request


def query(command: list[str]) -> str:
    return subprocess.check_output(command, text=True).strip()


def validate_tag(tag: str, upstream: str, release: str) -> None:
    expected = f'rpm-v{upstream}-{release}'
    if tag != expected:
        raise SystemExit(f'Release tag {tag!r} does not match spec: expected {expected!r}')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--tag', required=True)
    parser.add_argument('--rpm', nargs=2, action='append', required=True, metavar=('FEDORA', 'PATH'))
    args = parser.parse_args()
    spec = Path('rpi-imager.spec')
    match = re.search(r'^%global upstream_version\s+(\S+)$', spec.read_text(), re.M)
    if not match:
        raise SystemExit('Could not find upstream_version in the spec')
    upstream = match.group(1)
    base = ['rpmspec', '-q', '--srpm']
    release = query(base + ['--define', 'dist %{nil}', '--qf', '%{RELEASE}', str(spec)])
    validate_tag(args.tag, upstream, release)
    fmt = '%{NAME}-%{VERSION}-%{RELEASE}'
    packages = {}
    for fedora, filename in args.rpm:
        path = Path(filename)
        expected = query(base + ['--define', f'dist .fc{fedora}', '--qf', fmt, str(spec)])
        actual = query(['rpm', '-qp', '--qf', fmt, str(path)])
        if actual != expected:
            raise SystemExit(f'Built RPM {actual!r} does not match spec {expected!r}')
        arch = query(['rpm', '-qp', '--qf', '%{ARCH}', str(path)])
        if arch != 'x86_64':
            raise SystemExit(f'Unexpected binary architecture: {arch}')
        if path.name in packages:
            raise SystemExit(f'Duplicate release filename: {path.name}')
        packages[path.name] = (path, f'- Fedora {fedora}: `{actual}.{arch}`')
    request = urllib.request.Request(
        f'https://api.github.com/repos/raspberrypi/rpi-imager/releases/tags/v{upstream}',
        headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'rpi-imager-rpm'})
    with urllib.request.urlopen(request, timeout=30) as response:
        metadata = json.load(response)
    if metadata.get('draft') or metadata.get('tag_name') != f'v{upstream}':
        raise SystemExit('Upstream release metadata does not match the requested release')
    prerelease = bool(metadata.get('prerelease'))
    directory = Path('release')
    directory.mkdir(exist_ok=True)
    for path, _ in packages.values():
        shutil.copy2(path, directory / path.name)
    listing = '\n'.join(line for _, line in packages.values())
    note = '> This package tracks an upstream prerelease.\n\n' if prerelease else ''
    (directory / 'notes.md').write_text(
        f'Automated RPM build for upstream tag `v{upstream}`.\n\n{note}'
        f'Install the binary RPM for your Fedora release:\n\n{listing}\n\n')
    with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
        output.write(f'prerelease={str(prerelease).lower()}\n')
        output.write(f'release_name={args.tag}' + (' (prerelease)' if prerelease else '') + '\n')


if __name__ == '__main__':
    main()

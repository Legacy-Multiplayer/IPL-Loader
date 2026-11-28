"""Package the Lua includes and examples for a versioned GitHub release."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?', args.tag):
        parser.error('Use a version tag such as v1.1.3')
    root = Path(__file__).resolve().parents[2]
    output = root / 'dist'
    output.mkdir(exist_ok=True)
    archive = output / f'IPL-Loader-{args.tag}.zip'
    sources = [root / name for name in ('README.md', 'LICENSE')]
    for folder in ('includes', 'examples', 'docs'):
        sources.extend(file for file in (root / folder).rglob('*') if file.is_file() and '__pycache__' not in file.parts)
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as package:
        for file in sorted(sources):
            package.write(file, file.relative_to(root).as_posix())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (output / 'SHA256SUMS').write_text(f'{digest}  {archive.name}\n', encoding='utf-8')
    config = json.loads((root / 'lmp-package.json').read_text(encoding='utf-8'))
    files = []
    for file in sorted(sources):
        name = file.relative_to(root).as_posix()
        if name.startswith(('includes/', 'resources/', 'assets/')):
            files.append({'from': name, 'to': name})
        elif name.startswith('examples/'):
            files.append({'from': name, 'to': 'examples/IPL-Loader/' + name[len('examples/'):], 'kind': 'example'})
    config.update(version=args.tag[1:], artifacts=[{
        'platform': 'universal', 'format': 'zip', 'sha256': digest,
        'url': f"https://github.com/{config['repository']}/releases/download/{args.tag}/{archive.name}",
        'files': files,
    }])
    (output / 'lmp.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    print('Prepared', archive.name)


if __name__ == '__main__':
    main()

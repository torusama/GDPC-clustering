"""Package only the local helper and its dotenv dependency, never workspace data."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def main():
    folder = Path(__file__).resolve().parent
    manifest = json.loads((folder / 'package.json').read_text(encoding='utf-8'))
    output = folder.parents[1] / 'tmp' / 'gdpc-env-bridge.vsix'
    output.parent.mkdir(exist_ok=True)
    version = manifest['version']
    vsix_manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
 <Metadata><Identity Language="en-US" Id="gdpc-env-bridge" Version="{version}" Publisher="gdpc-local"/>
 <DisplayName>GDPC local .env for Colab</DisplayName><Description xml:space="preserve">Local workspace W&amp;B environment for Colab notebooks.</Description><Tags>notebook,colab</Tags><Categories>Notebooks</Categories><GalleryFlags>Public</GalleryFlags></Metadata>
 <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
 <Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>'''
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('extension.vsixmanifest', vsix_manifest)
        archive.writestr('[Content_Types].xml', '''<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/><Default Extension="js" ContentType="application/javascript"/><Default Extension="md" ContentType="text/markdown"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>''')
        for name in ('package.json', 'extension.js', 'bridge.js', 'README.md'):
            archive.write(folder / name, 'extension/' + name)
        dependency = folder / 'node_modules' / 'dotenv'
        if not (dependency / 'package.json').is_file():
            raise FileNotFoundError('Run npm ci in tools/vscode-env-bridge first.')
        for entry in sorted(dependency.rglob('*')):
            if entry.is_file():
                archive.write(entry, 'extension/node_modules/dotenv/' + entry.relative_to(dependency).as_posix())
    print('Created tmp/gdpc-env-bridge.vsix')


if __name__ == '__main__':
    main()

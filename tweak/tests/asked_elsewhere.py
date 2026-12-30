#!/usr/bin/env python3
"""swift-perception in a program that leaves clang's ___isPlatformVersionAtLeast to iOS (Chick-fil-A): the question goes to the library, which answers by who
asks. A program without such a library keeps iOS's answer. Patching once more changes nothing."""
from pathlib import Path
import subprocess
import tempfile

from parity_macho import macho

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / 'build/tweak/host/encore-patch'
USES = 'int check(int, int, int, int) __asm__("___isPlatformVersionAtLeast"); int run(void) { return check(2, 17, 0, 0); }'
PERCEPTION = 'const char kept[] __attribute__((used)) = "\\0_PerceptionRegistrar\\0PerceptionCore\\0";'


def build(path, install, source, *flags):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['clang', '-target', 'arm64-apple-macos13', '-dynamiclib', '-nostdlib', '-lSystem', '-Wl,-headerpad,0x400', *flags,
                    '-install_name', install, '-x', 'c', '-', '-o', path], input=source, text=True, check=True, capture_output=True)


def asks(program):
    return next((e['name'], e['leaf']) for e in macho.parse_imports(program.read_bytes())['entries'] if 'ersion' in e['name'] or 'platform' in e['name'])


def test(work):
    build(work / 'compat.dylib', '/usr/lib/EncoreApps16.dylib', 'int a(void) __asm__("_encore_platform_at_least"); int a(void) { return 0; }')
    for name in ('forced.txt', 'catalog.tsv', 'split-overlays.txt', 'findings.tsv'):
        (work / name).write_text('')
    for name, extra, wanted in (('with', PERCEPTION, ('_encore_platform_at_least', 'EncoreApps16')), ('without', '', ('___isPlatformVersionAtLeast', None))):
        for chained in ('-Wl,-fixup_chains', '-Wl,-no_fixup_chains'):
            app = work / (name + chained[5:7])
            build(app / 'Main', '@rpath/Main', USES + extra, '-Wl,-U,___isPlatformVersionAtLeast', chained)
            for again in ((), ('--again',)):
                out = work / (app.name + '-out' + str(len(again)))
                subprocess.run([TOOL, 'rewrite', app, out, work, work / 'compat.dylib', '--findings', work / 'findings.tsv', *again], check=True, capture_output=True)
                if not (out / 'Main').exists():         # the older format, and nothing to change
                    assert name == 'without' and chained.endswith('-no_fixup_chains')
                    break
                assert asks(out / 'Main') == wanted, (name, chained, again, asks(out / 'Main'))
                app = out


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp))
    print('A question asked elsewhere passed')

#!/usr/bin/env python3
"""swift-perception in one program, the question for the version in another: clang's ___isPlatformVersionAtLeast is one function for all of an app's
programs, so that of a framework may be the one (Chick-fil-A). The framework's import is answered by who asks then, and only then."""
from pathlib import Path
import subprocess
import tempfile

from parity_macho import macho

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / 'build/tweak/host/encore-patch'
ASKS = '__attribute__((weak_import)) extern int ask(int, void *) __asm__("__availability_version_check"); __attribute__((weak)) int check(void) __asm__("_same_for_all"); int check(void) { return ask(0, 0); }'
USES = 'int check(void) __asm__("_same_for_all"); int run(void) { return check(); }'
PERCEPTION = 'const char kept[] __attribute__((used)) = "\\0_PerceptionRegistrar\\0PerceptionCore\\0";'


def build(path, install, source, *links, chained=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['clang', '-target', 'arm64-apple-macos13', '-dynamiclib', '-Wl,%s,-headerpad,0x400' % ('-fixup_chains' if chained else '-no_fixup_chains'),
                    '-install_name', install, *links, '-x', 'c', '-', '-o', path], input=source, text=True, check=True)


def asks(program):
    if b'__availability_version_check\0' in program.read_bytes() and not macho.has_chained_fixups(program.read_bytes()):
        return '__availability_version_check'
    return next(e['name'] for e in macho.parse_imports(program.read_bytes())['entries'] if e['name'].endswith('_check'))


def test(work):
    build(work / 'compat.dylib', '/usr/lib/EncoreApps16.dylib', 'int a(void) __asm__("_encore_perception_check"); int a(void) { return 0; } int b(void) __asm__("_encore_observation_check"); int b(void) { return 0; }')
    for name in ('forced.txt', 'catalog.tsv', 'split-overlays.txt', 'findings.tsv'):
        (work / name).write_text('')
    for name, extra, wanted in (('with', PERCEPTION, '_encore_perception_check'), ('older', PERCEPTION, '_encore_perception_check'), ('without', '', '__availability_version_check')):
        app = work / name
        build(app / 'Frameworks/Other.framework/Other', '@rpath/Other.framework/Other', ASKS, chained=name != 'older')       # the older format of fixups too
        build(app / 'Main', '@rpath/Main', USES + extra, app / 'Frameworks/Other.framework/Other')
        source = app
        for again in ((), ('--again',)):
            out = work / (name + '-out' + str(len(again)))
            subprocess.run([TOOL, 'rewrite', source, out, work, work / 'compat.dylib', '--findings', work / 'findings.tsv', *again], check=True, capture_output=True)
            changed = out / 'Frameworks/Other.framework/Other'
            assert asks(changed if changed.exists() else source / 'Frameworks/Other.framework/Other') == wanted, (name, again)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp))
    print('A question asked elsewhere passed')

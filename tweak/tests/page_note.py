#!/usr/bin/env python3
"""What the App Store's page of an app says: pageNote() itself, on a Mac."""
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
START = '''
#import <Foundation/Foundation.h>
static NSString *ELText(NSString *english, NSString *chinese) { return english; }
'''
END = '''
static void check(NSString *got, NSString *want, int line) {
    if (got != want && ![got isEqualToString:want]) { NSLog(@"line %d: %@, not %@", line, got, want); exit(1); }
}
#define IS(want, ...) check(pageNote(__VA_ARGS__), want, __LINE__)
int main(void) { @autoreleasepool {
    // not on the phone
    IS(nil, @"16.0", @"2", nil, nil, NO, @"16.5.0");
    IS(nil, @"16.5", @"2", nil, nil, NO, @"16.5.0");
    IS(nil, @"9.0", @"2", nil, nil, NO, @"16.5.0");
    IS(@"Needs iOS 16.6, will be patched", @"16.6", @"2", nil, nil, NO, @"16.5.0");
    IS(@"Needs iOS 18, will be patched", @"18.0", @"2", nil, nil, NO, @"16.5.0");
    IS(@"Needs iOS 17.4, will be patched", @"17.4", @"2", nil, nil, NO, @"16.5.0");
    IS(@"Needs iOS 18, will be patched", @"18.0", @"2", nil, nil, NO, @"17.0.0");
    IS(nil, @"17.0", @"2", nil, nil, NO, @"17.0.0");
    IS(@"Needs iOS 26, will be patched", @"26.0", @"2", nil, nil, NO, @"16.5.0");
    // this version is on the phone
    IS(@"Waiting to be patched", @"18.0", @"1.10", @"1.10", @"waiting", YES, @"16.5.0");
    IS(@"Waiting to be patched", @"18.0", @"1.10", @"1.10", nil, YES, @"16.5.0");
    IS(@"Couldn\u2019t be patched, see Encore Lite", @"18.0", @"1.10", @"1.10", @"failed", YES, @"16.5.0");
    IS(@"Patched by Encore Lite", @"18.0", @"1.10", @"1.10", @"patched", YES, @"16.5.0");
    IS(@"Patched by Encore Lite", @"18.0", @"1.9", @"1.10", @"outdated", YES, @"16.5.0");
    IS(@"Not patched, patch it in Encore Lite", @"18.0", @"1.10", @"1.10", @"restored", NO, @"16.5.0");
    IS(nil, @"18.0", @"1.10", @"1.10", @"elsewhere", NO, @"16.5.0");
    IS(nil, @"18.0", @"1.10", @"1.10", nil, NO, @"16.5.0");
    // an older one is
    IS(@"Needs iOS 18, will be patched", @"18.0", @"1.10", @"1.9", @"patched", YES, @"16.5.0");
    IS(@"Needs iOS 18, will be patched", @"18.0", @"1.10", @"1.9", nil, YES, @"16.5.0");
    IS(@"Newest needs iOS 18, pick it in Encore Lite", @"18.0", @"1.10", @"1.9", nil, NO, @"16.5.0");
    IS(@"Needs iOS 26, will be patched", @"26.0", @"1.10", @"1.9", @"patched", YES, @"16.5.0");
    IS(nil, @"16.0", @"1.10", @"1.9", nil, NO, @"16.5.0");
    // an answer without the version
    IS(nil, nil, @"2", nil, nil, NO, @"16.5.0");
    IS(nil, (id)NSNull.null, @"2", nil, nil, NO, @"16.5.0");
    puts("Page note passed");
} }
'''


def main():
    source = (HERE.parent / 'store/EncoreStore.m').read_text()
    function = re.search(r'^static NSString \*pageNote\(.*?^\}\n', source, re.M | re.S)[0]
    with tempfile.TemporaryDirectory() as folder:
        code, program = Path(folder, 'note.m'), Path(folder, 'note')
        code.write_text(START + function + END)
        subprocess.run(['clang', '-fobjc-arc', '-Wall', '-Werror', '-I', HERE.parent, '-framework', 'Foundation', code, '-o', program], check=True)
        subprocess.run([program], check=True)


if __name__ == '__main__':
    main()

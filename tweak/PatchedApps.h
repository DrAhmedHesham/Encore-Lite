// Which apps encore-patch patches by itself after an update, by identifier: those it patched before, and new ones that wait for it. Only these are
// updated to versions for a newer iOS. encore-patch writes them (publish in patcher/main.mm) for EncoreInstaller, EncoreStore and the control app.
// The file is with Encore Lite's own data: the sandbox of appstored and the App Store does not let them read /private/var/tmp.
#pragma once
#import <Foundation/Foundation.h>
#include <dlfcn.h>

#define EL_PATCHED_FILE @"/usr/share/encore-lite/patched.plist"
// What was done to each app that has something to do with Encore Lite, by identifier: `state` of status.plist (report in patcher/main.mm). For the
// App Store's pages.
#define EL_STATES_FILE @"/usr/share/encore-lite/states.plist"

// The folder of the jailbreak that holds this program or library, whichever kind it is: "" on rootful, /var/jb, or the one of RootHide.
static inline NSString *ELRootOf(NSString *own) {
    for (NSString *below in @[@"/usr/lib/", @"/Library/", @"/Applications/"]) {
        NSRange at = [own rangeOfString:below options:NSBackwardsSearch];
        if (at.length) return [own substringToIndex:at.location];
    }
    return @"/var/jb";
}
static inline NSArray<NSString *> *ELPatchedIn(NSString *file) {
    NSArray *all = [NSArray arrayWithContentsOfFile:file];
    return [[all ?: @[] filteredArrayUsingPredicate:[NSPredicate predicateWithFormat:@"SELF MATCHES %@", @"[A-Za-z0-9._-]+"]] sortedArrayUsingSelector:@selector(compare:)];
}
static inline NSString *ELOwnFile(NSString *file) {
    static NSString *root; static dispatch_once_t once;
    dispatch_once(&once, ^{ Dl_info own; root = ELRootOf(dladdr(&once, &own) && own.dli_fname ? @(own.dli_fname) : @""); });
    return [root stringByAppendingString:file];
}
static inline NSArray<NSString *> *ELPatchedApps(void) { return ELPatchedIn(ELOwnFile(EL_PATCHED_FILE)); }
static inline NSDictionary<NSString *, NSString *> *ELAppStates(void) { return [NSDictionary dictionaryWithContentsOfFile:ELOwnFile(EL_STATES_FILE)]; }

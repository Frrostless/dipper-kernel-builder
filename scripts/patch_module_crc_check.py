#!/usr/bin/env python3
"""kernel/module.c: let a kernel built from the published sources load vendor modules.

Xiaomi's check_version() refuses a module on any symbol CRC mismatch. The vendor
.ko files carry the CRCs of Xiaomi's internal tree, which the published tree does
not reproduce, so with the check in place they can never load. Keep the refusal as
the default and make it an opt-in: with version_mismatch_ok=1 (kernel command line,
or /sys/module/module/parameters/version_mismatch_ok) a mismatching module loads
and one line is logged for it instead of one per symbol.
"""
import sys

ANCHOR = 'static const char vermagic[] = VERMAGIC_STRING;\n'
DECL = ANCHOR + '''
/*
 * Vendor modules are built against the vendor kernel; a kernel built from the
 * published sources does not reproduce all of their symbol CRCs. They are
 * refused unless version_mismatch_ok is set (kernel command line or sysfs).
 */
static int version_mismatch_ok;
module_param(version_mismatch_ok, int, 0644);
static struct module *last_mismatch;
'''

OLD = '''bad_version:
\tpr_warn("%s: disagrees about version of symbol %s\\n",
\t       mod->name, symname);
\treturn 0;
'''
NEW = '''bad_version:
\tif (!version_mismatch_ok) {
\t\tpr_warn("%s: disagrees about version of symbol %s\\n",
\t\t       mod->name, symname);
\t\treturn 0;
\t}
\tif (last_mismatch != mod) {\t/* module_mutex serializes loads */
\t\tlast_mismatch = mod;
\t\tpr_warn("%s: built against the vendor kernel, symbol CRCs differ; loading anyway (version_mismatch_ok=1)\\n",
\t\t\tmod->name);
\t}
\treturn 1;
'''


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    with open(path) as f:
        text = f.read()
    if 'version_mismatch_ok' in text:
        print(f'{path}: already patched')
        return
    if text.count(ANCHOR) != 1 or text.count(OLD) != 1:
        sys.exit(f'PATCH FAIL: {path}: anchors not found exactly once '
                 f'(vermagic {text.count(ANCHOR)}, bad_version {text.count(OLD)})')
    text = text.replace(ANCHOR, DECL).replace(OLD, NEW)
    with open(path, 'w') as f:
        f.write(text)
    print(f'patched {path}: symbol CRC mismatch refuses unless version_mismatch_ok=1')


if __name__ == '__main__':
    main()

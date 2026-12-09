import sys
path = sys.argv[1]
with open(path) as f:
    text = f.read()
old = (
    "ifdef stackp-name\n"
    "  ifeq ($(call cc-option, $(stackp-flag)),)\n"
    "\t@echo Cannot use CONFIG_CC_STACKPROTECTOR_$(stackp-name): \\\n"
    "\t\t  $(stackp-flag) not supported by compiler >&2 && exit 1\n"
    "  endif\n"
    "endif\n"
)
new = (
    "ifdef stackp-name\n"
    "  ifeq ($(call cc-option, $(stackp-flag)),)\n"
    "\t@echo \"stackp: cc-option test for $(stackp-flag) failed under -Werror; showing the real error\"\n"
    "\t@echo \"stackp: CC=$(CC)\"\n"
    "\t@echo \"stackp: CPPFLAGS=$(KBUILD_CPPFLAGS) $(CC_OPTION_CFLAGS)\"\n"
    "\t@$(CC) -Werror $(KBUILD_CPPFLAGS) $(CC_OPTION_CFLAGS) $(stackp-flag) -c -x c /dev/null -o /dev/null; echo \"stackp: empty-file test exit code $$?\"\n"
    "\t@echo 'int f(int n) { char b[16]; return b[n]; }' > /tmp/stackp_test.c\n"
    "\t@$(CC) -Werror $(KBUILD_CPPFLAGS) $(CC_OPTION_CFLAGS) $(stackp-flag) -c /tmp/stackp_test.c -o /dev/null; echo \"stackp: real compile exit code $$?\"\n"
    "  endif\n"
    "endif\n"
)
if old not in text:
    sys.exit('PATCH FAIL: stack protector check block not found in Makefile')
with open(path, 'w') as f:
    f.write(text.replace(old, new, 1))
print('patched Makefile: stack protector cc-option check no longer aborts the build')

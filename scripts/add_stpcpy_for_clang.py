with open('lib/string.c', 'r') as f:
    content = f.read()
func = '''
char *stpcpy(char *dest, const char *src)
{
	while ((*dest++ = *src++) != '\0')
		/* nothing */;
	return --dest;
}
EXPORT_SYMBOL(stpcpy);
'''
content = content.replace('EXPORT_SYMBOL(strcpy);', 'EXPORT_SYMBOL(strcpy);' + func)
with open('lib/string.c', 'w') as f:
    f.write(content)
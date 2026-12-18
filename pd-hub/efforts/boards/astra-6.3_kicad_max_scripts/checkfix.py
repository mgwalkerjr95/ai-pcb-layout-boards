from board import *
readrouting('work/result')
exec(open('work/patch.py').read())
generate()

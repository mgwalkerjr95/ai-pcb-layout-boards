import sys,subprocess,re
# pg.py file.pdf regex -> lists pages; pg.py file.pdf N out.png -> render
f=sys.argv[1]
if sys.argv[2].isdigit():
    r=sys.argv[4] if len(sys.argv)>4 else '90'
    subprocess.run(['pdftoppm','-r',r,'-f',sys.argv[2],'-l',sys.argv[2],'-png','-singlefile',f,sys.argv[3]])
else:
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True).stdout.decode(errors='replace').split('\f')
    for i,p in enumerate(t,1):
        for m in re.finditer(sys.argv[2],p): print(i,p[max(0,m.start()-30):m.end()+60].replace('\n',' ')[:160])

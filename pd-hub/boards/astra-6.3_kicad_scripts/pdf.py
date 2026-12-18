import pymupdf,sys
p=pymupdf.open('sch.pdf');print(len(p))
for k in sys.argv[1:]:p[int(k)].get_pixmap(matrix=pymupdf.Matrix(1.05,1.05)).save('s'+k+'.png')

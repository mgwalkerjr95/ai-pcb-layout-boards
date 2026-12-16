exec(open('change.py').read().split("rep('layout")[0])
rep('layout.py',[(' if ref[0] in \'CJL\'',""" if ref=='J2':
  for pad in many(fo,'pad'):
   if one(pad,'drill')[1:]==[1.8]:
    one(pad,'drill')[1]=1.6
    one(pad,'size')[1:]=[1.6,1.6]
  one(fo,'descr')[1]='TE 1-2199230-6 Key M, drawing C-2199230 rev B3'
 if ref[0] in 'CJL'"""),(' props=\'\'\'',""" if ref in ['J1','J2','U1']:
  one(fo,'model')[1]='${KIPRJMOD}/Models/'+{'J1':'TypeC','J2':'KeyM','U1':'JMS583'}[ref]+'.wrl'
 props='''""")])
rep('board.py',[('for n,x,y,w,dr in vias:',"""for x in range(36,109,6):
 for y in [1.2,26.8]:via(G,x,y)
for x in [36,108.8]:
 for y in [6.8,10.2,17.8,21.2]:via(G,x,y)
for x in (50,66,82,98):via(G,x,14)
for n,x,y,w,dr in vias:""")])

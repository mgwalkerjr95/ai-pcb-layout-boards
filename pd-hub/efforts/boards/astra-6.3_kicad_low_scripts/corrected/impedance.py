s=open('wide.cpp').read().replace('n.size()<=5?.25','n.size()<=5&&n.substr(0,3)!="LED"?.39').replace('int k=id(t.n);','''bool diff=t.w==.39;
 string twin=t.n;twin.back()=twin.back()=='N'?'P':'N';int mate=diff?ids.at(twin):-1;
 int k=id(t.n);''').replace('j-i<35','j-i<(diff?13:35)').replace('for(int dx=-28','double sep=1.5;for(int dx=-28').replace(' r=min(r,.05*sqrt',' if(a[q].id==mate)sep=min(sep,.05*sqrt(dx*dx+dy*dy));\n r=min(r,.05*sqrt').replace(' }}\n r=max',''' }
 if(diff){
 double target=sep<.3?sep-.125:sep<.4?.175+(sep-.3)*.55:sep<.5?.23+(sep-.4)*.45:sep<.64?.275+(sep-.5)*.32:sep<.9?.32+(sep-.64)*.154:sep<1.2?.36+(sep-.9)*.067:.39;
 r=min(r,round(target*100)*.005);
 }
 }
 r=max''')
open('imp.cpp','w').write(s)

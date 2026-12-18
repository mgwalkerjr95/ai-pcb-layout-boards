p='rt.cpp'
s=open('rt0').read().replace('=.45;', '=.35;').replace('via[k]<.321','via[k]<.286').replace('dist(n)<.329','dist(n)<.278').replace('dv[k%A]<.225?135:15','dv[k%A]<.175?54:15').replace('dv[k%A]<.225?230:0','dv[k%A]<.175?100:0').replace('if(n==id("GND"))return 0;','if(pl==1)return 0;').replace('if(n==vin||n==v5)pr=48','if(n==vin||n==v5)pr=108').replace('if(n==g)pr=180','if(n==g)pr=390').replace('if(s=="V33")pr=210','if(s=="V33")pr=385').replace('250000','120000').replace('750000','1200000').replace('dc+=mode?5:24','dc+=mode?3:8').replace('(mode||zz<2)','(mode||zz<2||(!hi&&!pw))').replace('hi?520:400','hi?430:255').replace('return m>=.15?.15:.1;','return m>=.15&&pw?.15:.1;').replace('if(d<.1599)','if(d<.155)').replace('if(d<.212)dc+=2','if(d<.189)dc+=1').replace('if(pl){\n if(goal','if(pl){\n if(goal')
s=s.replace('if(via[k]<.286)','if(via[k]<.286)').replace('double r=1.45+w','double r=1.45+w')
s=s.replace('int g=id','int g=id').replace('if(y<16.4','if(y<16.4')
s=s.replace('if(pl){\n if(pl==1)return 0;\n return 0;', '''if(pl){
 if(pl==1)return 0;
 int a=X(k),b=Y(k);
 if(n==4)return 10*(max({406-a,a-844,0})+max({266-b,b-474,0}));
 if(n==3)return 9*min(max(0,606-b),max({406-a,176-b,0}));
 return 0;''')
s=s.replace('for(int j=0;j<8;j++){','for(int j=0;j<8;j++){')
s=s.replace('cost[h]<=c+10','cost[h]<=c+10')
s=s.replace('if(pl&&a.z==2&&n==g)continue;', 'if(pl&&a.z==2&&n==g)continue;')
open(p,'w').write(s)

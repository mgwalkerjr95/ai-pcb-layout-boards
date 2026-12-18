s=open('design7').read().replace("R(t-2,65,'EN'","R(t-6,65,'EN'").replace("R(t,65,'IRQ'","R(t-6,66,'IRQ'").replace("t-3.7,68,f","t-3.95,68,f")
open('design.py','w').write(s)
s=open('rt8').read()
s=s.replace('if(t!="-")pads[n].push_back({x,y,z,w,h,r,p});','''if(t!="-"){
 if((t=="SRC1"||t=="SRC2"||t=="IS1"||t=="IS2"||t=="VBUS1"||t=="VBUS2")&&r[0]=='U'){
   int alias=id(t+"s");pads[alias].push_back({x,y,z,w,h,r,p});
 }else pads[n].push_back({x,y,z,w,h,r,p});}''')
s=s.replace('if(done.count(n)||pads[n].empty())continue;','''if(done.count(n)||pads[n].empty())continue;
 if(s.back()=='s'){
 auto &ls=pads[id(s.substr(0,s.size()-1))];
 for(auto a:ls)if((a.r[0]=='R'&&s.substr(0,3)!="SRC"&&a.w>=1.2)||(s.substr(0,3)=="SRC"&&a.r[0]=='Q'&&a.p=="2")){
 pads[n].push_back(a);break;
 }
 }''')
s=s.replace('if(override.count(s))','if(s.back()==\'s\')pr=222;if(override.count(s))')
s=s.replace('auto v=findpath(a,b,n,pl,0);','int m=s.back()==\'s\'?id(s.substr(0,s.size()-1)):n; auto v=findpath(a,b,m,pl,0);').replace('v=findpath(a,b,n,pl,1);','v=findpath(a,b,m,pl,1);')
s=s.replace('for(auto s:tracks)cout<<nm[s.n]',"for(auto s:tracks)cout<<(nm[s.n].back()=='s'?nm[s.n].substr(0,nm[s.n].size()-1):nm[s.n])")
s=s.replace('if(w>','if(w>')
s=s.replace('mode?6:28','mode?7:25').replace('480)?32:0','480)?28:0')
s=s.replace('if(soft)dc+=pen','if(soft)dc+=pen').replace('if(d<.164)','if(d<.161)')
s=s.replace('if(soft){place(n,-1);','if(soft){place(n,-1);')
s=s.replace('if(hits)','if(hits)')
open('rt.cpp','w').write(s)

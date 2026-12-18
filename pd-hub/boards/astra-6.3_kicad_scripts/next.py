s=open('neg0').read().replace('via?8:4','via?11:4').replace('via?21:8','via?21:11').replace('if(d<.153)','if(d<.166)').replace('*11/10','*15/10').replace('mode?3:8','mode?12:52').replace('if(iter<1)cerr','cerr').replace('if(!hits)break','if(!hits)break').replace('pen=25+iter*12','pen=26+iter*17').replace('if(soft&&d<.15)continue;', 'if(soft&&d<.15)continue;').replace('1200000','2350000').replace('120000','180000')
s=s.replace('if(!pad)tracks.push_back(s);','if(!pad)tracks.push_back(s);')
s=s.replace('if(!pad&&pairnet','if(!pad&&pairnet')
s=s.replace('ifstream in("fixed");','''for(int n=1;n<=ids.size();n++)for(auto a:pads[n]){
 if((a.r=="J5"||a.r=="J6")&&a.p=="A5" || a.r=="D18"&&a.p=="2" || a.r=="D31"&&a.p=="2" || (a.r=="U14"||a.r=="U11")&&(a.p=="16"||a.p=="17")) {
 double px=round(a.x*10)/10,py=round(a.y*10)/10;
 draw({n,px,py,px,py,3,.35},true,true);
 }}
 ifstream in("fixed");''')
s=s.replace('if(hard)','if(hard)').replace('if(via[k]>.27)','if(via[k]>.27)')
open('rt.cpp','w').write(s)
p='design.py'
s=open(p).read().replace('47.4,34','48,34').replace("R(X+5,Y+7.9","R(X+2.9,Y+7.9").replace("b[1]=='OVAL'","b[1] in ('OVAL','POLYGON')").replace("n,'green','LINK',-1.6);led(x+7","n,'green','LINK',1.75);led(x+7")
open(p,'w').write(s)
p='fixed.py';s=open(p).read().replace('47.4,34.5','48,34.5').replace('47.4,35.4','48,36');open(p,'w').write(s)
p='board.py';s=open(p).read().replace('62,70,','62,72,').replace('83,70,','83,72,').replace('(fp_lib_table(version 7)(lib(name "Strait")','(fp_lib_table\\n (version 7)\\n (lib (name "Strait")').replace('zone(\'V5\',\'In2\',rect(0,0,100,80))','zone(\'V5\',\'In2\',rect(0,0,100,80),1,.12)').replace('rect(40,26,85,48),3','rect(40,26,85,48),3,.11')
open(p,'w').write(s)

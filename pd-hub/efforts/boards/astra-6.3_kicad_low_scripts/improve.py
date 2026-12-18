s=open('vip/r.cpp').read().replace('if(p==end||','if((!n.plane&&p==end)||')
s=s.replace('int dirs[]','''unsigned char mate[M];
int dirs[]''').replace('n.paths.clear();n.bad=0;', '''n.paths.clear();n.bad=0;
 bool paired=n.n.size()<=5&&n.n.find("_")!=string::npos;
 if(paired){
 string m=n.n;m.back()=m.back()=='P'?'N':'P';
 fill(mate,mate+M,30);
 for(auto &path:nets[ids.at(m)].paths)for(int p:path)if(p<M)
 for(int dx=-13;dx<=13;dx++)for(int dy=-13;dy<=13;dy++){
 int q=p+dx+dy*W;if(q<0||q>=M)continue;int d=round(sqrt(dx*dx+dy*dy));
 mate[q]=min((int)mate[q],d);
 }
 }
 ''').replace('int lim=0;', '''int lim=0;bool paired=n.n.size()<=5&&n.n.find("_")!=string::npos;''').replace('nd+=a.hist','''if(paired&&i!=8)nd+=min(9,abs((int)mate[u]-8)*2);
 nd+=a.hist''').replace('dist(u,end)*12/10','dist(u,end)*(paired?17:12)/10').replace('40+iter*16','30+iter*12')
open('pairs/r.cpp','w').write(s)

s=open('rev/r.cpp').read().replace('4.5:k==1?7.8:11.2','4.0:k==1?7.1:10.01').replace('if(v.pad||','if((v.pad&&v.pad!=n.id)||').replace('if(d<6.8)g[p+M].pad=-1;', '''if(d<(th?7:6.0-1e-6)){int &v=g[p+M].pad;v=th||(v&&v!=id)?-1:id;}''').replace('5.5:3.4','5.5:3.05').replace('mt19937 rng','''for(int x:{1000,1140,1600})for(int i=x-74;i<=x+74;i++)for(int j=0;j<=122;j++){
 int p=i+W*(x==1000?j:H-j);g[p+M].pad=-1;if(abs(i-x)<=72&&j<=120)g[p].pad=-1;
 }
 mt19937 rng''').replace('15+iter*6','40+iter*16').replace('500:110','500:120').replace('5400000','6400000').replace('iter<60','iter<100').replace('cerr<<iter','if(iter%5==0){for(int k:dirty)cerr<<nets[k].n<<" ";cerr<<endl;}cerr<<iter')
open('vip/r.cpp','w').write(s)

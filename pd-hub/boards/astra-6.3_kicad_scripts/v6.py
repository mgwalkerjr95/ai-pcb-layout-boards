s=open('rt4').read().replace('if(via[k]>.20)doVia(k,n);','''if(via[k]>.20)doVia(k,n);else {
 for(auto ss:tracks)if(ss.n==n&&ss.z==4&&hypot(X(k)*.1-ss.x,Y(k)*.1-ss.y)<.38){
 for(int z=0;z<3;z++)if(find(w.path.begin(),w.path.end(),k+z*A)!=w.path.end())
  {tracks.push_back({n,X(k)*.1,Y(k)*.1,ss.x,ss.y,z,.1});}
 break;
 }
 }''')
open('rt.cpp','w').write(s)

#include <algorithm>
#include<cmath>
#include<cstdio>
const int W=220,H=150;double v[W][H],eps[H];
double solve(int gap,int width,bool air){
 // 10 um grid, 210 um laminate. Flat mask upper approximation.
 int x0=gap/2,x1=x0+width;
 for(int y=0;y<H;y++)eps[y]=air?1:(y<21?4.5:y<26?3.5:1);
 for(auto&a:v)for(auto&t:a)t=0;
 for(int x=x0;x<=x1;x++)for(int y=21;y<=25;y++)v[x][y]=1;
 for(int n=0;n<540;n++){
 double err=0;
 for(int x=1;x<W-1;x++)for(int y=1;y<H-1;y++){
 if(x>=x0&&x<=x1&&y>=21&&y<=25)continue;
 double a=eps[y],b=eps[y-1];
 double d=(v[x-1][y]+v[x+1][y])*.25+(a*v[x][y+1]+b*v[x][y-1])/(2*(a+b))-v[x][y];
 v[x][y]+=1.94*d;err=fmax(err,fabs(d));}
 if(err<1e-7)break;}
 double e=0;
 for(int x=0;x<W-1;x++)for(int y=0;y<H-1;y++)e+=eps[y]*pow(v[x][y+1]-v[x][y],2)+.5*(eps[y]+(y?eps[y-1]:0))*pow(v[x+1][y]-v[x][y],2);
 return e;
}
int main(){for(int a:{30,36,40,44,50,56,64,74,90,120,200}){int l=12,h=std::min(a-10,54);while(h-l>=2){int w=(l+h)/4*2;double z=753.46/sqrt(solve(a-w,w,true)*solve(a-w,w,false));printf("%d %d %d %.2f\n",a,w,a-w,z);fflush(stdout);if(z>90)l=w+2;else h=w;}}}

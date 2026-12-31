#include <cassert>
#include <array>
#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;
struct Floors {int plain,unblocked;};
Floors floorOf(int a,int b){
 int missing=8191^(a|b), top=missing?31-__builtin_clz(missing):-1;int n=__builtin_popcount(missing);
 auto policy=[&](bool unblock){int x=a,y=b,len=0,lead[13];while(x||y){int *p=&x,*q=&y;if((!x)||(y&&__builtin_clz(y)<__builtin_clz(x)))swap(p,q);
  if(unblock&&*q&&__builtin_ctz(*q)>top&&__builtin_ctz(*p)<31-__builtin_clz(*q))swap(p,q);
  int r=31-__builtin_clz(*p);*p^=1<<r; if(*q)*q&=*q-1;lead[len++]=r;}
  sort(lead,lead+min(len,n));int m=missing,loss=0;for(int i=0;i<min(len,n);i++){int candidates=m&~((1<<(lead[i]+1))-1);if(candidates){loss++;m^=candidates&-candidates;}}return len-loss;};
 int p=policy(false);return {p,max(p,policy(true))};
}
int lowmask(int x){return x&63;}
struct Pair{int a,b;};
vector<Pair> all(int n){vector<Pair> r;for(int a=0;a<1<<n;a++)for(int b=0;b<1<<n;b++)if(!(a&b))r.push_back({a,b});return r;}
string name(int h,int xs=0){string s;const string ranks[]={"2","3","4","5","6","7","8","9","10","V","D","R","A"};for(int i=12;i>=0;i--)if(h&(1<<i))s+=ranks[i];s+=string(xs,'x');return s.empty()?"-":s;}
int main(){auto upper=all(7),lower=all(6);long long count=0,oldOver=0,plainOver=0,maxUnder=0,onlyAll=0;int shown=0;for(auto [A,B]:upper){A<<=6;B<<=6;array<array<Floors,64>,64> floors;
 for(auto [a,b]:lower)floors[a][b]=floorOf(A|a,B|b);
 for(auto [a,b]:lower){int free=63^(a|b),n=__builtin_popcount(free);int minP[7][7],minU[7][7];for(auto& x:minP)fill(x,x+7,99);for(auto& x:minU)fill(x,x+7,99);
  // for every compatible assignment, collect lower bounds by count
  for(int x=free;;x=(x-1)&free){int rest=free^x,k=__builtin_popcount(x);for(int y=rest;;y=(y-1)&rest){int l=__builtin_popcount(y);auto f=floors[a|x][b|y];minP[k][l]=min(minP[k][l],f.plain);minU[k][l]=min(minU[k][l],f.unblocked);if(!y)break;}if(!x)break;}
  int x=0,rem=free;
  for(int k=0;k<=n;k++){int y=0,r=rem;for(int l=0;l<=n-k;l++){if(k+l&&A+a+x+B+b+y){auto f=floors[a|x][b|y];int old=f.unblocked>f.plain?max(f.plain,minU[k][l]):f.plain;count++;
   if(f.plain>minP[k][l])plainOver++;
   if(old>minU[k][l]){oldOver++;if(shown++<30)cout<<name(A|a,k)<<" / "<<name(B|b,l)<<" concrete "<<name(A|a|x)<<" / "<<name(B|b|y)<<" old "<<old<<" true "<<minU[k][l]<<" p "<<f.plain<<" u "<<f.unblocked<<" minP "<<minP[k][l]<<endl;}
   if(old<minU[k][l])maxUnder++;
   }if(r){int z=r&-r;y|=z;r^=z;}}
   if(rem){int z=rem&-rem;x|=z;rem^=z;}
  }
 }
}
cout<<"count "<<count<<" over "<<oldOver<<" plainOver "<<plainOver<<" under "<<maxUnder<<endl;
}

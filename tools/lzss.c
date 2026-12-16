// 블링스 2 IPK 압축 = LZSS(창 4096, 시작 0xFEE, 0 채움, 깃발 LSB 먼저 1=글자). unlz: 쓴 바이트 수 · enlz: 압축 크기(사슬 해시)
#include <string.h>
__declspec(dllexport) int unlz(const unsigned char*s,int n,unsigned char*d,int m){unsigned char w[4096];memset(w,0,4096);int r=0xFEE,i=0,o=0;unsigned f=0;
 while(o<m){f>>=1;if(!(f&256)){if(i>=n)break;f=s[i++]|0xFF00;}
  if(f&1){if(i>=n)break;d[o++]=w[r]=s[i++];r=(r+1)&4095;}
  else{if(i+1>=n)break;int a=s[i++],b=s[i++];a|=(b&0xF0)<<4;b=(b&15)+3;for(int k=0;k<b&&o<m;k++){unsigned char c=w[(a+k)&4095];d[o++]=w[r]=c;r=(r+1)&4095;}}}
 return o;}
// 최적 조합: 자리마다 가장 긴 일치를 찾고 뒤에서부터 비트 수(글자 9, 일치 17)가 최소인 길을 고름
#include <stdlib.h>
__declspec(dllexport) int enlz(const unsigned char*s,int n,unsigned char*d){
 int B=4096;unsigned char*t=(unsigned char*)calloc(B+n+32,1);memcpy(t+B,s,n);t+=B;int*H=(int*)malloc(65536*4),*P=(int*)malloc((n+1)*4),*bl=(int*)malloc((n+1)*4),*bp=(int*)malloc((n+1)*4),*c=(int*)malloc((n+1)*4),*ch=(int*)malloc((n+1)*4);
 for(int i=0;i<65536;i++)H[i]=-1000000;
 for(int i=0;i<n;i++){int mx=n-i<18?n-i:18,b=0,q=0;bl[i]=0;if(mx<3)continue;unsigned h=((t[i]<<8)^(t[i+1]<<4)^t[i+2])&65535;
  for(int p=H[h];p>=0&&i-p<=4078;p=P[p]){int l=0;while(l<mx&&t[p+l]==t[i+l])l++;if(l>b){b=l;q=p;if(l==mx)break;}}
  if(b<mx&&i<4000){int l=0;while(l<mx&&t[i+l]==0)l++;if(l>b&&l>=3){b=l;q=-19;}}          // 처음의 0 채움
  bl[i]=b;bp[i]=q;P[i]=H[h];H[h]=i;}
 c[n]=0;for(int i=n-1;i>=0;i--){c[i]=c[i+1]+9;ch[i]=1;for(int l=3;l<=bl[i];l++)if(c[i+l]+17<=c[i]){c[i]=c[i+l]+17;ch[i]=l;}}
 int o=0,fp=0,fb=8;for(int i=0;i<n;){if(fb==8){fp=o++;d[fp]=0;fb=0;}if(ch[i]==1){d[fp]|=1<<fb;d[o++]=t[i];}else{int a=(0xFEE + bp[i] + 0x1000) & 4095;a=((0xFEE + (bp[i]&4095)) & 4095);d[o++]=a&255;d[o++]=((a>>4)&0xF0)|(ch[i]-3);}fb++;i+=ch[i];}
 free(t-B);free(H);free(P);free(bl);free(bp);free(c);free(ch);return o;}

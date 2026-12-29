#include <d3d11.h>
#include <d3dcompiler.h>
#include <cstdio>
#include <cmath>
#include <vector>
#include <chrono>
#include <io.h>
#include <fcntl.h>
#include <algorithm>
using namespace std;
#define CHECK(x) {HRESULT hr=(x); if(FAILED(hr)){fprintf(stderr,"line %d: %08x\n",__LINE__,(int)hr); exit(1);}}
ID3D11Device* dev;
ID3D11DeviceContext* ctx;
ID3DBlob* compile(const char *entry, const char *target){
 ID3DBlob *res=nullptr,*err=nullptr;
 HRESULT hr=D3DCompileFromFile(L"bent.hlsl",nullptr,nullptr,entry,target,D3DCOMPILE_OPTIMIZATION_LEVEL3,0,&res,&err);
 if(err)fprintf(stderr,"%s\n",(char*)err->GetBufferPointer());
 if(FAILED(hr))exit(6);
 return res;
}
ID3D11VertexShader* vs(const char *name){
 auto c=compile(name,"vs_5_0");
 ID3D11VertexShader* v;
 CHECK(dev->CreateVertexShader(c->GetBufferPointer(),c->GetBufferSize(),nullptr,&v)); c->Release();return v;
}
ID3D11PixelShader* ps(const char *name){
 auto c=compile(name,"ps_5_0");
 ID3D11PixelShader* v;
 CHECK(dev->CreatePixelShader(c->GetBufferPointer(),c->GetBufferSize(),nullptr,&v)); c->Release();return v;
}
struct Target{
 ID3D11Texture2D* tex=nullptr; ID3D11RenderTargetView* rt=nullptr;ID3D11ShaderResourceView* srv=nullptr; ID3D11DepthStencilView* depth=nullptr;
 int w,h;
 Target(int width,int height,DXGI_FORMAT fmt=DXGI_FORMAT_R16G16B16A16_FLOAT,int kind=0,void* data=nullptr):w(width),h(height){
 D3D11_TEXTURE2D_DESC desc={};
 desc.Width=w;desc.Height=h;desc.MipLevels=desc.ArraySize=desc.SampleDesc.Count=1;desc.Format=fmt;
 desc.Usage=kind==1?D3D11_USAGE_STAGING:D3D11_USAGE_DEFAULT;
 desc.BindFlags=kind==1?0:kind==2?D3D11_BIND_DEPTH_STENCIL:data?D3D11_BIND_SHADER_RESOURCE:D3D11_BIND_RENDER_TARGET|D3D11_BIND_SHADER_RESOURCE;
 desc.CPUAccessFlags=kind==1?D3D11_CPU_ACCESS_READ:0;
 D3D11_SUBRESOURCE_DATA init={data,(UINT)w,0};
 CHECK(dev->CreateTexture2D(&desc,data?&init:nullptr,&tex));
 if(kind==2)CHECK(dev->CreateDepthStencilView(tex,nullptr,&depth));
 if(!kind){
 if(!data)CHECK(dev->CreateRenderTargetView(tex,nullptr,&rt));
 CHECK(dev->CreateShaderResourceView(tex,nullptr,&srv));}
 }
 void draw(ID3D11VertexShader* vertex, ID3D11PixelShader* pixel, Target* a=nullptr, Target* b=nullptr,Target* c=nullptr,Target* z=nullptr,int count=0){
 ctx->OMSetRenderTargets(1,&rt,z?z->depth:nullptr);
 D3D11_VIEWPORT vp={0,0,(float)w,(float)h,0,1};
 ctx->RSSetViewports(1,&vp);
 ctx->VSSetShader(vertex,nullptr,0);ctx->PSSetShader(pixel,nullptr,0);
 ID3D11ShaderResourceView* src[]={a?a->srv:nullptr,b?b->srv:nullptr,c?c->srv:nullptr};
 ctx->PSSetShaderResources(0,3,src);
 if(count)ctx->DrawIndexed(count,0,0);else ctx->Draw(3,0);
 ID3D11ShaderResourceView* off[3]={};
 ctx->PSSetShaderResources(0,3,off);
 }
};
int main(int argc,char**argv){
 if(argc<6)return 1;
 _setmode(_fileno(stdout),_O_BINARY);
 int n=atoi(argv[1]),ss=atoi(argv[2]),lo=atoi(argv[3]),hi=atoi(argv[4]),step=atoi(argv[5]),size=n*ss;
 auto fin=fopen(argc>6?argv[6]:"full.bin","rb"); if(!fin)return 2;
 CHECK(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&dev,nullptr,&ctx));
 auto flat=vs("screen"),metal=vs("sculpt"),stars=vs("dust");
 auto bg=ps("sky"),chrome=ps("metal"),spark=ps("spark"),down=ps("reduce"),blur1=ps("blurX"),blur2=ps("blurY"),post=ps("finish"),convert=ps("nv12");
 bool video=argc>=8;int nx=video?n/4:n,ny=video?n*3/2:n;
 Target scene(size,size),z(size,size,DXGI_FORMAT_D32_FLOAT,2),reduced(n/4,n/4),tmp(n/4,n/4),bloom(n/4,n/4);
 Target final(n,n,DXGI_FORMAT_R8G8B8A8_UNORM);
 vector<unsigned char> title(2048*2048);
 auto tf=fopen("type.raw","rb"); if(!tf)return 3;fread(title.data(),1,title.size(),tf);fclose(tf);
 Target type(2048,2048,DXGI_FORMAT_R8_UNORM,0,title.data());
 Target yuv(nx,ny,DXGI_FORMAT_R8G8B8A8_UNORM);
 vector<unsigned char> buf(nx*ny*4);
 const int Q=4; Target* staging[Q];
 for(auto &t:staging)t=new Target(nx,ny,DXGI_FORMAT_R8G8B8A8_UNORM,1);
 D3D11_SAMPLER_DESC sd={};sd.Filter=D3D11_FILTER_MIN_MAG_MIP_LINEAR; sd.AddressU=sd.AddressV=sd.AddressW=D3D11_TEXTURE_ADDRESS_CLAMP;sd.MaxLOD=D3D11_FLOAT32_MAX;
 ID3D11SamplerState* sampler; CHECK(dev->CreateSamplerState(&sd,&sampler));ctx->PSSetSamplers(0,1,&sampler);
 D3D11_RASTERIZER_DESC rd={};rd.FillMode=D3D11_FILL_SOLID;rd.CullMode=D3D11_CULL_NONE;rd.DepthClipEnable=TRUE;
 ID3D11RasterizerState* rs; CHECK(dev->CreateRasterizerState(&rd,&rs));ctx->RSSetState(rs);
 ctx->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
 float params[80]={};D3D11_BUFFER_DESC bd={};bd.ByteWidth=sizeof(params);bd.BindFlags=D3D11_BIND_CONSTANT_BUFFER;
 ID3D11Buffer *cb,*ib,*particles;CHECK(dev->CreateBuffer(&bd,nullptr,&cb));ctx->VSSetConstantBuffers(0,1,&cb);ctx->PSSetConstantBuffers(0,1,&cb);
 vector<int> ids;
 auto quad=[&](int i,int j){ids.insert(ids.end(),{i,i+1,j,j,i+1,j+1});};
 for(int i=0;i<512;i++)for(int j=0;j<80;j++)quad(i*81+j,(i+1)*81+j);
 auto makeBuffer=[&](ID3D11Buffer**buf){
 bd.ByteWidth=UINT(ids.size()*4);bd.BindFlags=D3D11_BIND_INDEX_BUFFER;D3D11_SUBRESOURCE_DATA d={ids.data(),0,0};CHECK(dev->CreateBuffer(&bd,&d,buf));};
 makeBuffer(&ib);int count=(int)ids.size();ids.clear();
 for(int i=0;i<1500;i++)quad(i*4,i*4+2);makeBuffer(&particles);
 D3D11_BLEND_DESC blend={};auto &r=blend.RenderTarget[0];r.BlendEnable=TRUE;r.SrcBlend=r.DestBlend=r.SrcBlendAlpha=r.DestBlendAlpha=D3D11_BLEND_ONE;r.BlendOp=r.BlendOpAlpha=D3D11_BLEND_OP_ADD;r.RenderTargetWriteMask=15;
 ID3D11BlendState* additive;CHECK(dev->CreateBlendState(&blend,&additive));
 auto start=chrono::steady_clock::now();
 auto flush=[&](int k){
 D3D11_MAPPED_SUBRESOURCE map;
 CHECK(ctx->Map(staging[k%Q]->tex,0,D3D11_MAP_READ,0,&map));
 for(int y=0;y<ny;y++)memcpy(buf.data()+y*nx*4,(char*)map.pData+y*map.RowPitch,4*nx);
 if(fwrite(buf.data(),1,buf.size(),stdout)!=buf.size())exit(4);
 ctx->Unmap(staging[k%Q]->tex,0);
 };
 int k=0;
 for(int f=lo;f<hi;f+=step,k++){
 fseek(fin,f*sizeof(params),SEEK_SET);
 if(fread(params,1,sizeof(params),fin)!=sizeof(params))return 5;
 params[46]=1.0f/n;params[47]=(float)ss;
 ctx->UpdateSubresource(cb,0,nullptr,params,0,0);
 ctx->ClearDepthStencilView(z.depth,D3D11_CLEAR_DEPTH,1,0);
 scene.draw(flat,bg);
 ctx->IASetIndexBuffer(ib,DXGI_FORMAT_R32_UINT,0);
 scene.draw(metal,chrome,nullptr,nullptr,nullptr,&z,count);
 ctx->OMSetBlendState(additive,nullptr,-1);
 ctx->IASetIndexBuffer(particles,DXGI_FORMAT_R32_UINT,0);
 scene.draw(stars,spark,nullptr,nullptr,nullptr,nullptr,(int)ids.size());
 ctx->OMSetBlendState(nullptr,nullptr,-1);
 reduced.draw(flat,down,&scene);tmp.draw(flat,blur1,&reduced);bloom.draw(flat,blur2,&tmp);
 final.draw(flat,post,&scene,&bloom,&type);
 if(video)yuv.draw(flat,convert,&final);
 ctx->CopyResource(staging[k%Q]->tex,video?yuv.tex:final.tex);
 if(k>=Q-1)flush(k-Q+1);
 if(k%150==149)fprintf(stderr,"%d at %.2ffps\n",k+1,(k+1)/chrono::duration<double>(chrono::steady_clock::now()-start).count());
 }
 for(int i=max(0,k-Q+1);i<k;i++)flush(i);
 fprintf(stderr,"%d frames, %.2fs\n",k,chrono::duration<double>(chrono::steady_clock::now()-start).count());
 return 0;
}





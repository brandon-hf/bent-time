#include "voices.h"
#include <thread>
int main(int argc,char**argv){
 ifstream in("notes.txt");int N;in>>N;Event e;
 vector<Event> all;
 while(in>>e.k>>e.t>>e.d>>e.n>>e.v>>e.style>>e.bend>>e.pan>>e.r>>e.src)all.push_back(e);
 vector<thread> batch;
 for(int i:{6,2,4,7,8,5,0,1,3}){
  if(argc==1||string(argv[1]).find(char('0'+i))!=string::npos)
   batch.emplace_back(render,i,N,cref(all));
  if(batch.size()==3){for(auto& t:batch)t.join();batch.clear();}
 }
 for(auto& t:batch)t.join();
}

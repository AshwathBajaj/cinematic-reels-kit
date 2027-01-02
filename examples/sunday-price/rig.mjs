import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const lib=await import(pathToFileURL(path.resolve(process.argv[2]||'../block-engine','scripts/render_preview.mjs')));
const ep=JSON.parse(fs.readFileSync('episode.json','utf8').replace(/^\uFEFF/,''));
const engine=lib.buildDeclarativeEpisodeBuilder(ep);
let cast={};
for (const c of engine.castEntries){
 const pal=engine.castAvatarConfig(c).__rig.pal;
 const hair=lib.hairChunks(({nora:'ponytail',hale:'side_part',edith:'bun',crane:'short'})[c.id]);
 const list=ep.shots.flatMap((s,i)=>s.actors.some(a=>a.castId===c.id)?[i]:[]);
 let samples=[];
 for (let i of list){
  let shot=ep.shots[i],idx=shot.actors.findIndex(a=>a.castId===c.id);
  for(let f=0;f<shot.durationSec*24;f++){
   let m=lib.sampleActorMotion(ep,i,idx,f/24);
   samples.push([m.headYaw,m.headPitch,m.roll,m.armLPitch,m.armRPitch].map(x=>Number((x||0).toFixed(4))))
  }
 }
 cast[c.id]={hair,pal,samples};
}
fs.writeFileSync('cast.json',JSON.stringify(cast))

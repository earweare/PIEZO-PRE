const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'PIEZO-PRE-0.7-HYBRIDE.html'),'utf8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1];
const els=new Map();const noop=()=>{};function elem(id){const e={id,value:'',checked:false,style:{},children:[],innerHTML:'',textContent:'',disabled:false,hidden:false,classList:{toggle:noop,add:noop,remove:noop},add(v){this.children.push(v)},append(...v){this.children.push(...v)},getBoundingClientRect:()=>({width:900,height:330,left:0}),getContext:()=>new Proxy({}, {get:(t,p)=>t[p]||noop,set:(t,p,v)=>(t[p]=v,true)}),click:noop};return e}
for(let m of html.matchAll(/\bid="([^"]+)"/g))els.set(m[1],elem(m[1]));
let opts=(v,x)=>({text:v,value:x}), context={document:{getElementById(id){assert(els.has(id),id);return els.get(id)},createElement:()=>elem('new'),createTextNode:x=>x},Option:function(v,x){return opts(v,x)},ResizeObserver:class{constructor(f){this.f=f}observe(){}},devicePixelRatio:1,Blob:class{},URL:{createObjectURL:()=>'',revokeObjectURL:noop},setTimeout:noop,console};
vm.createContext(context);vm.runInContext(code,context);
const e=x=>els.get(x),run=x=>vm.runInContext(x,context);
assert(e('gainReal').textContent.includes('19,79'));assert(e('noise').textContent.includes('1,474'));
e('cp').onchange({target:{value:'0.1'}});e('cc').onchange({target:{value:'2000'}});e('preset').onclick();assert(run('s().cp')===.1);assert(run('s().arch')==='Q');assert(run('s().gain')===30);
e('abs').onclick();assert(run('rel')===false);e('b').onclick();assert(run('s().cp')===1);e('cp').onchange({target:{value:'47'}});e('preset').onclick();assert(run('s().arch')==='V');e('a').onclick();assert(run('s().cp')===.1);assert(run('s().cc')===2000);
e('rel').onclick();assert(run('rel'));assert(!e('results').innerHTML.includes('NaN'));assert(!e('noise').textContent.includes('NaN'));
console.log('HYBRIDE HTML A/B, selects Cp/Cc, presets, Q/V, relative/absolute, calculated result: PASS (DOM/canvas mocked; not a visual browser test).');

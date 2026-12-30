const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'PIEZO-PRE-0.8-MUDHAR.html'),'utf8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1];
const els=new Map();const noop=()=>{};function elem(id){const e={id,value:'',checked:false,style:{},children:[],innerHTML:'',textContent:'',disabled:false,hidden:false,classList:{toggle:noop,add:noop,remove:noop},add(v){this.children.push(v)},append(...v){this.children.push(...v)},getBoundingClientRect:()=>({width:900,height:330,left:0}),getContext:()=>new Proxy({}, {get:(t,p)=>t[p]||noop,set:(t,p,v)=>(t[p]=v,true)}),click:noop};return e}
for(let m of html.matchAll(/\bid="([^"]+)"/g))els.set(m[1],elem(m[1]));
let opts=(v,x)=>({text:v,value:x}), context={document:{getElementById(id){assert(els.has(id),id);return els.get(id)},createElement:()=>elem('new'),createTextNode:x=>x},Option:function(v,x){return opts(v,x)},ResizeObserver:class{constructor(f){this.f=f}observe(){}},devicePixelRatio:1,Blob:class{},URL:{createObjectURL:()=>'',revokeObjectURL:noop},setTimeout:noop,console};
vm.createContext(context);vm.runInContext(code,context);
const e=x=>els.get(x),run=x=>vm.runInContext(x,context);
assert(e('results').innerHTML.includes('7,590'));
e('cp').onchange({target:{value:'0.1'}});e('rail').onchange({target:{value:'15'}});e('bjt').onchange({target:{value:'22'}});e('absolute').onclick();assert(run('u.rail')===15&&run('u.cp')===.1&&run('rel')===false);assert(e('warn').textContent.includes('expérimental'));e('relative').onclick();assert(run('rel'));assert(!e('results').innerHTML.includes('NaN'));console.log('UI: options/rail/Rin/absolute-relative PASS (mock DOM/canvas, no visual browser)');

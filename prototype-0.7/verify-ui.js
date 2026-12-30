const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'PIEZO-PRE-0.7-LAB.html'),'utf8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1];
const els=new Map();const noop=()=>{};function elem(id){const e={id,value:'',checked:false,style:{},children:[],innerHTML:'',textContent:'',disabled:false,hidden:false,classList:{toggle:noop,add:noop,remove:noop},add(v){this.children.push(v)},append(...v){this.children.push(...v)},getBoundingClientRect:()=>({width:900,height:330,left:0}),getContext:()=>new Proxy({}, {get:(t,p)=>t[p]||noop,set:(t,p,v)=>(t[p]=v,true)}),click:noop};return e}
for(let m of html.matchAll(/\bid="([^"]+)"/g))els.set(m[1],elem(m[1]));
let opts=(v,x)=>({text:v,value:x}), context={document:{getElementById(id){assert(els.has(id),id);return els.get(id)},createElement:()=>elem('new'),createTextNode:x=>x},Option:function(v,x){return opts(v,x)},ResizeObserver:class{constructor(f){this.f=f}observe(){}},devicePixelRatio:1,Blob:class{},URL:{createObjectURL:()=>'',revokeObjectURL:noop},setTimeout:noop,console};
vm.createContext(context);vm.runInContext(code,context);
const e=x=>els.get(x),run=x=>vm.runInContext(x,context);
assert(e('results').innerHTML.includes('19,81 dB'));assert(e('results').innerHTML.includes('Mudhar'));assert(e('results').innerHTML.includes('PURE'));
e('cp').onchange({target:{value:'0.1'}});e('cc').onchange({target:{value:'2000'}});e('abs').onclick();assert(run('s().cp')===.1);assert(e('results').innerHTML.includes('Écart'));
e('signalType').onchange({target:{value:'Q'}});e('signal').oninput({target:{value:'100'}});assert(Math.abs(run('volts()')-1)<1e-12);
e('b').onclick();assert(run('s().cp')===1);e('cp').onchange({target:{value:47}});e('a').onclick();assert(run('s().cp')===.1);assert(run('s().cc')===2000);
e('reset').onclick();e('rel').onclick();assert(run('s().cp')===10);assert(e('recText').innerHTML.includes('PURE'));e('apply').onclick();assert(e('saveStatus').textContent.includes('canal A'));
e('export').onclick();assert(e('saveStatus').textContent.includes('Export'));run('hoverX=20;draw()');assert(e('hover').textContent.includes('Hz'));
assert(!Object.values(els).some(x=>x?.innerHTML?.includes('NaN')));
console.log('JavaScript initialisation, 4 curves/data, Cp/Cc, charge/voltage, A/B, absolute/relative, recommendation, export, hover: PASS (DOM/canvas mocked; not a visual browser test).');

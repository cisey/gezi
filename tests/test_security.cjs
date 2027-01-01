'use strict';
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
const root=path.join(__dirname,'..'), read=f=>fs.readFileSync(path.join(root,f),'utf8');
const app=read('app.js'), guide=read('rehberler/rehber.js');
function extract(source,name){
 const re=new RegExp('  function '+name+'\\([\\s\\S]*?\\n  \\}');
 const m=source.match(re);assert.ok(m,name);return m[0];
}
function sourceFn(source,name){
 return vm.runInNewContext('('+extract(source,name)+')',{URL,Number});
}
const datasets=['data/yerler.json','data/yerler_diger.json'].flatMap(f=>JSON.parse(read(f)));
test('both actual consumers retain all currently published source URLs and reject synthetic unsafe ones',()=>{
 assert.equal(datasets.length,15780);
 const vals=[['wiki','https://tr.wikipedia.org/wiki/Test'],['image','https://upload.wikimedia.org/wikipedia/commons/Test.jpg'],['portal','https://www.kulturportali.gov.tr/turkiye/test'],['maps','https://www.google.com/maps/search/?api=1&query=39%2C32']];
 for(const source of [app,guide]){
  const safe=sourceFn(source,'safePublicUrl');
  for(const [kind,url] of vals){
   assert.equal(safe(url,kind),url);
   for(const v of ['javascript:/*/wiki/test*/0','data:text/html,marker','https://evil.invalid/wiki/test','https://tr.wikipedia.org@evil.invalid/wiki/test','http://tr.wikipedia.org/wiki/test','https://tr.wikipedia.org.evil.invalid/wiki/test','https://tr.wikipedia.org:444/wiki/test','https://tr.wikipedia.org/wiki/<mark>',{},null])assert.equal(safe(v,kind),'',String(v));
  }
  for(const r of datasets){
   if(r.wikipedia_tr)assert.equal(safe(r.wikipedia_tr,'wiki'),r.wikipedia_tr);
   if(r.image_url)assert.equal(safe(r.image_url,'image'),r.image_url);
   for(const u of r.kultur_portali_url||[])assert.equal(safe(u,'portal'),u);
  }
 }
});
test('actual data decoration removes unsafe external URLs and bounds numeric input',()=>{
 const code=[extract(app,'safePublicUrl'),extract(app,'foldTr'),extract(app,'hashPlaceId'),extract(app,'decoratePlaces')].join('\n');
 const decorate=vm.runInNewContext(code+'\ndecoratePlaces',{URL,Math,Number,Error});
 const marker='<mark data-security-marker="duration">literal</mark>';
 const [p]=decorate([{id:'a',name:'x',city:'Ankara',lat:39,lon:32,ziyaret_dk:marker,wikipedia_tr:'javascript:0',image_url:'data:marker',kultur_portali_url:['http://www.kulturportali.gov.tr/turkiye/test']}]);
 assert.equal(p.ziyaret_dk,30);assert.equal(p.wikipedia_tr,'');assert.equal(p.image_url,'');assert.equal(p.kultur_portali_url.length,0);
 assert.throws(()=>decorate([{lat:'39',lon:32}]),/koordinat/);
});
test('guide data falls back only to bounded numeric coordinates and preserves valid URL',()=>{
 const code=[extract(guide,'safePublicUrl'),extract(guide,'cleanPlace')].join('\n');
 const clean=vm.runInNewContext(code+'\ncleanPlace',{URL,Number,Math,encodeURIComponent});
 const p=clean({n:'a',la:39,lo:32,l:'javascript:0',w:'data:marker'});
 assert.equal(p.w,'');assert.equal(p.l,'https://www.google.com/maps/search/?api=1&query=39%2C32');
 assert.equal(clean({la:'39',lo:32,l:'javascript:0'}).l,'');
 assert.equal(clean({l:'https://www.google.com/maps?cid=42'}).l,'https://www.google.com/maps?cid=42');
});
test('actual CSV cell serializer escapes formula-like strings, keeps finite negative coordinates and quoted text',()=>{
 const m=app.match(/    const csvCell = ([\s\S]*?\n    \};)/);
 assert.ok(m);
 const csv=vm.runInNewContext('('+m[1].slice(0,-1)+')');
 for(const v of ['=1+1','+1+1','-1+1','@mock',' \t=1+1','\ttext','\rtext','＝1'])assert.equal(csv(v),'"\''+v+'"');
 assert.equal(csv(-32.5),'"-32.5"');assert.equal(csv('A "B"'),'"A ""B"""');
});

// Run with jsdom installed for Node: NODE_PATH=/path/to/node_modules node tests/ui/playground.cjs
const {JSDOM, VirtualConsole}=require('jsdom');
const {readFileSync}=require('node:fs');
const {resolve}=require('node:path');
const assert=require('node:assert/strict');
const html=readFileSync(resolve(__dirname,'../../cf_bypasser/server/playground.html'),'utf8');
const errors=[];
const console=new VirtualConsole();console.on('jsdomError',e=>errors.push(e.message));
const dom=new JSDOM(html,{url:'https://krishna.example/playground',runScripts:'dangerously',virtualConsole:console,beforeParse(w){
 w.AbortController=AbortController;
 w.URL.createObjectURL=()=> 'blob:test-response';w.URL.revokeObjectURL=()=>{};
}});
const w=dom.window, d=w.document, $=id=>d.getElementById(id);
const input=(id,value)=>{$(id).value=value;$(id).dispatchEvent(new w.Event('input'));};
let lastRequest;
const respond=(body,type='application/json',status=200)=>{
 w.fetch=async (url,options)=>{lastRequest={url:new URL(url),options};return {ok:status>=200&&status<300,status,headers:new Headers({'content-type':type}),blob:async()=>new Blob([body],{type})};};
};
async function submit(){
 $('tester').dispatchEvent(new w.Event('submit',{cancelable:true}));
 for(let i=0;i<100&&$('run').disabled;i++)await new Promise(resolve=>setImmediate(resolve));
 assert.equal($('run').disabled,false,'request must finish');
}
(async()=>{
 assert.equal($('endpoint').value,'cookies');
 assert.equal($('empty-state').hidden,false);
 $('tab-html').click();assert.equal($('endpoint').value,'html');
 $('tab-html').dispatchEvent(new w.KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
 assert.equal($('endpoint').value,'fetch');assert.equal(d.activeElement.id,'tab-fetch');
 $('tab-fetch').dispatchEvent(new w.KeyboardEvent('keydown',{key:'Home',bubbles:true}));
 assert.equal($('endpoint').value,'cookies');
 input('url',"https://example.com/query?q=it's&lang=hi");input('token','private-key');input('proxy','http://user:private-pass@proxy.example:8080');
 assert.ok(!$('example').textContent.includes('private-key'));
 assert.ok(!$('example').textContent.includes('private-pass'));
 assert.ok($('example').textContent.includes('YOUR_API_KEY'));
 assert.ok($('example').textContent.includes("'\"'\"'"),'shell quotes must be escaped');
 respond('{"cookies":{"a":"b"},"user_agent":"test"}');await submit();
 assert.equal(lastRequest.url.pathname,'/cookies');
 assert.equal(lastRequest.url.searchParams.get('url'),$('url').value);
 assert.equal(lastRequest.options.headers['x-auth-token'],'private-key');
 assert.equal(lastRequest.url.searchParams.get('proxy'),$('proxy').value);
 assert.equal($('http-status').textContent,'200');assert.equal($('response-state').dataset.state,'success');
 assert.equal($('download').hidden,false);assert.equal($('download').download,'response.json');
 assert.match($('result').textContent,/"a": "b"/);
 $('tab-html').click();respond('<script>window.bad=true</script><h1>Content</h1>','text/html');await submit();
 assert.equal(w.bad,undefined);assert.equal($('result').querySelector('script'),null);
 assert.ok($('result').textContent.includes('<script>'));
 respond('{"detail":"Invalid API key"}','application/json',401);await submit();
 assert.equal($('response-state').dataset.state,'error');assert.equal($('http-status').textContent,'401');
 $('tab-fetch').click();respond('binary','application/octet-stream');await submit();
 assert.equal($('copy-result').disabled,true);assert.equal($('download').hidden,false);
 respond('x'.repeat(260000),'text/plain');await submit();assert.match($('result').textContent,/Preview truncated/);
 w.fetch=async()=>{throw new Error('Network unavailable');};await submit();
 assert.equal($('download').hidden,true);assert.equal($('http-status').textContent,'—');assert.match($('result').textContent,/Network unavailable/);
 const originalTimer=w.setTimeout;
 w.setTimeout=(fn,delay)=>delay===150000?originalTimer(fn,0):originalTimer(fn,delay);
 w.fetch=(url,options)=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(Object.assign(new Error('abort'),{name:'AbortError'}))));
 await submit();assert.match($('result').textContent,/Timed out after 150 seconds/);w.setTimeout=originalTimer;
 let copied='';Object.defineProperty(w.navigator,'clipboard',{configurable:true,value:{writeText:async text=>{copied=text;}}});
 $('copy-code').click();await new Promise(resolve=>setImmediate(resolve));assert.equal(copied,$('example').textContent);
 Object.defineProperty(w.navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw new Error('denied');}}});
 $('copy-code').click();await new Promise(resolve=>setImmediate(resolve));assert.match($('copy-feedback').textContent,/Copy unavailable/);
 const before=$('result').textContent;input('url','file:///etc/passwd');await submit();assert.equal($('result').textContent,before);assert.match($('status').textContent,/HTTP or HTTPS/);
 assert.equal(d.querySelectorAll('[aria-selected="true"]').length,1);
 assert.equal(errors.length,0,errors.join('\n'));
 dom.window.close();process.stdout.write('PASS: tabs, keyboard, request headers, secret redaction, JSON, safe HTML, errors, binary download, truncation, timeout, clipboard, URL validation.\n');
})().catch(error=>{process.stderr.write(error.stack+'\n');dom.window.close();process.exitCode=1;});

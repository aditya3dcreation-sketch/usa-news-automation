const {chromium}=require('playwright');
const [,,mode,out,a,b,step]=process.argv;
(async()=>{const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:1920,height:1080}});
 p.on('console',m=>console.log('PAGE',m.text()));p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});
 await p.goto('http://localhost:8765/index.html');await p.waitForFunction(()=>window.READY,null,{timeout:120000});
 const tm=await p.evaluate(()=>window.TIMING);console.log('TOTAL',tm.total.toFixed(2),JSON.stringify(tm.scenes.map(s=>+s.a.toFixed(2))));
 require('fs').writeFileSync(out+'/timing_out.json',JSON.stringify(tm));
 if(mode==='test'){const ts=a.split(',').map(Number);for(const t of ts){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:`${out}/t_${t}.jpg`,type:'jpeg',quality:85});}}
 else{const fps=30,f0=+a,f1=+b;const t0=Date.now();for(let f=f0;f<f1;f++){await p.evaluate(t=>renderAt(t),f/fps);await p.screenshot({path:`${out}/f_${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});if(f%100==0)console.log('frame',f,((Date.now()-t0)/1000).toFixed(0)+'s');}}
 await br.close();})();

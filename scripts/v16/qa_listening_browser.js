/* Real local kit playback with synthetic ratings only; no human collection. */
const fs=require('fs'),path=require('path'),assert=require('assert'),crypto=require('crypto');
const {spawn}=require('child_process');
const {chromium}=require('../../.qa/v16-listening/node_modules/playwright');
const out=fs.readFileSync('docs/v16/OUTPUT','utf8').trim();
const root=out+'/local-only/listening-kit-v3',dest=process.env.SC203_LISTENING_BROWSER_QA;
if(!dest)throw new Error('Receipt directory required');
const checks=[],errors=[];
const check=(name,passed)=>{checks.push({name,passed:!!passed});assert(passed,name);};
const server=spawn('python3',['scripts/v16/listening_server.py','--public',root+'/public',
  '--responses',dest+'/never-human-responses','--contract',root+'/admin/mapping.json','--port','0']);
(async()=>{
  let browser,page;
  try{
    const url=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(new Error('Preview server timeout')),15000);let s='';
      server.stdout.on('data',x=>{s+=x;const m=s.match(/http:\/\/127\.0\.0\.1:\d+/);if(m){clearTimeout(timer);resolve(m[0]);}});
      server.on('error',reject);
    });
    browser=await chromium.launch({channel:'chrome',headless:true,args:['--autoplay-policy=no-user-gesture-required']});
    const mapping=JSON.parse(fs.readFileSync(root+'/admin/mapping.json'));
    for(const lang of ['vi','en'])for(const block of ['training','block1','block2','exploratory']){
      page=await browser.newPage({viewport:{width:1440,height:1100}});
      page.on('pageerror',e=>errors.push(String(e)));
      page.on('requestfailed',r=>errors.push(r.url()+' '+r.failure().errorText));
      await page.goto(url+'/index.html?config=sc203_'+block+'_'+lang+'.yaml');
      const count=block==='training'?2:block==='exploratory'?7:12;
      await page.waitForFunction(n=>typeof pageManager!=='undefined'&&pageManager&&pageManager.pages.length===n+2&&pageManager.pagesIndex===0,count,{timeout:30000});
      check(block+'_'+lang+'_parser_roster',true);
      await page.evaluate(()=>pageManager.nextPage());
      for(let j=0;j<count;j++){
        await page.locator('.sc203-supplementary fieldset').first().waitFor();
        const cards=page.locator('.sc203-supplementary fieldset'),n=block==='exploratory'?5:7;
        check(block+'_'+lang+'_'+j+'_condition_count',await cards.count()===n);
        if(j===0){
          check(block+'_'+lang+'_missing_answers_block_next',await page.evaluate(()=>{
            const i=pageManager.pagesIndex;pageManager.nextPage();return pageManager.pagesIndex===i;
          }));
          for(let c=0;c<n;c++){
            await cards.nth(c).getByRole('button').click();
            const before=await page.evaluate(()=>pageManager.getCurrentPage().audioContext.currentTime);
            await page.waitForTimeout(100);
            check(block+'_'+lang+'_play_'+c,await page.evaluate(({c,before})=>{
              const p=pageManager.getCurrentPage();return p.currentItem===c&&p.audioContext.state==='running'&&p.audioContext.currentTime>before;
            },{c,before}));
          }
          await page.evaluate(()=>pageManager.getCurrentPage().mushraAudioControl.stop());
          for(let c=0;c<n;c++){
            await cards.nth(c).locator('select').nth(0).selectOption(c===0?'not_present':'cannot_judge');
            await cards.nth(c).locator('select').nth(1).selectOption('rated');
            await cards.nth(c).locator('input').nth(1).fill(String(50+c));
          }
          if(block==='training'||block==='exploratory')await page.screenshot({path:path.join(dest,block+'-'+lang+'.png'),fullPage:true});
        }else{
          await page.evaluate(()=>{
            const p=pageManager.getCurrentPage();
            for(const c of p.mushraAudioControl.getConditions())p.sc203Answers[c.getId()]={
              voice_artifacts:{status:'cannot_judge',score:null},transient_sharpness:{status:'not_present',score:null}};
          });
        }
        check(block+'_'+lang+'_'+j+'_valid',await page.evaluate(()=>pageManager.getCurrentPage().sc203Validate()));
        await page.evaluate(()=>pageManager.nextPage());
      }
      const saved=await page.evaluate(()=>JSON.parse(JSON.stringify(pageManager.session||session)));
      check(block+'_'+lang+'_all_trials_exported',saved.trials.length===count);
      check(block+'_'+lang+'_finite_typed_ratings',saved.trials.every(t=>t.responses.every(r=>typeof r.score==='number'&&Number.isFinite(r.score)&&r.supplementary.voice_artifacts.score===null)));
      saved.synthetic=true;saved.uuid=crypto.randomUUID();saved.testId='sc203_v16_'+block+'_'+lang;
      saved.participant={name:['anonymous_id','consent','headphones','hearing','experience','playback_error'],
        response:[lang==='vi'?'P998':'P999','yes','yes','none','some','no']};
      fs.writeFileSync(path.join(dest,block+'-'+lang+'-synthetic-session.json'),JSON.stringify(saved,null,2));
      const result=await page.evaluate(async saved=>{const r=await fetch('/collect',{method:'POST',body:'sessionJSON='+JSON.stringify(saved)});return r.status;},saved);
      check(block+'_'+lang+'_preview_rejects_collection',result===409);
      await page.close();page=null;
    }
    page=await browser.newPage();await page.goto(url+'/');
    const manifest=JSON.parse(fs.readFileSync(root+'/public/audio-manifest.json'));
    const decoded=await page.evaluate(async files=>{
      const ctx=new AudioContext(),bad=[];
      for(const f of files){const r=await fetch('/'+f.file),a=await ctx.decodeAudioData(await r.arrayBuffer());
        if(a.sampleRate!==ctx.sampleRate||a.numberOfChannels!==2||a.length!==Math.round(10*ctx.sampleRate))bad.push({file:f.file,rate:a.sampleRate,frames:a.length});}
      const context_sample_rate=ctx.sampleRate;await ctx.close();return {count:files.length,bad,context_sample_rate};
    },manifest.files);
    fs.writeFileSync(path.join(dest,'web-audio-decode.json'),JSON.stringify(decoded,null,2));
    check('all_217_real_files_decode_stereo_ten_seconds',decoded.count===217&&!decoded.bad.length);
    check('private_mapping_is_not_served',(await page.request.get(url+'/admin/mapping.json')).status()===404);
    check('no_browser_exceptions',errors.length===0);
    check('no_human_response_directory',!fs.existsSync(dest+'/never-human-responses'));
    fs.writeFileSync(path.join(dest,'browser-result.json'),JSON.stringify({status:'PASS',checks,errors,
      real_B1_audio:true,synthetic_ratings:true,human_sessions:0,subjective_listening_completed:false},null,2));
    console.log(JSON.stringify({status:'PASS',checks:checks.length,decoded:decoded.count}));
  }catch(e){
    if(page&&!page.isClosed())await page.screenshot({path:path.join(dest,'failure.png'),fullPage:true}).catch(()=>{});
    fs.writeFileSync(path.join(dest,'browser-result.json'),JSON.stringify({status:'FAIL',error:String(e),checks,errors},null,2));
    console.error(String(e));process.exitCode=1;
  }finally{if(browser)await browser.close();server.kill('SIGTERM');}
})();

/* Synthetic local-browser integration. No participant data or B1 audio. */
const fs = require('fs'), path = require('path'), assert = require('assert');
const {spawn} = require('child_process');
const {chromium} = require('../../.qa/v16-listening/node_modules/playwright');
const out = fs.readFileSync('docs/v16/OUTPUT', 'utf8').trim();
const dest = process.env.SC203_UI_QA_OUTPUT;
const fixture = process.env.SC203_UI_FIXTURE;
if (!dest) throw new Error('SC203_UI_QA_OUTPUT required');
if (!/^listening-ui-fixture[-a-z0-9]*$/.test(fixture)) throw new Error('Invalid fixture');
const checks = [], errors = [];
const check = (name, passed) => {checks.push({name, passed: !!passed}); assert(passed, name);};
const server = spawn('python3', ['-c',
  "import sys,http.server;sys.path.insert(0,'scripts/v15');import listening_server;http.server.ThreadingHTTPServer.request_queue_size=64;listening_server.main()",
  '--public', out+'/local-only/'+fixture+'/public',
  '--responses', out+'/local-only/'+fixture+'/never-used-responses', '--port', '0']);

(async function () {
  let browser,activePage;
  try {
    const url = await new Promise((resolve, reject) => {
      const timer=setTimeout(()=>reject(new Error('Local fixture server did not start')),15000);
      let output='';server.stdout.on('data',data=>{output+=data.toString();
        const match=output.match(/http:\/\/127\.0\.0\.1:\d+/);
        if(match){clearTimeout(timer);resolve(match[0]);}});
      server.once('error', reject);
    });
    browser=await chromium.launch({channel:'chrome',headless:true,
      args:['--autoplay-policy=no-user-gesture-required']});
    for (const language of ['vi','en']) {
      const page=await browser.newPage({viewport:{width:1440,height:1100}});
      activePage=page;
      page.on('pageerror',error=>errors.push(String(error)));
      page.on('requestfailed',request=>errors.push(request.url()+' '+request.failure().errorText));
      page.on('response',response=>{if(response.status()>=400)errors.push(response.url()+' HTTP'+response.status());});
      await page.goto(url+'/index.html?config=synthetic_'+language+'.yaml');
      await page.waitForFunction(()=>typeof pageManager!=='undefined' && pageManager && pageManager.pages.length===3,
        null,{timeout:15000});
      await page.waitForFunction(()=>pageManager.pagesIndex===0,null,{timeout:15000});
      await page.evaluate(()=>pageManager.nextPage());
      await page.locator('.sc203-supplementary fieldset').first().waitFor();
      check(language+'_seven_blind_conditions',await page.locator('.sc203-supplementary fieldset').count()===7);
      check(language+'_incomplete_blocks_next',await page.evaluate(()=>{
        const i=pageManager.pagesIndex;pageManager.nextPage();return pageManager.pagesIndex===i;
      }));
      check(language+'_visible_validation',await page.locator('[role="alert"]').innerText()!=='');
      const cards=page.locator('.sc203-supplementary fieldset');
      for (let i=0;i<7;i++) {
        const card=cards.nth(i);
        await card.locator('select').nth(0).selectOption(i===0?'not_present':'cannot_judge');
        await card.locator('select').nth(1).selectOption('rated');
        await card.locator('input').nth(1).fill(String(50+i));
      }
      check(language+'_complete_valid',await page.evaluate(()=>pageManager.getCurrentPage().sc203Validate()));
      check(language+'_condition_order_matches_player',await page.evaluate(()=>{
        const p=pageManager.getCurrentPage();return p.mushraAudioControl.getConditions().every((c,i)=>{
          return document.querySelectorAll('.sc203-supplementary fieldset')[i]
            .querySelector('select').id.includes('_'+c.getId()+'_');});
      }));
      // Exercise the new replay control and verify the audio context resumes.
      await cards.nth(2).getByRole('button').click();
      check(language+'_play_condition',await page.evaluate(()=>{
        const p=pageManager.getCurrentPage();return p.currentItem===2 && p.audioContext.state==='running';
      }));
      await page.evaluate(()=>pageManager.getCurrentPage().mushraAudioControl.stop());
      await page.screenshot({path:path.join(dest,language+'-questions.png'),fullPage:true});
      const before=await page.evaluate(()=>JSON.stringify(pageManager.getCurrentPage().sc203Answers));
      await page.evaluate(()=>pageManager.previousPage());
      await page.evaluate(()=>pageManager.nextPage());
      check(language+'_answers_survive_back_navigation',before===await page.evaluate(()=>JSON.stringify(pageManager.getCurrentPage().sc203Answers)));
      check(language+'_restored_field_values',await page.locator('.sc203-supplementary fieldset').nth(3).locator('input').nth(1).inputValue()==='53');
      await page.evaluate(()=>pageManager.nextPage());
      const trial=await page.evaluate(()=>pageManager.session ? pageManager.session.trials[0] : session.trials[0]);
      check(language+'_serialized_seven',trial.responses.length===7);
      check(language+'_numeric_overall_scores',trial.responses.every(r=>typeof r.score==='number'));
      check(language+'_serialized_NA_is_null',trial.responses.every(r=>r.supplementary.voice_artifacts.score===null));
      const saved=JSON.parse(before);
      check(language+'_serialization_uses_blind_ID_not_position',trial.responses.every(r=>
        JSON.stringify(r.supplementary)===JSON.stringify(saved[r.stimulus])));
      fs.writeFileSync(path.join(dest,language+'-synthetic-trial.json'),JSON.stringify({synthetic:true,trial},null,2));
      await page.close();
    }
    check('no_browser_exceptions',errors.length===0);
    fs.writeFileSync(path.join(dest,'browser-result.json'),JSON.stringify({status:'PASS',synthetic:true,
      checks,errors,human_sessions:0,real_B1_audio:false},null,2));
    console.log(JSON.stringify({status:'PASS',checks:checks.length,synthetic:true}));
  } catch(error) {
    if(activePage && !activePage.isClosed()) {
      await activePage.screenshot({path:path.join(dest,'failure.png'),fullPage:true});
      fs.writeFileSync(path.join(dest,'failure-page.txt'),await activePage.locator('body').innerText());
    }
    fs.writeFileSync(path.join(dest,'browser-result.json'),JSON.stringify({status:'FAIL',synthetic:true,
      checks,errors,error:String(error)},null,2));
    console.error(String(error));process.exitCode=1;
  } finally {
    if(browser)await browser.close();server.kill('SIGTERM');
  }
})();

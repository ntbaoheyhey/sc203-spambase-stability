const fs=require('fs'),vm=require('vm'),assert=require('assert');
const root='outputs/v15_20261107T234821Z/local-only/listening-kit-v3/public/';
const sandbox={window:{},console:{log(){}},clearInterval(){}};
vm.runInNewContext(fs.readFileSync(root+'lib/external/yaml/yaml.min.js','utf8'),sandbox);
for(const file of fs.readdirSync(root+'configs')){const p=sandbox.window.YAML.parse(fs.readFileSync(root+'configs/'+file,'utf8'));assert(Array.isArray(p.pages[1]));assert(p.pages[1][0]==='random');assert(p.pages[1].length===(file.includes('training')?3:13));}
vm.runInNewContext(fs.readFileSync(root+'lib/webmushra/business/DataSender.js','utf8'),sandbox);
vm.runInNewContext(fs.readFileSync(root+'lib/webmushra/pages/FinishPage.js','utf8'),sandbox);
for(const status of [200,400,409]){sandbox.config={remoteService:'/collect'};sandbox.XMLHttpRequest=function(){this.status=status;this.responseText=status===200?'':'error';this.open=()=>{};this.setRequestHeader=()=>{};this.send=()=>{};};let message='';const page={dataSender:new sandbox.DataSender(sandbox.config),session:{synthetic:true},errorDiv:{text(s){message=s;}},interval:null};const result=sandbox.FinishPage.prototype.sendResults.call(page);assert(result===(status===200));if(status===409)assert(message.includes('Preview mode: no data saved'));}
console.log(JSON.stringify({status:'PASS',configs:6,http_status_cases:[200,400,409],synthetic:true}));

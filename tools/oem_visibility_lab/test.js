'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),EventEmitter=require('events');
const code=fs.readFileSync(require('path').join(__dirname,'main.js'),'utf8');
async function scenario(privateOffered) {
    const calls=[]; let instance;
    const entries=['public','private'];
    class Fake extends EventEmitter {
        constructor() {super(); instance=this; this.appDescription={application:{entryPoints:entries.map(uuid=>({uuid}))}};
            this.rhmiApplication={getByName:()=>({}),mapEntryState:async uuid=>calls.push('map:'+uuid),openEntryState:async uuid=>calls.push('open:'+uuid)};}
        getEntryPoints(){return (privateOffered?entries:['public']).concat(['foreign']).map(uuid=>({getDescription:()=>({uuid}),init:async()=>calls.push('init:'+uuid),setAvailability:async a=>calls.push(uuid+':'+a)}));}
        async initialized(){calls.push('initialized');}
        async start(){}
        getLastExecutedEntryPointUuid(){return 'public';}
        async registerActive(){calls.push('active');}
        async registerHmiVisible(){calls.push('visible');}
        async registerInactive(){calls.push('inactive');}
        async unregisterHmiVisible(){calls.push('hidden');}
    }
    vm.runInNewContext(code,{require:name=>{assert.strictEqual(name,'oap-sdk/src/core/OnlineApp.js');return Fake;},console,process:{exit:()=>{}}});
    await instance.prepare();
    assert(calls.includes('public:ENABLED')&&calls.includes('open:public'));
    assert.strictEqual(calls.includes('private:ENABLED'),privateOffered);
    assert(!calls.some(x=>x.includes('foreign')));
    await instance.open('foreign');
    assert(!calls.includes('open:foreign'));
    assert.strictEqual(instance.own.size,privateOffered?2:1);
}
(async()=>{await scenario(false);await scenario(true);console.log('PASS: identical handling of offered test entries, foreign entry rejected, own public entry opens (mock SDK only)');})().catch(e=>{console.error(e);process.exitCode=1;});

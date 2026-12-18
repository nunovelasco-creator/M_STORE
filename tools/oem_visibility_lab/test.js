'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),EventEmitter=require('events');
const code=fs.readFileSync(require('path').join(__dirname,'main.js'),'utf8');
async function scenario(opts) {
    const calls=[]; let instance;
    const entries=[{uuid:'public',private:false},{uuid:'private',private:true}];
    const state={id:'1'};
    class Fake extends EventEmitter {
        constructor() {super(); instance=this; this.appDescription={application:{entryPoints:entries}};
            this.startReason=opts.background?'BACKGROUND':'ENTRY_POINT';
            if (!opts.noRhmi) this.rhmiApplication={
                getById:id=>id==='1'?state:null,getByName:()=>{throw new Error('name fallback should not be required');},
                mapEntryState:async (uuid,s)=>{assert.strictEqual(s,state);calls.push('map:'+uuid);},
                openEntryState:async uuid=>{calls.push('open:'+uuid);if(opts.invalid)throw new Error('INVALID_UUID');},
                openState:async s=>{assert.strictEqual(s,state);calls.push('fallback');}};
        }
        getEntryPoints(){return (opts.privateOffered?['public','private']:['public']).concat(['foreign']).map(uuid=>({
            getDescription:()=>({uuid}),init:async()=>{calls.push('init:'+uuid);if(opts.privateHangs&&uuid==='private')return new Promise(()=>{});if(opts.privateFails&&uuid==='private')throw new Error('not available');},
            setAvailability:async a=>calls.push(uuid+':'+a)}));}
        async initialized(){calls.push('initialized');}
        async start(){if(opts.early)this.emit('entryPointExecute',opts.early);this.emit('initialized');}
        getLastExecutedEntryPointUuid(){return opts.last||null;}
        async registerActive(){calls.push('active');}
        async registerHmiVisible(){calls.push('visible');}
        async registerInactive(){calls.push('inactive');}
        async unregisterHmiVisible(){calls.push('hidden');}
    }
    vm.runInNewContext(code,{require:name=>{assert.strictEqual(name,'oap-sdk/src/core/OnlineApp.js');return opts.objectExport?{OnlineApp:Fake}:Fake;},console,setTimeout:(fn,ms)=>setTimeout(fn,opts.privateHangs?15:ms),clearTimeout,process:{exit:()=>{}}});
    await instance.prepare();
    await Promise.resolve();
    assert(calls.includes('initialized'));
    assert(!calls.some(x=>x.includes('foreign')));
    if(opts.noRhmi){assert(!calls.includes('open:public'));return;}
    assert(calls.includes('public:ENABLED'));
    assert.strictEqual(calls.includes('private:ENABLED'),!!opts.privateOffered&&!opts.privateFails&&!opts.privateHangs);
    const expected=opts.early||(opts.background?null:(opts.last||'public'));
    if(expected){
        assert(calls.includes('open:'+expected));
        assert(calls.indexOf('active')<calls.indexOf('initialized'));
        assert(calls.includes('visible'));
        assert.strictEqual(calls.includes('fallback'),!!opts.invalid);
    }else assert(!calls.some(x=>x.startsWith('open:')));
    await instance.open('foreign');
    assert(!calls.includes('open:foreign'));
    assert.strictEqual(instance.own.size,opts.privateOffered&&!opts.privateFails&&!opts.privateHangs?2:1);
    if(expected){await instance.open(expected);assert.strictEqual(calls.filter(x=>x==='open:'+expected).length,1);}
}
(async()=>{
    await scenario({});
    await scenario({privateOffered:true,early:'private'});
    await scenario({privateOffered:true,privateFails:true,last:'public'});
    await scenario({privateOffered:true,privateHangs:true,last:'public'});
    await scenario({invalid:true,objectExport:true});
    await scenario({background:true,last:'public'});
    await scenario({noRhmi:true,background:true});
    console.log('PASS: early tap, foreground startup, private failure isolation, direct own-state fallback, background, both module-export forms, duplicate and foreign entry rejection (mock SDK).');
})().catch(e=>{console.error(e);process.exitCode=1;});

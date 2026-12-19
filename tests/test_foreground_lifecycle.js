'use strict';
const assert=require('assert'), create=require('../tools/foreground_policy/lifecycle');
(async()=>{
    let calls=[], pending=new Map(), id=0;
    const clock={set:f=>{pending.set(++id,f);return id;},clear:i=>pending.delete(i)};
    const run=()=>{const f=[...pending.values()];pending.clear();f.forEach(x=>x());};
    const app={registerActive:()=>calls.push('active'),registerHmiVisible:()=>calls.push('visible'),
        unregisterHmiVisible:()=>calls.push('hidden'),registerInactive:()=>calls.push('inactive')};
    const log={info:()=>{},warn:e=>{throw Error(e);}};
    const p=create(app,log,clock);
    p.change(false);run();await p.settled();assert.deepStrictEqual(calls,[]);
    p.change(true);await p.settled();assert.deepStrictEqual(calls,['active','visible']);
    p.change(false);p.change(true);run();await p.settled();assert(!calls.includes('inactive'));
    p.change(false);run();await p.settled();assert.deepStrictEqual(calls.slice(-2),['hidden','inactive']);
    const before=calls.length;p.change(false);run();await p.settled();assert.equal(calls.length,before);
    p.change(true);await p.settled();assert.deepStrictEqual(calls.slice(-2),['active','visible']);
    p.change(false);p.close();run();await p.settled();assert.deepStrictEqual(calls.slice(-2),['active','visible']);
    console.log('foreground lifecycle: all tests passed');
})().catch(e=>{console.error(e);process.exitCode=1;});

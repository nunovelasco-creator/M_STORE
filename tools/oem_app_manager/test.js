'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const assert = require('assert');
const probe = require('./probe');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'oem-probe-'));
const root = path.join(tmp, 'oap'), dest = path.join(tmp, 'report');
fs.mkdirSync(dest, {mode: 0o700});
function write(p, data) { fs.mkdirSync(path.dirname(p), {recursive: true}); fs.writeFileSync(p, JSON.stringify(data)); }
function app(id, uid, local) {
    write(path.join(root, 'oap_12201/data/apps', id + '.json'), {userId:uid, provisioningCache:{'-enabled':'true','-allowed':'true'}});
    write(path.join(root, 'oap_' + uid, 'source/package.json'), {name:id, version:'1.0.0', mguLocalOnly:local});
    write(path.join(root, 'oap_' + uid, 'rhmiData/application.json'), {application:{uuid:'fixture',entryPoints:[{name:id,textId:'title',uuid:'12345678-1234-1234-1234-123456789abc',private:false}]}});
}
try {
    app('mlaptimer', 12202, false); app('local_fixture', 12203, true);
    const original = fs.readFileSync(path.join(root, 'oap_12202/rhmiData/application.json'));
    const report = probe.run(root, '12201', dest);
    assert.strictEqual(report.complete,true);
    assert.strictEqual(report.apps[0].origin,'local-marker-present');
    assert.strictEqual(report.apps[1].origin,'unverified');
    assert.strictEqual(report.apps[1].visibility,'unknown');
    assert(probe.summarize(report).includes('simulation OK false -> true'));
    assert.strictEqual(report.apps[1].visibilityPlan.state,'dry-run');
    assert.strictEqual(report.apps[1].visibilityPlan.visibilityVerified,false);
    assert.strictEqual(report.apps[0].visibilityPlan,undefined);
    assert.strictEqual(report.apps[1].visibilityPlan.reversibleInMemory,true);
    assert(!probe.summarize(report).includes('local_fixture'));
    assert(fs.readFileSync(path.join(root, 'oap_12202/rhmiData/application.json')).equals(original));
    const lapHome=path.join(root,'oap_12202');
    const originalDoc=JSON.parse(original);
    for(const before of [null,undefined,true,'invalid']) {
        const fixture=JSON.parse(original);
        if(before===undefined) delete fixture.application.entryPoints[0].private;
        else fixture.application.entryPoints[0].private=before;
        const desc=path.join(lapHome,'rhmiData/application.json');
        write(desc,fixture);
        const result=probe.run(root,'12201',dest).apps.find(a=>a.id==='mlaptimer');
        assert.strictEqual(result.visibilityPlan.state,before===null||before===undefined?'dry-run':'blocked');
        assert.deepStrictEqual(JSON.parse(fs.readFileSync(desc)),fixture);
    }
    write(path.join(lapHome,'rhmiData/application.json'),originalDoc);
    fs.renameSync(path.join(lapHome,'rhmiData'),path.join(lapHome,'source/rhmiData'));
    write(path.join(lapHome,'source/rhmiData/strings/pt_PT.json'),{title:'M Laptimer'});
    fs.unlinkSync(path.join(lapHome,'source/package.json'));
    const fallback=probe.run(root,'12201',dest);
    const lap=fallback.apps.find(a=>a.id==='mlaptimer');
    assert.strictEqual(lap.descriptorLocation,'source/rhmiData');
    assert.strictEqual(lap.entryPoints[0].title,'M Laptimer');
    assert.strictEqual(lap.origin,'unverified');
    assert.strictEqual(lap.error,undefined);
    assert(lap.issues.includes('package:ENOENT'));
    assert.strictEqual(fallback.complete,false);
    write(path.join(lapHome,'rhmiData/application.json'),{application:{uuid:'different',entryPoints:[]}});
    assert(probe.run(root,'12201',dest).apps.find(a=>a.id==='mlaptimer').issues.includes('descriptor-conflict'));
    write(path.join(root, 'oap_12201/data/apps/bad.json'), {userId:'../../escape'});
    const incomplete=probe.run(root,'12201',dest);
    assert.strictEqual(incomplete.complete,false);
    assert(probe.summarize(incomplete).includes('blocked identity-or-descriptor'));
    assert.strictEqual(probe.run(path.join(tmp,'missing'), '12201', dest).error,'registry-unavailable');
    assert(JSON.parse(fs.readFileSync(path.join(dest,'status.json'))).problem.includes('registry unavailable'));
    assert.strictEqual(fs.statSync(path.join(dest,'inventory.json')).mode & 0o777,0o600);
    const long = {apps:Array.from({length:50},(_,i)=>({id:'id'+i+'abcdefghij',origin:'unverified',error:'missing',entryPoints:[]}))};
    assert(probe.summarize(long).length <= 200);
    probe.clear(dest); probe.clear(dest);
    assert.deepStrictEqual(fs.readdirSync(dest),[]);
    console.log('PASS: inventory, unknown origin/visibility, local marker, no descriptor modification, invalid UID, missing registry, report permissions, bounded summary, cleanup');
} finally { fs.rmSync(tmp,{recursive:true,force:true}); }

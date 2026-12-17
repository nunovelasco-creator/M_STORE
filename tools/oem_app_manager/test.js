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
    write(path.join(root, 'oap_' + uid, 'rhmiData/application.json'), {application:{uuid:'fixture',entryPoints:[{name:id,textId:'title'}]}});
}
try {
    app('stock_fixture', 12202, false); app('local_fixture', 12203, true);
    const original = fs.readFileSync(path.join(root, 'oap_12202/rhmiData/application.json'));
    const report = probe.run(root, '12201', dest);
    assert.strictEqual(report.complete,true);
    assert.strictEqual(report.apps[0].origin,'local-marker-present');
    assert.strictEqual(report.apps[1].origin,'unverified');
    assert.strictEqual(report.apps[1].visibility,'unknown');
    assert(probe.summarize(report).includes('stock_fixture'));
    assert(!probe.summarize(report).includes('local_fixture'));
    assert(fs.readFileSync(path.join(root, 'oap_12202/rhmiData/application.json')).equals(original));
    write(path.join(root, 'oap_12201/data/apps/bad.json'), {userId:'../../escape'});
    assert.strictEqual(probe.run(root, '12201', dest).complete,false);
    assert.strictEqual(probe.run(path.join(tmp,'missing'), '12201', dest).error,'registry-unavailable');
    assert(JSON.parse(fs.readFileSync(path.join(dest,'status.json'))).problem.includes('registry unavailable'));
    assert.strictEqual(fs.statSync(path.join(dest,'inventory.json')).mode & 0o777,0o600);
    const long = {apps:Array.from({length:50},(_,i)=>({id:'id'+i+'abcdefghij',origin:'unverified'}))};
    assert(probe.summarize(long).length <= 200);
    probe.clear(dest); probe.clear(dest);
    assert.deepStrictEqual(fs.readdirSync(dest),[]);
    console.log('PASS: inventory, unknown origin/visibility, local marker, no descriptor modification, invalid UID, missing registry, report permissions, bounded summary, cleanup');
} finally { fs.rmSync(tmp,{recursive:true,force:true}); }

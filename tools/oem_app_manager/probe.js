'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const inventory = require('./inventory').inventory;
const DEST = '/var/opt/m-oem-probe';
function summarize(report) {
    if (report.error) return 'RO: registry unavailable. No OEM changes.';
    const lap=report.apps.find(a=>a.id==='mlaptimer');
    const plan=lap&&lap.visibilityPlan;
    const field=lap&&lap.entryPoints[0]&&lap.entryPoints[0].privateFlag;
    const local=report.apps.filter(a=>a.origin==='local-marker-present');
    const count=value=>local.reduce((total,a)=>total+a.entryPoints.filter(e=>e.privateFlag===value).length,0);
    const result=plan&&plan.state==='dry-run'?'simulation OK '+plan.privateBefore+' -> true':
        'blocked '+(plan?plan.reason:'descriptor unavailable');
    return ('RO | Laptimer private='+ (field||'?')+' | '+result+
        ' | Local private: false='+count('false')+', true='+count('true')+', null='+count('null')+
        ', absent='+count('absent')+' | OEM unchanged').slice(0,180);
}
function atomicJson(dir, name, data, mode) {
    const target = path.join(dir, name);
    const tmp = target + '.' + crypto.randomBytes(12).toString('hex') + '.tmp';
    fs.writeFileSync(tmp, JSON.stringify(data, null, 2) + '\n', {mode: mode, flag: 'wx'});
    try { fs.renameSync(tmp, target); } catch (e) { fs.unlinkSync(tmp); throw e; }
}
function run(root, uid, dir) {
    const st = fs.lstatSync(dir);
    if (!st.isDirectory() || (st.mode & 0o022) !== 0 || st.uid !== process.getuid()) throw new Error('unsafe report directory');
    let report;
    try { report = inventory(root, uid); }
    catch (e) { report = {schema: 3, mode: 'read-only', complete: false, error: 'registry-unavailable', apps: []}; }
    atomicJson(dir, 'inventory.json', report, 0o600);
    atomicJson(dir, 'status.json', {problem: summarize(report)}, 0o644);
    return report;
}
function clear(dir) {
    for (const name of ['inventory.json', 'status.json']) {
        try { fs.unlinkSync(path.join(dir, name)); }
        catch (e) { if (e.code !== 'ENOENT') throw e; }
    }
}
if (require.main === module) {
    const action = process.argv[2];
    if (action === 'scan') {
        const result = run('/var/opt/public/oap', '12201', DEST);
        console.log(JSON.stringify({status: summarize(result)}));
    } else if (action === 'clear') { clear(DEST); }
    else { throw new Error('unknown action'); }
}
module.exports = {run, summarize, clear};

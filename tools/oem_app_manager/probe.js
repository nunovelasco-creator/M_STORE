'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const inventory = require('./inventory').inventory;
const DEST = '/var/opt/m-oem-probe';
function summarize(report) {
    if (report.error) return 'READ ONLY: registry unavailable. No OEM changes.';
    const ok=report.apps.filter(a=>!a.error);
    const bad=report.apps.filter(a=>a.error);
    const lap=report.apps.find(a=>a.id==='mlaptimer');
    const lapState=!lap?'not found':lap.error?'descriptor missing':
        lap.entryPoints.length+' entry point(s), '+(lap.issues.length?'metadata issue':'descriptor read');
    const prefix='RO '+ok.length+'/'+report.apps.length+' | M Laptimer: '+lapState;
    const tail=' | Missing: '+(bad.map(a=>a.id).join(', ')||'none');
    return (prefix+tail).slice(0,180);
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
    catch (e) { report = {schema: 2, mode: 'read-only', complete: false, error: 'registry-unavailable', apps: []}; }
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

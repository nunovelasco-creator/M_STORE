'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const inventory = require('./inventory').inventory;
const DEST = '/var/opt/m-oem-probe';
function summarize(report) {
    if (report.error) return 'READ ONLY: registry unavailable. No OEM changes.';
    const ok = report.apps.filter(a => !a.error);
    const ids = ok.filter(a => a.origin === 'unverified').map(a => a.id);
    const prefix = 'READ ONLY: ' + ok.length + '/' + report.apps.length + ' descriptors; unverified IDs: ';
    let body = '';
    for (let i = 0; i < ids.length; i++) {
        const next = body + (body ? ', ' : '') + ids[i];
        if (prefix.length + next.length > 145) { body += ' ...'; break; }
        body = next;
    }
    return prefix + (body || 'none') + '. No OEM changes.';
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
    catch (e) { report = {schema: 1, mode: 'read-only', complete: false, error: 'registry-unavailable', apps: []}; }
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

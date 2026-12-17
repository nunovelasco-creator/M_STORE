#!/usr/bin/env node
'use strict';
// Read-only inventory. Never changes the app registry, provisioning or RHMI data.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

function readJson(file) {
    const st = fs.lstatSync(file);
    if (!st.isFile() || st.size > 1024 * 1024) throw new Error('not a bounded regular file');
    const data = fs.readFileSync(file);
    return { value: JSON.parse(data.toString('utf8')), sha256: crypto.createHash('sha256').update(data).digest('hex') };
}
function obj(v) { return v && typeof v === 'object' && !Array.isArray(v) ? v : {}; }
function str(v) { return typeof v === 'string' ? v : null; }

function inventory(root, mainUid) {
    if (!path.isAbsolute(root) || !/^[1-9][0-9]{0,9}$/.test(mainUid)) throw new Error('invalid OAP root or MainApp UID');
    const registry = path.join(root, 'oap_' + mainUid, 'data', 'apps');
    const files = fs.readdirSync(registry).filter(n => /^[A-Za-z0-9_.-]+\.json$/.test(n)).sort();
    const apps = files.map(file => {
        const id = file.slice(0, -5);
        const out = { id, origin: 'unverified', visibility: 'unknown', entryPoints: [] };
        try {
            const reg = obj(readJson(path.join(registry, file)).value);
            const uid = String(reg.userId);
            if (!/^[1-9][0-9]{0,9}$/.test(uid)) throw new Error('invalid registry UID');
            const home = path.join(root, 'oap_' + uid);
            const pkg = obj(readJson(path.join(home, 'source', 'package.json')).value);
            if (pkg.name !== id) throw new Error('registry/package identity mismatch');
            out.version = str(pkg.version);
            out.origin = pkg.mguLocalOnly === true ? 'local-marker-present' : 'unverified';
            const rhmi = readJson(path.join(home, 'rhmiData', 'application.json'));
            const app = obj(obj(rhmi.value).application);
            if (!Array.isArray(app.entryPoints)) throw new Error('missing RHMI entry points');
            out.descriptorSha256 = rhmi.sha256;
            out.applicationUuid = str(app.uuid);
            out.entryPoints = app.entryPoints.map(v => {
                const e = obj(v);
                return { name: str(e.name), uuid: str(e.uuid), textId: str(e.textId), icon: str(e.icon) };
            });
            // These flags do not establish that a tile is actually visible.
            const cache = obj(reg.provisioningCache);
            out.provisioningFlags = { enabled: str(cache['-enabled']), allowed: str(cache['-allowed']) };
        } catch (e) {
            out.error = e.code || 'unreadable-or-unrecognized-metadata';
        }
        return out;
    });
    return { schema: 1, mode: 'read-only', complete: apps.length > 0 && apps.every(a => !a.error), apps };
}
if (require.main === module) {
    try {
        const result = inventory(process.argv[2] || '/var/opt/public/oap', process.argv[3] || '12201');
        process.stdout.write(JSON.stringify(result, null, 2) + '\n');
        if (!result.complete) process.exitCode = 2;
    } catch (e) {
        process.stderr.write('Inventory unavailable: ' + (e.code || e.message) + '\n');
        process.exitCode = 2;
    }
}
module.exports = { inventory };

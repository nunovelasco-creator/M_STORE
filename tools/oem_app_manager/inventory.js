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
function clean(v) { return typeof v === 'string' ? v.replace(/[\x00-\x1f\x7f]/g,' ').slice(0,100) : null; }
function privateValue(e) {
    if (!Object.prototype.hasOwnProperty.call(e,'private')) return 'absent';
    if (e.private===null) return 'null';
    if (e.private===true) return 'true';
    if (e.private===false) return 'false';
    return 'unsupported';
}
function planLaptimer(app, selected) {
    // No OEM mutation: this plan exists solely in memory and in the local report.
    if(app.id!=='mlaptimer' || app.origin!=='unverified' || app.issues.length ||
       !selected || selected.app.entryPoints.length!==1) return {state:'blocked',reason:'identity-or-descriptor'};
    const ep=obj(selected.app.entryPoints[0]);
    const uuid=str(ep.uuid);
    if(!uuid || !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(uuid))
        return {state:'blocked',reason:'invalid-entry-uuid'};
    const before=privateValue(ep);
    if(before!=='false' && before!=='null' && before!=='absent')
        return {state:'blocked',reason:'private-'+before,privateBefore:before};
    const original=selected.rhmi.value;
    const candidate=JSON.parse(JSON.stringify(original));
    candidate.application.entryPoints[0].private=true;
    const check=JSON.parse(JSON.stringify(candidate));
    if(before==='absent') delete check.application.entryPoints[0].private;
    else check.application.entryPoints[0].private=ep.private;
    if(JSON.stringify(check)!==JSON.stringify(original))
        return {state:'blocked',reason:'unexpected-diff'};
    return {state:'dry-run',privateBefore:before,privateAfter:true,entryUuid:uuid,
        descriptorSha256:selected.rhmi.sha256,descriptorLocation:selected.relative,
        reversibleInMemory:true,visibilityVerified:false};
}
function code(e) { return e.code || 'invalid-metadata'; }
function title(base, textId) {
    if (!textId || typeof textId !== 'string') return null;
    for (const locale of ['pt_PT','en_GB','en_US']) {
        for (const folder of ['strings','variantGroups/Common/texts']) {
            try {
                const v = obj(readJson(path.join(base,folder,locale+'.json')).value)[textId];
                if (typeof v === 'string') return clean(v);
            } catch (_) {}
        }
    }
    return null;
}
function inventory(root, mainUid) {
    if (!path.isAbsolute(root) || !/^[1-9][0-9]{0,9}$/.test(mainUid)) throw new Error('invalid OAP root or MainApp UID');
    const registry = path.join(root, 'oap_' + mainUid, 'data', 'apps');
    const files = fs.readdirSync(registry).filter(n => /^[A-Za-z0-9_.-]+\.json$/.test(n)).sort();
    const apps = files.map(file => {
        const id = file.slice(0, -5);
        const out = {id, origin:'unverified', visibility:'unknown', entryPoints:[], issues:[]};
        let reg, home;
        try {
            reg = obj(readJson(path.join(registry,file)).value);
            const uid=String(reg.userId);
            if (!/^[1-9][0-9]{0,9}$/.test(uid)) throw new Error('invalid registry UID');
            home=path.join(root,'oap_'+uid);
        } catch(e) { out.error='registry:'+code(e); return out; }
        const cache=obj(reg.provisioningCache);
        out.provisioningFlags={enabled:str(cache['-enabled']),allowed:str(cache['-allowed'])};
        try {
            const pkg=obj(readJson(path.join(home,'source','package.json')).value);
            if(pkg.name!==id) throw new Error('registry/package identity mismatch');
            out.version=str(pkg.version);
            out.origin=pkg.mguLocalOnly===true?'local-marker-present':'unverified';
        } catch(e) { out.issues.push('package:'+code(e)); }
        let selected=null;
        const failures=[];
        for (const relative of ['rhmiData','source/rhmiData']) {
            const base=path.join(home,relative);
            try {
                const rhmi=readJson(path.join(base,'application.json'));
                const app=obj(obj(rhmi.value).application);
                if(!Array.isArray(app.entryPoints)) throw new Error('missing RHMI entry points');
                if(selected && selected.rhmi.sha256!==rhmi.sha256) out.issues.push('descriptor-conflict');
                if(!selected) selected={rhmi,app,base,relative};
            } catch(e) { failures.push(relative+':'+code(e)); }
        }
        if(!selected) { out.error='descriptor:'+failures.join(','); return out; }
        out.descriptorSha256=selected.rhmi.sha256;
        out.descriptorLocation=selected.relative;
        out.applicationUuid=str(selected.app.uuid);
        out.entryPoints=selected.app.entryPoints.map(v=>{
            const e=obj(v);
            return {name:clean(e.name),uuid:str(e.uuid),textId:clean(e.textId),icon:clean(e.icon),title:title(selected.base,e.textId),privateFlag:privateValue(e),appearance:clean(e.appearance)};
        });
        if(id==='mlaptimer') out.visibilityPlan=planLaptimer(out,selected);
        return out;
    });
    return {schema:3,mode:'read-only',complete:apps.length>0&&apps.every(a=>!a.error&&!a.issues.length),apps};
}
if(require.main===module) {
    try {
        const report=inventory(process.argv[2]||'/var/opt/public/oap',process.argv[3]||'12201');
        process.stdout.write(JSON.stringify(report,null,2)+'\n');
        if(!report.complete) process.exitCode=2;
    } catch(e) { process.stderr.write('Inventory unavailable: '+code(e)+'\n');process.exitCode=2; }
}
module.exports={inventory};

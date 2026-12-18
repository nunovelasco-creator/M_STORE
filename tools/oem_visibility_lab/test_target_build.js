'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert'),cp=require('child_process');
const upstream=process.argv[2],source=process.argv[3],tmp=process.argv[4];
const link=require(path.join(upstream,'tools/oap_link.js'));
const donor=require(path.join(upstream,'tools/test/synthetic_donor.js'));
const pack=require(path.join(upstream,'tools/oap_pack.js'));
// The upstream synthetic donor tests linking, not runtime. Add a tiny synthetic
// OnlineApp implementation that drives a foreground entry through the real bundle.
const pkgFile=path.join(source,'package/package.json');
const appdesc=JSON.parse(fs.readFileSync(path.join(source,'package/rhmiData/application.json'))).application;
const entries=appdesc.entryPoints;
const fake=`class OnlineApp{
 constructor(){this.handlers={};this.startReason='ENTRY_POINT';this.appDescription={application:{entryPoints:${JSON.stringify(entries)}}};
 this.rhmiApplication={getById:()=>({}),mapEntryState:()=>Promise.resolve(),openEntryState:uuid=>{console.log('FIXTURE_OPEN '+uuid);return Promise.resolve()}}}
 on(n,f){this.handlers[n]=f}
 getEntryPoints(){return this.appDescription.application.entryPoints.map(d=>({getDescription:()=>d,init:()=>Promise.resolve(),setAvailability:()=>Promise.resolve()}))}
 start(){this.handlers.entryPointExecute(this.appDescription.application.entryPoints[0].uuid);this.handlers.initialized();return Promise.resolve()}
 initialized(){return Promise.resolve()}
 registerActive(){return Promise.resolve()}
 registerHmiVisible(){console.log('FIXTURE_VISIBLE');return Promise.resolve()}
}module.exports=OnlineApp;`;
const raw=donor.bundle();
const needle=/class OnlineApp\{constructor\(name\)\{this\.name=name;this\.log=logging_1\.getLogger\(\)\}\}exports\.OnlineApp=OnlineApp;exports\.SDKError=err\.SDKError;/;
assert(needle.test(raw),'upstream fixture layout changed');
const runtime=raw.replace(needle,fake);
const donorFile=path.join(tmp,'runtime-synthetic.tgz');
fs.writeFileSync(donorFile,pack.tgz([
 {name:'javascript/app.js',data:Buffer.from(runtime),mode:0o644},
 {name:'javascript/entry.js',data:Buffer.from(donor.ENTRY),mode:0o644},
 {name:'package.json',data:Buffer.from(JSON.stringify({name:'fixture',version:'1.0.0',main:'javascript/entry.js',dependencies:{'oap-sdk':'24.10.2'}})),mode:0o644}
],1700000000));
const original=fs.readFileSync(pkgFile);
const pkg=JSON.parse(original);
assert(Array.isArray(pkg.files));
delete pkg.files;
fs.writeFileSync(pkgFile,JSON.stringify(pkg));
try {
    assert.throws(()=>link.build(source,path.join(tmp,'broken.tgz'),{donors:[donorFile],epoch:1700000000}),/forEach/);
} finally {fs.writeFileSync(pkgFile,original);}
const output=path.join(tmp,'built.tgz');
const result=link.build(source,output,{donors:[donorFile],epoch:1700000000});
assert.strictEqual(result.id,'m_oem_visibility_lab');
assert.strictEqual(result.version,'0.4.3');
const unpacked=path.join(tmp,'runtime');fs.mkdirSync(unpacked);
for(const member of link.untar(fs.readFileSync(output))){
    const out=path.join(unpacked,member.name);
    fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,member.data);
}
const manifest=JSON.parse(fs.readFileSync(path.join(unpacked,'package.json')));
const run=cp.spawnSync(process.execPath,[path.join(unpacked,manifest.main)],{encoding:'utf8',timeout:10000});
assert.strictEqual(run.status,0,run.stderr);
assert(run.stdout.includes('FIXTURE_OPEN '+entries[0].uuid),run.stdout+' '+run.stderr);
assert(run.stdout.includes('FIXTURE_VISIBLE'),run.stdout+' '+run.stderr);
assert(!run.stderr,run.stderr);
console.log('PASS: real deploy 0.8.47 linker, previous files[] regression and execution of the generated runner against a synthetic foreground SDK.');

'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert');
const upstream=process.argv[2],source=process.argv[3],tmp=process.argv[4];
const link=require(path.join(upstream,'tools/oap_link.js'));
const donor=require(path.join(upstream,'tools/test/synthetic_donor.js'));
const donorFile=donor.tgz(path.join(tmp,'synthetic.tgz'));
const pkgFile=path.join(source,'package/package.json');
const original=fs.readFileSync(pkgFile);
const pkg=JSON.parse(original);
assert(Array.isArray(pkg.files));
delete pkg.files;
fs.writeFileSync(pkgFile,JSON.stringify(pkg));
try {
    assert.throws(()=>link.build(source,path.join(tmp,'broken.tgz'),{donors:[donorFile],epoch:1700000000}),/forEach/);
} finally {fs.writeFileSync(pkgFile,original);}
const result=link.build(source,path.join(tmp,'built.tgz'),{donors:[donorFile],epoch:1700000000});
assert.strictEqual(result.id,'m_oem_visibility_lab');
assert.strictEqual(result.version,'0.4.2');
console.log('PASS: reproduced missing files[] failure and built corrected archive with real deploy 0.8.47 linker and synthetic SDK donor');

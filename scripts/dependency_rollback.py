"""Generate and validate isolated rollback catalogs, never publish directly."""
import argparse
import copy
import json
from pathlib import Path

from dependency_qualification_plan import digest, verify_bytes
from include_experimental import validate_dependencies
from sync_catalog import version_tuple

def changed_tool(before, after):
    left = {x['id']:x for x in before['components']}
    right = {x['id']:x for x in after['components']}
    validate_dependencies(before['components'])
    validate_dependencies(after['components'])
    if list(left)!=list(right) or {k:v for k,v in before.items() if k!='components'} != {k:v for k,v in after.items() if k!='components'}:
        raise ValueError('Catalog membership, order or metadata changed')
    ids = [cid for cid in left if left[cid]!=right[cid]]
    if len(ids)!=1:
        raise ValueError('Exactly one dependency replacement is supported')
    cid=ids[0]
    old,new=left[cid],right[cid]
    if (old['kind']!='tool' or new['kind']!='tool' or version_tuple(old['version'])>=version_tuple(new['version'])
            or old.get('requires',{})!=new.get('requires',{})):
        raise ValueError('Not an isolated compatible tool upgrade')
    return cid,old,new

def snapshot(before,after):
    cid,old,new=changed_tool(before,after)
    return {'schema':1,'dependency':cid,'before_sha256':digest(before),'after_sha256':digest(after),
            'before':copy.deepcopy(before),'after':copy.deepcopy(after)}

def restore(current,record,verify=verify_bytes):
    before,after=record['before'],record['after']
    cid,old,_=changed_tool(before,after)
    if (record.get('schema')!=1 or record.get('dependency')!=cid or record.get('before_sha256')!=digest(before)
            or record.get('after_sha256')!=digest(after) or digest(current)!=digest(after)):
        raise ValueError('Rollback snapshot does not match the current catalog')
    verify(old['artifact'])
    return copy.deepcopy(before)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current',required=True,type=Path)
    parser.add_argument('--snapshot',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    if args.output.resolve() in (args.current.resolve(),args.snapshot.resolve(),Path('catalog.json').resolve()):
        raise ValueError('Rollback must use a separate output file')
    result=restore(json.loads(args.current.read_text()),json.loads(args.snapshot.read_text()))
    with args.output.open('x') as out:
        json.dump(result,out,indent=2)
        out.write('\n')

if __name__=='__main__':
    main()

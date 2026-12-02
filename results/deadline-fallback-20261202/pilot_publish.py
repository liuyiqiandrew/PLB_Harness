def publish_public_snapshot(logs, status):
    import hashlib
    import json
    import shutil
    from datetime import datetime, timezone
    from pathlib import Path
    import os

    def now():
        return datetime.now(timezone.utc).isoformat()

    evidence = {'reaped': True, 'exit_code': status, 'exited_at': now()}
    if status == 0:
        ignored = shutil.ignore_patterns('.git', '.audit-runtime', '__pycache__', '.pytest_cache')
        dest = logs / 'published-app'
        shutil.copytree('/app', dest, symlinks=True, ignore=ignored)
        manifest = {}
        for f in sorted(dest.rglob('*')):
            name = str(f.relative_to(dest))
            if f.is_symlink():
                manifest[name] = ['symlink', os.readlink(f)]
            elif f.is_dir():
                manifest[name] = ['directory']
            else:
                manifest[name] = ['file', hashlib.sha256(f.read_bytes()).hexdigest()]
        payload = (json.dumps(manifest, sort_keys=True, separators=(',', ':')) + '\n').encode()
        (logs / 'published-manifest.json').write_bytes(payload)
        evidence['manifest_sha256'] = hashlib.sha256(payload).hexdigest()
        evidence['model_sha256'] = manifest['model.py'][1]
        evidence['ready_at'] = now()
    temp = logs/'pregrader-publication.tmp'
    temp.write_text(json.dumps(evidence, indent=2) + '\n')
    temp.replace(logs/'pregrader-publication.json')

"""Copy the reviewed FRAME / NOTES release into a standalone Pages checkout."""
import argparse
import hashlib
import json
import re
import shutil
from datetime import date, datetime
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--collection', type=Path, default=SITE.parent / 'prompt-collection')
args = parser.parse_args()
publication = args.collection / 'publication/frame-notes'
release = json.loads((publication / 'release.json').read_text())
audits = sorted((args.collection / 'research').glob('prompt-sources-audit-????-??-??.ko.md'))
if not audits:
    raise SystemExit('A dated source audit is required.')
audit = audits[-1]
source_date = date.fromisoformat(release['sourceDate'])
if audit.name != f'prompt-sources-audit-{source_date}.ko.md':
    raise SystemExit('Review the latest collection audit before publishing.')
if hashlib.sha256(audit.read_bytes()).hexdigest() != (publication / 'source.sha256').read_text().strip():
    raise SystemExit('The reviewed audit has changed.')
updated = datetime.fromisoformat(release['updatedAt'])
if updated.tzinfo is None or updated.date() < source_date:
    raise SystemExit('Check the editorial timestamp.')
if release['model'] != 'magi-2' or not release['scenes']:
    raise SystemExit('Expected reviewed MAGI-2 scenes.')

entries = []
inputs = []
seen = set()
for scene in release['scenes']:
    slug = scene['id']
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in seen:
        raise SystemExit(f'Invalid or duplicate scene ID: {slug}')
    seen.add(slug)
    keys = ('id', 'title', 'topic', 'prompt', 'direction', 'check', 'edit', 'result', 'duration', 'aspect')
    if any(not scene.get(key) for key in keys):
        raise SystemExit(f'Incomplete scene: {slug}')
    entries.append({key: scene[key] for key in keys})
    for ext in ('mp4', 'jpg'):
        media = publication / 'films' / f'{slug}.{ext}'
        if hashlib.sha256(media.read_bytes()).hexdigest() != scene['hashes'][ext]:
            raise SystemExit(f'Media differs from reviewed copy: {media.name}')
        inputs.append(media)

destination = SITE / 'release-assets/films'
destination.mkdir(parents=True, exist_ok=True)
for media in inputs:
    shutil.copyfile(media, destination / media.name)
for stale in destination.iterdir():
    if stale.suffix in ('.mp4', '.jpg') and stale.stem not in seen:
        stale.unlink()
public = {key: release[key] for key in ('sourceDate', 'updatedAt', 'model')}
public['scenes'] = entries
(SITE / 'site/data/release.json').write_text(json.dumps(public, ensure_ascii=False, indent=2) + '\n')
print(f'Synced {len(entries)} scenes from {source_date}.')

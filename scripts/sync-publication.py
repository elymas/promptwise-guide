"""Copy the reviewed FRAME / NOTES release into a standalone Pages checkout."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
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
    entry = {key: scene[key] for key in keys}
    entry['group'] = scene.get('group', '첫 공개 장면')
    entry['parts'] = []
    entry['references'] = []
    parts = scene.get('parts', [])
    if parts:
        starts = [part['start'] for part in parts]
        if starts[0] != 0 or starts != sorted(set(starts)) or scene['prompt'] != parts[0]['prompt']:
            raise SystemExit(f'Check the chapter order or opening prompt: {slug}')
    for part in parts:
        if not 0 <= part['start'] < scene['duration'] or not part['label'] or not part['prompt']:
            raise SystemExit(f'Invalid take: {slug}')
        entry['parts'].append({key: part[key] for key in ('label', 'start', 'prompt', 'note')})
    for index, ref in enumerate(scene.get('references', []), 1):
        name = f'{slug}-ref-{index}.jpg'
        media = publication / 'films' / name
        if hashlib.sha256(media.read_bytes()).hexdigest() != ref['sha256']:
            raise SystemExit(f'Reference differs from reviewed copy: {name}')
        inputs.append(media)
        entry['references'].append({'file': name, 'label': ref['label']})
    entries.append(entry)
    for ext in ('mp4', 'jpg'):
        media = publication / 'films' / f'{slug}.{ext}'
        if hashlib.sha256(media.read_bytes()).hexdigest() != scene['hashes'][ext]:
            raise SystemExit(f'Media differs from reviewed copy: {media.name}')
        inputs.append(media)

destination = SITE / 'release-assets/films'
destination.mkdir(parents=True, exist_ok=True)
for media in inputs:
    shutil.copyfile(media, destination / media.name)
expected = {media.name for media in inputs}
for stale in destination.iterdir():
    if stale.suffix in ('.mp4', '.jpg') and stale.name not in expected:
        stale.unlink()
# shortcut: one home reel, fixed to the approved Claire redesign of study-45; move to release.json when more reels publish.
reel_scene, reel_dir = 'study-45', publication / 'reels/claire-redesign/pilot-45'
reel_mp4 = reel_dir / 'study-45-v2.mp4'
reel_check = json.loads((reel_dir / 'verification.json').read_text())
if reel_scene not in seen or hashlib.sha256(reel_mp4.read_bytes()).hexdigest() != reel_check['sha256']:
    raise SystemExit('Reel differs from its verified copy.')
reels = SITE / 'release-assets/reels'
shutil.rmtree(reels, ignore_errors=True)
reels.mkdir()
shutil.copyfile(reel_mp4, reels / reel_mp4.name)
poster = reel_mp4.with_suffix('.jpg').name
# 0.5s holds the opening question card, which works as the hook poster.
subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0.5', '-i', str(reel_mp4), '-frames:v', '1',
                '-vf', 'scale=720:-2', '-q:v', '3', str(reels / poster)], check=True)

public = {key: release[key] for key in ('sourceDate', 'updatedAt', 'model')}
public['reel'] = {'scene': reel_scene, 'file': reel_mp4.name, 'poster': poster,
                  'seconds': reel_check['seconds']}
public['scenes'] = entries
(SITE / 'site/data/release.json').write_text(json.dumps(public, ensure_ascii=False, indent=2) + '\n')
print(f'Synced {len(entries)} scenes from {source_date}.')

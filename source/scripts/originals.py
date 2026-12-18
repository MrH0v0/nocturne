"""Check the local Cycles negatives against the finished cut and optionally copy selected originals.

Only searches explicit Nocturne cache locations. Never moves, overwrites or
hard-links the negative. Default action is read-only.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import shutil
from reprint import select, intervals

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    with path.open('rb') as source:
        return file_digest(source, 'sha256').hexdigest()


def lookup(cache, requested, proof):
    manifest = json.loads(proof.read_text(encoding='utf-8'))
    frames = manifest['source_sha256']
    if (manifest.get('source_bit_depth') != 16 or len(frames) != 1056
            or len(set(frames)) != 1056 or manifest.get('unique_frames') != 1056):
        raise ValueError('Expected the 1,056-frame, 16-bit film manifest.')
    result = {}
    missing = []
    locations = (cache / 'v8', cache / 'v7', cache / 'v6', cache / 'v5', cache / 'v4', cache / 'v3', cache / 'v2', cache / 'eye', cache, cache / 'negative_A')
    for i in requested:
        name = f'take_{i:04d}.png'
        expected = frames[i - 1]
        for folder in locations:
            candidate = folder / name
            if candidate.is_file() and digest(candidate) == expected:
                result[i] = (candidate, expected)
                break
        else:
            missing.append(i)
    if missing:
        raise FileNotFoundError('No matching original for frame(s) ' + ','.join(intervals(missing)))
    return result


def copy_to(found, out):
    required = sum(p.stat().st_size for p, _ in found.values())
    out.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(out).free < required:
        raise OSError(f'Not enough space for {required} bytes of originals')
    for src, _ in found.values():
        dst = out / src.name
        if dst.exists() or dst.is_symlink():
            raise FileExistsError(dst)
    for src, expected in found.values():
        dst = out / src.name
        with src.open('rb') as a, dst.open('xb') as b:
            shutil.copyfileobj(a, b, 1 << 20)
        if digest(dst) != expected:
            raise IOError('Copied file differs from the film manifest: ' + str(dst))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('cache', type=Path, help='Local film cache with the eye/ and v2/ through v8/ subdirectories')
    cli.add_argument('--frames', default='1-1056', help='e.g. 261,505-531,794,1002')
    cli.add_argument('--copy-to', type=Path, help='Write verified PNGs to a separate directory')
    args = cli.parse_args()
    requested = select(args.frames)
    cache = args.cache.resolve(strict=True)
    if not cache.is_dir():
        raise NotADirectoryError(cache)
    found = lookup(cache, requested, ROOT / 'qa' / 'master.json')
    print('Matched', len(found), 'originals,', sum(p.stat().st_size for p, _ in found.values()), 'bytes')
    if args.copy_to:
        copy_to(found, args.copy_to)
        print('Copied and verified', len(found), 'frames in', args.copy_to.resolve())
    else:
        print('Read-only check. Use --copy-to to extract 16-bit PNGs.')


if __name__ == '__main__':
    main()

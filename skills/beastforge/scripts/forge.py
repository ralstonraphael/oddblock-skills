#!/usr/bin/env python3
"""Build a three-form creature with Blender in the background.

    python3 forge.py RECIPE.py OUT_DIR            draft: shapes, paint, outlines, faces and the three forms
    python3 forge.py RECIPE.py OUT_DIR --final    clean bake, all views, FBX and GLB, reload checks

Unchanged recipes return at once. Needs Python 3.9+ and Blender 5.x, no packages.
Environment: BLENDER_BIN, FORGE_THREADS (default: cores minus 2, at most 8), FORGE_SLOTS (Blenders at once, default 1).
"""
import argparse, contextlib, hashlib, json, os, platform, shutil, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent


def blender():
    tries = [os.environ.get('BLENDER_BIN'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender']
    if platform.system() == 'Windows':
        root = Path(os.environ.get('ProgramFiles', r'C:\Program Files')) / 'Blender Foundation'
        tries += [str(p) for p in sorted(root.glob('Blender */blender.exe'), reverse=True)]
    for t in tries:
        if t and Path(t).is_file(): return t
    sys.exit('Blender was not found. Install it or set BLENDER_BIN to the program file.')


@contextlib.contextmanager
def slot(n):
    """Wait until fewer than n forge builds run on this computer. The system frees the lock if a build crashes."""
    d = Path(tempfile.gettempdir()) / 'beastforge-slots'; d.mkdir(exist_ok=True); told = False
    while True:
        for i in range(n):
            f = open(d / f'{i}.lock', 'a+')
            try:
                if os.name == 'nt':
                    import msvcrt; f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                f.close(); continue
            try: yield
            finally: f.close()
            return
        if not told: print('Another build is running, waiting for it to finish.', flush=True); told = True
        time.sleep(.5)


def digest(paths, *extra):
    h = hashlib.sha256('|'.join(map(str, extra)).encode())
    for p in paths: h.update(p.name.encode()); h.update(p.read_bytes())
    return h.hexdigest()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('recipe', type=Path); a.add_argument('out', type=Path)
    a.add_argument('--final', action='store_true'); a.add_argument('--force', action='store_true', help='build even if nothing changed')
    a = a.parse_args(); recipe, out = a.recipe.resolve(), a.out.resolve(); mode = 'final' if a.final else 'draft'
    if not recipe.is_file(): sys.exit(f'No recipe at {recipe}')
    out.mkdir(parents=True, exist_ok=True); exe = blender(); stamp = out / '.forge.json'
    key = digest([recipe, *(HERE / n for n in ('core.py', 'parts.py', 'paint.py', 'look.py', 'tiles.py', 'worker.py'))], exe, os.path.getmtime(exe), mode)
    if stamp.exists() and not a.force:
        old = json.loads(stamp.read_text())
        files = [out / n for n in old['files']]
        if old['key'] == key and all(f.is_file() for f in files) and digest(files) == old['made']:
            print('Nothing changed, the last build is still good.'); return show(json.loads((out / 'report.json').read_text()), out)
    if stamp.exists():      # exports and views of an earlier build would not match the new model
        for n in json.loads(stamp.read_text())['files']:
            if n.endswith(('.fbx', '.glb')) or n in ('views.png', 'faces.png'): (out / Path(n).name).unlink(missing_ok=True)
    stamp.unlink(missing_ok=True); (out / 'report.json').unlink(missing_ok=True)
    threads = int(os.environ.get('FORGE_THREADS') or max(1, min(8, (os.cpu_count() or 4) - 2)))
    with slot(max(1, int(os.environ.get('FORGE_SLOTS') or 1))), open(out / 'log.txt', 'w') as log:
        t = time.time()
        code = subprocess.run([exe, '-b', '-t', str(threads), '--factory-startup', '--python-exit-code', '1', '-P', str(HERE / 'worker.py'),
                               '--', str(recipe), str(out), mode], stdout=log, stderr=subprocess.STDOUT).returncode
        t = time.time() - t
    if code or not (out / 'report.json').exists():
        print('\n'.join((out / 'log.txt').read_text(errors='replace').splitlines()[-15:])); sys.exit(f'Blender stopped. Full log: {out / "log.txt"}')
    rep = json.loads((out / 'report.json').read_text()); rep['total_seconds'] = round(t, 1)
    (out / 'report.json').write_text(json.dumps(rep, indent=1))
    files = sorted(f.name for f in out.iterdir() if f.is_file() and f.name.startswith((rep['name'], 'ladder', 'outlines', 'faces', 'report') + (('views',) if a.final else ())))
    stamp.write_text(json.dumps(dict(key=key, files=files, made=digest([out / n for n in files]))))
    show(rep, out)


def show(rep, out):
    for form, d in rep['forms'].items():
        print(f"{form:8} {d['triangles']:6} triangles   bend stretch {d['bend_stretch']:.1%}" + (f"   outline {d['outline_same_as_previous']:.0%} like the form before" if 'outline_same_as_previous' in d else ''))
    print(f"{rep['mode']} took {rep['total_seconds']} s: " + ', '.join(f'{k} {v}' for k, v in rep['seconds'].items()))
    for p in rep['problems']: print('FIX', p)
    print('Look at', out / 'ladder.png')
    if rep['problems'] and rep['mode'] == 'final': sys.exit(1)


main()

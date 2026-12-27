"""THE KNIGHT: one command from the models to the film.
python make.py            meshes, skeletons, cave, sound, 1704 frames, MP4
python make.py --draft    a small quick version (640x360)
python make.py --check    which models are still missing in glb/
python make.py --only models|sound|frames|film
Everything that is already on disk is kept, so the work can be stopped and started again.
Blender is used only to make the meshes lighter: set BLENDER to its path if it is not in PATH."""
import argparse, os, shutil, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); PY = sys.executable; os.environ['PYTHONIOENCODING'] = 'utf8'
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('--draft', action='store_true'); A.add_argument('--check', action='store_true'); A.add_argument('--only'); A.add_argument('--jobs', type=int, default=2); a = A.parse_args()
HERO = ['knight', 'helmet', 'dragon_head', 'claw', 'cockpit', 'teapot']  # close to the lens: full mesh
SET = ['dragon', 'sword', 'shield', 'goblet', 'chest', 'goldpile', 'statue', 'column', 'gate', 'rock', 'brazier', 'dead_a', 'dead_b', 'helm_b', 'helm_c']  # decimated
RIG = ['knight', 'helmet', 'dragon', 'dragon_head', 'claw', 'cockpit']; BIN = 'src/cave/bin/'
def run(*c): print('>', *c, flush=True); subprocess.run([str(x) for x in c], check=True)
def want(s): return not a.only or a.only == s
def no(p): return not os.path.exists(p)
def models():
    miss = [n for n in HERO + SET if no(f'glb/{n}.glb') and no(f'models/{n}.bin')]
    if miss: sys.exit('No model yet for: ' + ', '.join(miss) + '\nMake them with docs/MODELS.md and save each one as glb/<name>.glb')
    if a.check: sys.exit(print('All 21 models are here.'))
    os.makedirs('models', exist_ok=True); os.makedirs(BIN, exist_ok=True)
    def blender(*c):
        b = os.environ.get('BLENDER') or shutil.which('blender')
        if not b: sys.exit('Blender is not found. Set the environment variable BLENDER to the full path of blender.exe')
        run(b, '-b', '--factory-startup', '--python-exit-code', 1, '-P', *c)
    t = [n for n in HERO if no(f'models/{n}.bin')]
    if t: run(PY, 'tools/prep.py', *t)
    t = [n for n in SET if no(f'models/{n}.bin')]
    if t: blender('tools/prep.py', '--', *t)
    run(PY, 'tools/tex.py'); t = [n for n in RIG if no(f'models/{n}.rig.json')]
    if t: run(PY, 'tools/rig.py', *t)
    if any(no(f'src/gold/{n}.bin') for n in ('goldpile', 'chest', 'goblet', 'sword', 'shield', 'helm_b', 'helm_c', 'statue')): blender('src/gold/lod.py')
    if no(BIN + 'shell.bin'): run(PY, 'src/cave/bake/shell.py')
    if no(BIN + 'relief_c.bin') or no(BIN + 'emblem.png'): run(PY, 'src/cave/bake/relief.py')
    t = [n for n in 'shell relief_a relief_b relief_c rock rock_lo column statue statue_lo statue_cut gate brazier helm_b helm_c shield sword drum drum2 stump cap'.split() if no(f'{BIN}{n}.bin')]
    if t: blender('src/cave/bake/lod.py', '--', *t)
    for n in ('shell', 'relief_a', 'relief_b', 'relief_c'):
        if not no(f'{BIN}{n}_hi.bin'): os.remove(f'{BIN}{n}_hi.bin')
for d in ('out', 'tmp', 'glb'): os.makedirs(d, exist_ok=True)
F = 'frames/draft' if a.draft else 'frames/final'; os.makedirs(F, exist_ok=True)
if a.check or want('models') or want('frames'): models()
if want('sound') and no('audio/knight.wav'): run(PY, 'audio/mix.py')
if want('frames'): run(PY, 'tools/par.py', F, *((640, 360, 8) if a.draft else (1920, 1080, 96)), a.jobs)
if want('film'):
    lost = [f for f in range(1704) if no(f'{F}/f{f:05d}.jpg')]
    if lost: sys.exit(f'{len(lost)} frames are missing in {F}, the first one is {lost[0]}. Look at {F}/log0.txt and run the command again.')
    out = 'out/the-knight-draft.mp4' if a.draft else 'out/the-knight.mp4'
    run('ffmpeg', '-y', '-loglevel', 'error', '-framerate', 24, '-i', F + '/f%05d.jpg', '-i', 'audio/knight.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', 17, '-c:a', 'aac', '-b:a', '320k', '-ar', 48000, '-shortest', '-movflags', '+faststart', out); print(out)

# range render in P browser processes: python tools/par.py dir w h n P [f0 f1] [q]
import sys, subprocess, os, time
d, w, h, n, P = sys.argv[1:6]; f0 = int(sys.argv[6]) if len(sys.argv) > 6 else 0; f1 = int(sys.argv[7]) if len(sys.argv) > 7 else 1704; q = sys.argv[8] if len(sys.argv) > 8 else ''; P = int(P); os.makedirs(d, exist_ok=True); L = []
for i in range(P):
    a, b = f0+(f1-f0)*i//P, f0+(f1-f0)*(i+1)//P; L.append(subprocess.Popen([sys.executable, 'tools/shot.py', 'film', 'range', str(a), str(b), d, w, h, n, q], env={**os.environ, 'PROF': f'par{i}', 'PYTHONIOENCODING': 'utf8'}, stdout=open(f'{d}/log{i}.txt', 'w'), stderr=subprocess.STDOUT, creationflags=0x20 if os.name == "nt" else 0))
    time.sleep(8)
[x.wait() for x in L]; print('done', len([f for f in os.listdir(d) if f.endswith('.jpg')]))

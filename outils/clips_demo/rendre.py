import sys,json,subprocess,os,importlib.util
from playwright.sync_api import sync_playwright
from clips import CLIPS
import sons
SON={'15-minutes':'marimba','enfant-malade':'lofi','taux-horaire':'electro','pajemploi-chiffres':'guitare'}
sp=importlib.util.spec_from_file_location('r','/home/claude/vis/outils/reel_render.py');R=importlib.util.module_from_spec(sp);sp.loader.exec_module(R)
noms=sys.argv[2:] or list(CLIPS);apercu=sys.argv[1]=='apercu';os.makedirs('out',exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--allow-file-access-from-files','--lang=fr-FR'],env={**os.environ,'LANG':'fr_FR.UTF-8','LANGUAGE':'fr'})
  for n in noms:
    c=CLIPS[n];g=b.new_page(viewport=dict(width=1080,height=1920),locale='fr-FR');err=[];g.on('pageerror',lambda e:err.append(str(e)))
    g.goto('file:///home/claude/clips/scene.html');g.wait_for_function("D().getElementById('tot')&&D().getElementById('tot').textContent");g.evaluate('document.fonts.ready')
    g.evaluate('c=>init(c)',c);log=[];last=None
    if apercu:
      ts=[0]+[x for s in c['scenes'] for x in [s['t']+.1,min([z['t'] for z in c['scenes'] if z['t']>s['t']]+[c['tfin']])-.05]][1:]+[c['duree']-.1]
      t=0;k=0
      for x in ts:
        while t<x: g.evaluate('t=>rendre(t)',t);t+=.1
        g.evaluate('t=>rendre(t)',x);g.screenshot(path=f'out/a_{n}_{k:02d}.png');k+=1
      subprocess.run(f'ffmpeg -v error -y -i out/a_{n}_%02d.png -vf "scale=270:-1,tile=6x2" -frames:v 1 out/planche_{n}.png',shell=True)
    else:
      sons.piste(f'out/m_{n}.wav',c['duree'],SON[n],len(n))
      f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-i',f'out/m_{n}.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-g','30','-c:a','aac','-b:a','160k','-ar','48000','-shortest','-movflags','+faststart',f'out/{n}.mp4'],stdin=subprocess.PIPE)
      for i in range(int(c['duree']*30)):
        g.evaluate('t=>rendre(t)',i/30);v=g.evaluate('av')
        if v!=last: log.append((round(i/30,2),v));last=v
        f.stdin.write(g.screenshot(type='jpeg',quality=92))
      f.stdin.close();f.wait()
    print(n,'erreurs',err,log,g.evaluate("[...D().querySelectorAll('#res dl div')].map(x=>x.innerText.replace(/\\n/g,' : ')).concat(D().getElementById('hs').textContent,D().getElementById('al').textContent)"));g.close()

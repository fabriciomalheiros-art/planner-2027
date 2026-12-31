#!/usr/bin/env python3
"""Gera os dois builds do planner a partir de src/planner.html.

  app/index.html                  PWA: fontes locais, manifest, service worker, imagens em app/img
  download/meu-planner-2027.html  arquivo único e leve: sem vídeo e sem fotos, artes pequenas embutidas

Uso: python3 tools/build.py [--esbuild caminho/do/esbuild]
Precisa de Pillow (pip install pillow). O esbuild é opcional: sem ele o download sai sem minificar.
"""
import base64, io, json, os, re, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, 'src', 'planner.html')
APP = os.path.join(RAIZ, 'app')
DL = os.path.join(RAIZ, 'download')
VERSAO = '2027.1'

GOOGLE = re.compile(r'<link rel="preconnect"[^>]*>\n<link rel="preconnect"[^>]*>\n<link href="https://fonts\.googleapis\.com[^>]*>\n')


def troca(s, old, new, n=1):
    c = s.count(old)
    if c != n:
        raise SystemExit(f'build: esperava {n}x, achei {c}x: {old[:70]!r}')
    return s.replace(old, new)


def arquivos_app():
    out = []
    for base, _, fs in os.walk(APP):
        for f in fs:
            p = os.path.relpath(os.path.join(base, f), APP).replace(os.sep, '/')
            if p not in ('sw.js',) and not p.endswith('.md'):
                out.append(p)
    return sorted(out)


def build_app(s):
    if not GOOGLE.search(s):
        raise SystemExit('build: não achei os links do Google Fonts')
    head = ('<link rel="stylesheet" href="fonts/fonts.css">\n'
            '<link rel="manifest" href="manifest.webmanifest">\n'
            '<meta name="theme-color" content="#0B0B10">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
            '<meta name="apple-mobile-web-app-title" content="Meu 2027">\n'
            '<link rel="icon" href="icones/icone-192.png">\n'
            '<link rel="apple-touch-icon" href="icones/icone-192.png">\n')
    s = GOOGLE.sub(lambda m: head, s, count=1)
    sw = ("<script>if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) "
          "addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));</script>\n</body>")
    s = troca(s, '</body>', sw)
    open(os.path.join(APP, 'index.html'), 'w', encoding='utf-8').write(s)

    lista = arquivos_app()
    # o vídeo fica fora do cache inicial (1 MB): entra no cache na primeira vez que tocar
    pre = ['./'] + [p for p in lista if not p.endswith('.mp4')]
    sw_js = f"""// service worker do Meu 2027: guarda o app para abrir sem internet
const CACHE = 'meu2027-{VERSAO}';
const PRE = {json.dumps(pre, ensure_ascii=False)};
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(PRE)).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener('fetch', e => {{
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin || r.headers.has('range')) return;
  if (r.mode === 'navigate') {{
    e.respondWith(fetch(r).then(res => {{ const c = res.clone(); caches.open(CACHE).then(k => k.put('./', c)); return res; }}).catch(() => caches.match('./')));
    return;
  }}
  e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => {{
    if (res.ok && res.type === 'basic' && !r.url.endsWith('.mp4')) {{ const c = res.clone(); caches.open(CACHE).then(k => k.put(r, c)); }}
    return res;
  }})));
}});
"""
    open(os.path.join(APP, 'sw.js'), 'w', encoding='utf-8').write(sw_js)
    return os.path.getsize(os.path.join(APP, 'index.html'))


def data_uri(caminho, lado):
    from PIL import Image
    im = Image.open(caminho).convert('RGBA')
    im.thumbnail((lado, lado), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=72, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()


def esb(codigo, loader, esbuild):
    if not esbuild:
        return codigo
    r = subprocess.run([esbuild, '--minify', f'--loader={loader}', '--target=es2019'],
                       input=codigo.encode(), capture_output=True, check=True)
    return r.stdout.decode().strip()


def build_download(s, esbuild):
    s = troca(s, 'const LEVE = false;', 'const LEVE = true;')
    arq = {}
    for pasta, lado in (('objetos', 64), ('conquistas', 96)):
        d = os.path.join(APP, 'img', pasta)
        for f in sorted(os.listdir(d)):
            if f.endswith('.webp'):
                arq[f'img/{pasta}/{f}'] = data_uri(os.path.join(d, f), lado)
    s = troca(s, 'const ARQ = {};', 'const ARQ = ' + json.dumps(arq, separators=(',', ':')) + ';')
    # fotos viram gradientes
    s = troca(s, 'url(img/fundo.jpg) center/cover no-repeat,',
              'linear-gradient(160deg,#17122b 0%,#0B0B10 58%,#0e1528 100%),')
    s = troca(s, 'url(img/pico.jpg) center/cover no-repeat',
              'radial-gradient(70% 90% at 80% 20%,rgba(124,58,237,.55),transparent 70%),linear-gradient(135deg,#231a47,#101425)')
    s = troca(s, '#0B0B10 url(img/video/fundo-poster.webp) center/cover no-repeat',
              'radial-gradient(80% 60% at 70% 8%,rgba(124,58,237,.38),transparent 70%),radial-gradient(60% 50% at 10% 90%,rgba(59,130,246,.22),transparent 70%),#0B0B10', 2)
    s = troca(s, "v.src = 'img/video/fundo-montanha-loop.mp4';", "v.src = LEVE ? '' : 'img/video/fundo-montanha-loop.mp4';")
    if re.search(r'img/(fundo|pico|lua|sonhos/[a-z])', s.replace("'img/sonhos/' + k", '')):
        raise SystemExit('build: sobrou foto no arquivo leve')

    # minifica CSS e JS (o HTML do corpo é pequeno)
    s = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + esb(m.group(1), 'css', esbuild) + '</style>', s, flags=re.S)
    s = re.sub(r'<script>(.*?)</script>', lambda m: '<script>' + esb(m.group(1), 'js', esbuild) + '</script>', s, flags=re.S)
    s = re.sub(r'>\s*\n\s*<', '><', s)
    s = re.sub(r'<!--(?!\[).*?-->', '', s, flags=re.S)
    os.makedirs(DL, exist_ok=True)
    destino = os.path.join(DL, 'meu-planner-2027.html')
    open(destino, 'w', encoding='utf-8').write(s)
    return os.path.getsize(destino)


def main():
    esbuild = None
    if '--esbuild' in sys.argv:
        esbuild = sys.argv[sys.argv.index('--esbuild') + 1]
    else:
        esbuild = shutil.which('esbuild')
    s = open(SRC, encoding='utf-8').read()
    a = build_app(s)
    d = build_download(s, esbuild)
    print(f'app/index.html: {a/1024:.1f} KB')
    print(f'download/meu-planner-2027.html: {d/1024:.1f} KB' + ('' if esbuild else ' (sem esbuild: não minificado)'))


if __name__ == '__main__':
    main()

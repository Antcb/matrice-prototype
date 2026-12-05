#!/usr/bin/env python3
"""Génère l'historique des versions du prototype MATRICE dans le site public.
Usage : python3 _historique-outils/generer.py <dépôt lartbo-matrice> <dossier du site>
Chaque version est extraite telle quelle de son commit (dossier prototype-ux/, sans outils, aperçu ni captures).
Seul ajout dans chaque index.html : un petit script qui isole les préférences enregistrées par version."""
import json, os, subprocess, sys, shutil, html, io, tarfile
REPO, SITE = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, 'versions.json')))
MOIS = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']
git = lambda *a: subprocess.run(['git', '-C', REPO, *a], check=True, capture_output=True).stdout
SHIM = ('<script>/* Historique des versions : préférences isolées pour cette version (ajout de l’historique) */'
        '(function(){var p="matrice-historique:%s:",S=Storage.prototype,g=S.getItem,s=S.setItem,r=S.removeItem;'
        'S.getItem=function(k){return g.call(this,p+k)};S.setItem=function(k,v){return s.call(this,p+k,v)};S.removeItem=function(k){return r.call(this,p+k)};})();</script>'
        # lien de retour vers l'historique (masqué dans les cadres de la comparaison)
        '<link rel="stylesheet" href="../../historique/lien.css?v=2"><script>(function(){if(window.top!==window)return;function add(){if(!document.body||document.querySelector(".matrice-hist-link"))return;'
        'var a=document.createElement("a");a.className="matrice-hist-link";a.href="../../historique/";a.textContent="← Historique des versions";document.body.appendChild(a)}'
        'function start(){add();new MutationObserver(add).observe(document.body,{childList:true})}'
        'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start()})();</script>')
# Correctif d'affichage de la V8.2.2 (page vide de 761 à 1023 px), appliqué aux versions qui ont ce défaut
COMPAT_761 = '<style>/* Historique : correctif d’affichage repris de la V8.2.2 (page vide de 761 à 1023 px) */@media (max-width:1023px){html body .side{position:fixed}}</style>'
for d in ('versions', 'historique/planches'):
    shutil.rmtree(os.path.join(SITE, d), ignore_errors=True)
manifest = {}
for e in V:
    c = e['commit']
    full = git('rev-parse', c).decode().strip()
    when = git('log', '-1', '--format=%ad', '--date=format:%Y-%m-%d %H:%M', c).decode().strip()
    y, m, dd = when[:10].split('-'); e['date'] = f"{int(dd)} {MOIS[int(m)-1]} {y}"; e['date_iso'] = when; e['commit_long'] = full
    dest = os.path.join(SITE, 'versions', e['id'])
    tf = tarfile.open(fileobj=io.BytesIO(git('archive', c, 'prototype-ux')))
    files = {}
    for mbr in tf.getmembers():
        rel = mbr.name[len('prototype-ux/'):]
        if not mbr.isfile() or rel.split('/')[0] in ('outils', 'apercu', 'captures') or rel == 'README.md': continue
        data = tf.extractfile(mbr).read()
        files[rel] = data
    idx = files['index.html'].decode()
    assert idx.count('<head>') == 1
    css = files.get('css/app.css', b'').decode()
    e['compat_761'] = '\n.side{position:relative}' in css and '@media (max-width:1023px)' in css
    files['index.html'] = idx.replace('<head>', '<head>' + SHIM % e['id'], 1).replace('</head>', (COMPAT_761 if e['compat_761'] else '') + '</head>', 1).encode()
    for rel, data in files.items():
        os.makedirs(os.path.dirname(os.path.join(dest, rel)) or dest, exist_ok=True)
        open(os.path.join(dest, rel), 'wb').write(data)
    manifest[e['id']] = {'commit': full, 'fichiers': sorted(files)}
    # planches (captures d'époque, archives non interactives)
    e['planches_liens'] = []
    for f in e.get('planches', []):
        names = git('ls-tree', '-r', '--name-only', c, f'prototype-ux/captures/{f}').decode().split()
        imgs = [n for n in names if n.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
        if not imgs: continue
        pd = os.path.join(SITE, 'historique', 'planches', e['id'], f)
        items = []
        for n in imgs:
            rel = n[len(f'prototype-ux/captures/{f}/'):]
            os.makedirs(os.path.dirname(os.path.join(pd, rel)) or pd, exist_ok=True)
            open(os.path.join(pd, rel), 'wb').write(git('show', f'{c}:{n}'))
            items.append(rel)
        cards = ''.join(f'<figure><a href="{html.escape(r)}" target="_blank" rel="noopener"><img src="{html.escape(r)}" alt="{html.escape(r)}" loading="lazy"></a><figcaption>{html.escape(r)}</figcaption></figure>' for r in items)
        open(os.path.join(pd, 'index.html'), 'w').write(f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>{e["nom"]} · planches {html.escape(f)} · MATRICE</title><link rel="stylesheet" href="../../../historique.css"></head><body class="hist">
<main class="wrap"><p class="crumb"><a href="../../../">← Historique des versions</a></p>
<h1>{e["nom"]} — planches <span class="mono">{html.escape(f)}</span></h1>
<p class="lead"><strong>Archive non interactive.</strong> Captures enregistrées avec la version (commit <span class="mono">{c}</span>). {len(items)} image(s). Cliquer sur une image pour l’ouvrir en grand.</p>
<div class="gal">{cards}</div></main></body></html>''')
        e['planches_liens'].append({'dossier': f, 'n': len(items), 'url': f'planches/{e["id"]}/{f}/'})
json.dump(manifest, open(os.path.join(SITE, 'historique', 'manifeste.json'), 'w'), ensure_ascii=False, indent=1)
json.dump([{k: e[k] for k in ('id', 'nom', 'titre', 'date')} for e in V], open(os.path.join(SITE, 'historique', 'versions.json'), 'w'), ensure_ascii=False)

def entry(i, e):
    ec = ''.join(f'<li>{html.escape(x)}</li>' for x in e['ecrans'])
    ch = ''.join(f'<li>{html.escape(x)}</li>' for x in e['changements'])
    pl = ''.join(f'<a class="btn ghost" href="{p["url"]}" target="_blank" rel="noopener">Planches {html.escape(p["dossier"])} <span class="muted">· {p["n"]} images · archive non interactive</span> ↗</a>' for p in e['planches_liens'])
    note = (f'<p class="note">{html.escape(e["note"])}</p>' if e.get('note') else '') + ('<p class="note">Correctif d’affichage ajouté dans l’historique : la page restait vide entre 761 et 1023 px de large (défaut corrigé à l’époque en V8.2.2).</p>' if e.get('compat_761') else '')
    cur = '<span class="tag">Version courante du site</span>' if e.get('courante') else ''
    return f'''<li class="ver" id="{e["id"]}"><div class="when"><time datetime="{e["date_iso"][:10]}">{e["date"]}</time><span class="mono">{e["date_iso"][11:]}</span></div>
<article><header><h2><span class="num">{html.escape(e["nom"])}</span> {html.escape(e["titre"])}</h2>{cur}</header>
<dl><dt>Écrans</dt><dd><ul class="inline">{ec}</ul></dd><dt>Changements visibles</dt><dd><ul>{ch}</ul></dd>
<dt>Diffusion</dt><dd>{html.escape(e["diffusion"])}</dd><dt>Commit</dt><dd class="mono">{e["commit"]}</dd></dl>{note}
<p class="acts"><a class="btn" href="../versions/{e["id"]}/" target="_blank" rel="noopener">Ouvrir {html.escape(e["nom"])} ↗</a>{pl}</p></article></li>'''
items = ''.join(entry(i, e) for i, e in enumerate(V))
opt = lambda sel: ''.join(f'<option value="{e["id"]}"{" selected" if e["id"] == sel else ""}>{html.escape(e["nom"])} — {html.escape(e["titre"])}</option>' for e in V)
cur = next((e['id'] for e in V if e.get('courante')), V[-2]['id'])
open(os.path.join(SITE, 'historique', 'index.html'), 'w').write(f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Historique des versions · MATRICE (prototype)</title><link rel="stylesheet" href="historique.css?v=2"></head><body class="hist">
<main class="wrap"><p class="crumb"><a href="../">← Prototype actuel</a></p>
<h1>Historique des versions</h1>
<p class="lead">Toutes les versions du prototype MATRICE depuis le 26 novembre 2026, dans l’ordre chronologique. Données fictives. Chaque version s’ouvre dans un nouvel onglet avec ses propres styles, scripts et ressources, telle qu’elle a été enregistrée ; ses préférences (thème, densité, disposition…) sont gardées à part de celles des autres versions et du prototype actuel.</p>
<form class="cmp" action="comparer.html" target="_blank"><span>Comparer côte à côte</span><label class="sr" for="a">Version de gauche</label><select id="a" name="a">{opt(cur)}</select><label class="sr" for="b">Version de droite</label><select id="b" name="b">{opt(V[-1]["id"])}</select><button class="btn" type="submit">Comparer ↗</button></form>
<ol class="tl">{items}</ol>
<section class="miss"><h2>Introuvable</h2><ul>
<li><strong>Planche de référence « Creative Engineering × Backstage Studio »</strong> (base de la V4, 27/11/2026) : fournie dans la conversation de travail, elle n’a été conservée ni dans le dépôt ni dans les comptes rendus. Seule la V4 interactive qui en découle est disponible.</li>
<li><strong>Captures des V1 à V9</strong> : prises pendant le travail, mais non enregistrées avec les versions (seules les planches à partir de la V9.1 l’ont été).</li>
</ul></section>
<p class="foot">Source : commits du dossier <span class="mono">prototype-ux/</span> (branche <span class="mono">ux/refonte-uxui</span> du dépôt Antcb/lartbo-matrice), publications du site et de l’artefact, comptes rendus du projet. Écarts avec chaque commit : le script d’isolation des préférences, le lien de retour vers l’historique et, pour les V5 à V8.2.1, le correctif d’affichage de la V8.2.2 (page vide entre 761 et 1023 px).</p>
</main></body></html>''')
open(os.path.join(SITE, 'historique', 'comparer.html'), 'w').write(f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Comparer deux versions · MATRICE (prototype)</title><link rel="stylesheet" href="historique.css?v=2"></head><body class="hist cmp-page">
<form class="cmp bar" method="get"><a href="./">← Historique</a><label class="sr" for="a">Version de gauche</label><select id="a" name="a">{opt(cur)}</select><label class="sr" for="b">Version de droite</label><select id="b" name="b">{opt(V[-1]["id"])}</select><button class="btn" type="submit">Afficher</button></form>
<div class="duo">
<section class="pane" aria-labelledby="la"><p class="pane-head"><span id="la" class="pane-name"></span><a id="oa" class="pane-open" href="../versions/{cur}/" target="_blank" rel="noopener">Ouvrir cette version ↗</a></p><iframe id="fa" title="Version de gauche" src="../versions/{cur}/"></iframe></section>
<section class="pane" aria-labelledby="lb"><p class="pane-head"><span id="lb" class="pane-name"></span><a id="ob" class="pane-open" href="../versions/{V[-1]["id"]}/" target="_blank" rel="noopener">Ouvrir cette version ↗</a></p><iframe id="fb" title="Version de droite" src="../versions/{V[-1]["id"]}/"></iframe></section>
</div>
<script src="comparer.js?v=2"></script></body></html>''')
print(len(V), 'versions générées')

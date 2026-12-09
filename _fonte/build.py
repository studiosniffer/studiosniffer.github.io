"""Gera o site estático da Sniffer (PT e EN) a partir de content.json.

Uso: python3 build.py  ->  saída em dist/
Arquivos de mídia opcionais (se existirem, entram no lugar dos espaços reservados):
  src/assets/films/<slug>-loop.mp4    capa em loop do filme (5 a 8 s, sem som)
  src/assets/films/<slug>-story.jpg   storyboard (bastidores)
  src/assets/films/<slug>-final.jpg   quadro final (bastidores)
  src/assets/people/<arquivo>.mp4     retrato animado (campo "portrait" em content.json)
"""
import json, os, shutil
from pathlib import Path
from jinja2 import Environment, DictLoader

ROOT = Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "dist"
PREVIEW = os.environ.get("PREVIEW") == "1"  # prévia no Claude: links com index.html explícito
IX = "index.html" if PREVIEW else ""
STAGING = os.environ.get("STAGING") == "1"  # endereço temporário: sem CNAME e fora do Google
data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))

BASE = """<!DOCTYPE html>
<html lang="{{ t.lang }}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ page_title }}</title>
{% if preview %}<meta name="claude:search" content="Prévia do site institucional do Sniffer Studio, estúdio de cinema de animação para marcas. Página escura e editorial com abertura em vídeo, grade de seis filmes, sócios com retratos e contato direto. Versões em português e inglês.">{% endif %}
{% if staging %}<meta name="robots" content="noindex">{% endif %}
<meta name="description" content="{{ page_desc }}">
<link rel="canonical" href="{{ site.domain }}{{ url_self }}">
<link rel="alternate" hreflang="pt-BR" href="{{ site.domain }}{{ url_pt }}">
<link rel="alternate" hreflang="en" href="{{ site.domain }}{{ url_en }}">
<meta property="og:title" content="{{ page_title }}">
<meta property="og:description" content="{{ page_desc }}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="{{ r }}assets/style.css">
</head>
<body>
<header class="top">
  <a class="brand" href="{{ r }}{{ home }}{{ ix }}">{% if logo_file %}<img src="{{ r }}assets/logo-mark.png" alt="Sniffer Studio" width="161" height="48">{% else %}Sniffer<span>Studio</span>{% endif %}</a>
  <nav>
    <a href="{{ r }}{{ home }}{{ ix }}#filmes">{{ t.nav.films }}</a>
    <a href="{{ r }}{{ home }}{{ ix }}#quem">{{ t.nav.people }}</a>
    <a href="{{ r }}{{ home }}{{ ix }}#contato">{{ t.nav.contact }}</a>
    <span class="lang"><b>{{ t.this_label }}</b> / <a href="{{ r }}{{ other_path }}{{ ix }}" hreflang="{{ 'en' if lang=='pt' else 'pt-BR' }}">{{ t.other_label }}</a></span>
  </nav>
</header>
{% block main %}{% endblock %}
<footer class="foot">
  {% if logo_file %}<div class="foot-logo"><img class="logo-foot" src="{{ r }}assets/logo-mark-lg.png" alt="Sniffer Studio"><p class="slogan">{{ t.slogan }}</p></div>{% endif %}
  <span>{{ t.footer }}</span>
  <a href="mailto:{{ site.contato }}">{{ site.contato }}</a>
</footer>
<script src="{{ r }}assets/site.js" defer></script>
</body>
</html>"""

HOME = """{% extends "base" %}{% block main %}
<section class="hero">
  <div class="reel">
    {% if site.reel_vimeo %}
    <iframe src="https://player.vimeo.com/video/{{ site.reel_vimeo }}?background=1&dnt=1" title="Sniffer Studio · {{ t.reel_label }}" allow="autoplay; fullscreen" loading="eager"></iframe>
    {% elif reel_file %}
    <video src="{{ r }}assets/{{ reel_file }}" autoplay muted loop playsinline></video>
    {% elif hero_loop %}
    <video src="{{ r }}assets/films/{{ hero_loop }}" autoplay muted loop playsinline></video>
    {% else %}
    <div class="ph ph-reel"><span>{{ t.reel_pending }}</span></div>
    {% endif %}
  </div>
  <div class="hero-text wrap">
    <p class="kicker">{{ t.hero_kicker }}</p>
    <h1>{{ t.hero_title }}</h1>
    <p class="lead">{{ t.hero_text }}</p>
  </div>
</section>

<section id="filmes" class="wrap block">
  <p class="kicker">{{ t.films_kicker }}</p>
  <h2>{{ t.films_title }}</h2>
  <p class="lead narrow">{{ t.films_text }}</p>
  <ol class="grid">
  {% for f in films if f.group == 'mgb' %}
    <li class="card">
      <a href="{{ r }}{{ film_base }}{{ f.slug }}/{{ ix }}">
        <div class="cover">
          {% if f.loop %}<video src="{{ r }}assets/films/{{ f.loop }}" muted loop playsinline autoplay preload="metadata"></video>
          {% else %}<div class="ph"><span>{{ '%02d' % loop.index }}</span></div>{% endif %}
        </div>
        <p class="credit">{{ f.client }} | {{ f[lang].title|upper }}</p>
        <p class="tag">{{ f[lang].format }}{% if f.duration %} · {{ f.duration }}{% endif %}</p>
        <p class="syn">{{ f[lang].synopsis }}</p>
      </a>
    </li>
  {% endfor %}
  </ol>
</section>

<section id="autorais" class="wrap block">
  <p class="kicker">{{ t.own_kicker }}</p>
  <h2>{{ t.own_title }}</h2>
  <p class="lead narrow">{{ t.own_text }}</p>
  <p class="own-links">{% for l in own_links %}<a href="{{ l.url if lang=='pt' else l.url_en }}" rel="noopener">{{ l.label if lang=='pt' else l.label_en }} ↗</a>{% endfor %}</p>
  {% set own = films|selectattr('group','equalto','autoral')|list %}
  {% if own %}<ol class="grid">{% for f in own %}
    <li class="card"><a href="{{ r }}{{ film_base }}{{ f.slug }}/{{ ix }}">
      <div class="cover{% if f.vertical %} vertical{% endif %}">{% if f.loop %}<video src="{{ r }}assets/films/{{ f.loop }}" muted loop playsinline autoplay preload="metadata"></video>{% else %}<div class="ph"><span>RD</span></div>{% endif %}</div>
      <p class="credit">{{ f.client }} | {{ f[lang].title|upper }}</p>
      <p class="tag">{{ f[lang].format }}{% if f.duration %} · {{ f.duration }}{% endif %}</p>
      <p class="syn">{{ f[lang].synopsis }}</p></a></li>
  {% endfor %}</ol>{% else %}<p class="soon">{{ t.own_soon }}</p>{% endif %}
</section>

<section id="quem" class="wrap block">
  <p class="kicker">{{ t.people_kicker }}</p>
  <h2 class="narrow">{{ t.people_title }}</h2>
  <div class="people">
  {% for p in people %}
    <article class="person">
      <div class="portrait">
        {% if p.portrait %}<video src="{{ r }}assets/people/{{ p.portrait }}" muted loop playsinline autoplay></video>
        {% else %}<div class="ph"><span>{{ p.name.split()[0][0] }}{{ p.name.split()[-1][0] }}</span></div>{% endif %}
      </div>
      <h3>{{ p.name }}</h3>
      <p class="role">{{ p[lang].role }}</p>
      {% if p[lang].bio %}<p>{{ p[lang].bio }}</p>{% endif %}
      <a class="mail" href="mailto:{{ p.email }}">{{ p.email }}</a>
    </article>
  {% endfor %}
  </div>
</section>

<section id="contato" class="wrap block contact">
  <p class="kicker">{{ t.contact_kicker }}</p>
  <h2>{{ t.contact_title }}</h2>
  <p class="lead">{{ t.contact_text }}</p>
  <ul class="contacts">
  {% for p in people %}
    <li><span>{{ p.name }}</span><a href="mailto:{{ p.email }}">{{ p.email }}</a></li>
  {% endfor %}
    <li><span>{{ t.contact_general }}</span><a href="mailto:{{ site.contato }}">{{ site.contato }}</a></li>
  </ul>
</section>
{% endblock %}"""

FILM = """{% extends "base" %}{% block main %}
<article class="wrap film">
  <a class="back" href="{{ r }}{{ home }}{{ ix }}#filmes">← {{ t.film_back }}</a>
  <p class="credit big">{{ f.client }} | {{ f[lang].title|upper }}</p>
  <p class="tag">{{ f[lang].format }}{% if f.duration %} · {{ f.duration }}{% endif %}</p>
  <div class="player{% if f.vertical %} vertical{% endif %}">
    {% if f.vimeo %}<iframe src="https://player.vimeo.com/video/{{ f.vimeo }}?title=0&byline=0&portrait=0&dnt=1" title="{{ f.client }} | {{ f[lang].title }}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>
    {% elif f.file %}<video src="{{ r }}assets/films/{{ f.file }}" poster="{{ r }}assets/films/{{ f.poster }}" controls playsinline preload="metadata"></video>
    {% else %}<div class="ph"><span>{{ t.pending_video }}</span></div>{% endif %}
  </div>
  <div class="cols">
    <section><h2 class="small">{{ t.film_synopsis }}</h2><p class="lead">{{ f[lang].synopsis }}</p></section>
    <section><h2 class="small">{{ t.film_credits }}</h2><p>{{ f[lang].credits }}</p></section>
  </div>
  <section class="behind">
    <h2 class="small">{{ t.film_behind }}</h2>
    <p class="narrow">{{ f[lang].behind }}</p>
    <div class="pair">
      <figure>{% if f.story %}<img src="{{ r }}assets/films/{{ f.story }}" alt="{{ t.film_story }} · {{ f[lang].title }}" loading="lazy">{% else %}<div class="ph"><span>{{ t.pending_img }}</span></div>{% endif %}<figcaption>{{ t.film_story }}</figcaption></figure>
      <figure>{% if f.final %}<img src="{{ r }}assets/films/{{ f.final }}" alt="{{ t.film_final }} · {{ f[lang].title }}" loading="lazy">{% else %}<div class="ph"><span>{{ t.pending_img }}</span></div>{% endif %}<figcaption>{{ t.film_final }}</figcaption></figure>
    </div>
  </section>
  <a class="next" href="{{ r }}{{ film_base }}{{ nxt.slug }}/{{ ix }}">{{ t.film_next }}: {{ nxt.client }} | {{ nxt[lang].title|upper }} →</a>
</article>
{% endblock %}"""

env = Environment(loader=DictLoader({"base": BASE, "home": HOME, "film": FILM}), autoescape=True)

if DIST.exists():
    shutil.rmtree(DIST)
shutil.copytree(SRC, DIST)

films_dir = SRC / "assets" / "films"
def media(name):
    return name if (films_dir / name).exists() else ""
for f in data["films"]:
    f["loop"] = media(f"{f['slug']}-loop.mp4")
    f["story"] = media(f"{f['slug']}-story.jpg")
    f["final"] = media(f"{f['slug']}-final.jpg")
    f["file"] = "" if os.environ.get("NOFILMS") == "1" else media(f"{f['slug']}.mp4")
    f["poster"] = media(f"{f['slug']}-poster.jpg")
logo_file = next((n for n in ("logo.png",) if (SRC/"assets"/n).exists()), "")
reel_file = "reel.mp4" if (SRC / "assets" / "reel.mp4").exists() else ""

def write(path, html):
    out = DIST / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")

def pronto(txt):
    return "[" not in (txt or "")
if not PREVIEW:
    data["films"] = [f for f in data["films"] if pronto(f["pt"]["title"])]
    for p in data["people"]:
        for l in ("pt", "en"):
            if not pronto(p[l]["role"]): p[l]["role"] = p[l]["role"].split(" · ")[0]
            if not pronto(p[l]["bio"]): p[l]["bio"] = ""
hero_loop = "" if reel_file or data["site"]["reel_vimeo"] else (data["films"][0]["loop"] if data["films"] else "")

for lang in ("pt", "en"):
    t = data[lang]
    prefix = "" if lang == "pt" else "en/"
    other_prefix = "en/" if lang == "pt" else ""
    common = dict(t=t, lang=lang, site=data["site"], films=data["films"], people=data["people"], own_links=data.get("own_links", []),
                  reel_file=reel_file, logo_file=logo_file, hero_loop=hero_loop, ix=IX, preview=PREVIEW, staging=STAGING, film_base=prefix + "filmes/")
    # home: r = caminho relativo até a raiz
    r = "" if lang == "pt" else "../"
    write(prefix + "index.html", env.get_template("home").render(
        **common, r=r, home=prefix, other_path=other_prefix,
        page_title=t["title"], page_desc=t["description"],
        url_self="/" + prefix, url_pt="/", url_en="/en/"))
    n = len(data["films"])
    for i, f in enumerate(data["films"]):
        depth = 2 if lang == "pt" else 3
        r = "../" * depth
        p = f"filmes/{f['slug']}/"
        write(prefix + p + "index.html", env.get_template("film").render(
            **common, r=r, f=f, nxt=[x for x in data["films"] if x["group"]==f["group"]][([x["slug"] for x in data["films"] if x["group"]==f["group"]].index(f["slug"])+1) % len([x for x in data["films"] if x["group"]==f["group"]])], home=prefix,
            other_path=other_prefix + p,
            page_title=f"{f['client']} | {f[lang]['title']} · Sniffer Studio",
            page_desc=f[lang]["synopsis"],
            url_self="/" + prefix + p, url_pt="/" + p, url_en="/en/" + p))

if not (PREVIEW or STAGING): (DIST / "CNAME").write_text("studiosniffer.com\n")
print("ok:", sorted(str(p.relative_to(DIST)) for p in DIST.rglob("*.html")))

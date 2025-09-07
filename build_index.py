# -*- coding: utf-8 -*-
import os, re, html, textwrap, json

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT, "tanulmanyok")
OUT_FILE = os.path.join(ROOT, "index.html")
MANIFEST_FILE = os.path.join(ROOT, "manifest.json")

INTRO_HTML = """
<p>A mitológiában megjelennek a valós események torzult emlékei (euhemerizmus). Így jogosan várhatjuk, hogy tanulmányozva a mítoszokat az emberiség közös múltjának árnyékára is rábukkanunk.</p>

<p>Minden ma élő ember Noé leszármazottja. Noé családja minden bizonnyal tudott a teremtésről, az Édenről, a bukásról, az erőszakosság térnyeréséről és természetesen az özönvízről is. Voltak alapvető ismereteik Istenről, az ígéretekről, sátánról, a pokolról és talán az eljövendő ítéletről is. Az ismeret ezen a ponton volt utoljára viszonylag tiszta az ősi világban. Noé leszármazottjai Bábel jegyében elfeledkeztek Istenről. Hamis isteneket kezdtek el imádni,</p>

<blockquote><em>„mint akik Isten igazságát hazugsággal cserélték fel, és a teremtett dolgokat tisztelték és szolgálták a Teremtő helyett”</em></blockquote>
<p style="text-align:right;margin-top:-0.5rem;">(Róma 1:25)</p>

<p>De mivel minden nemzetség Noé családjából származik, a korábbi ismereteknek széles körben meg kellett maradnia valamilyen formában, és be kellett, hogy épüljenek a különböző népek hiedelemvilágába.</p>
""".strip()

def read_text(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def extract_title(html_text, fallback):
    # <title>…</title>
    m = re.search(r"<title[^>]*>(.*?)</title>", html_text, re.I | re.S)
    if m:
        return html.unescape(m.group(1)).strip()
    # első <h1>
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html_text, re.I | re.S)
    if m:
        # szedjük ki a tageket
        t = re.sub(r"<.*?>", "", m.group(1)).strip()
        if t:
            return html.unescape(t)
    # fájlnévből emberibb cím
    name = os.path.splitext(os.path.basename(fallback))[0]
    name = name.replace("_", " ").replace("-", " ").strip()
    return name.capitalize()

def extract_desc(html_text):
    # meta description
    m = re.search(
        r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']',
        html_text, re.I | re.S
    )
    if m:
        return html.unescape(m.group(1)).strip()
    # első érdemi <p> (ami nem üres és nem tartalmaz csak képletet)
    ps = re.findall(r"<p[^>]*>(.*?)</p>", html_text, re.I | re.S)
    for p in ps:
        # csupasz szöveg
        text = re.sub(r"<.*?>", "", p).strip()
        text = re.sub(r"\s+", " ", text)
        if len(text) >= 30:
            return html.unescape(text[:260] + ("…" if len(text) > 260 else ""))
    return "Rövid ismertető hamarosan…"

def gather_entries():
    if not os.path.exists(MANIFEST_FILE):
        print("⚠️ Nincs manifest.json, üres listát adok vissza.")
        return []
    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        items = json.load(f)

    entries = []
    for item in items:
        file = item["file"]
        path = os.path.join(SRC_DIR, file)
        if not os.path.exists(path):
            print(f"⚠️ Hiányzó fájl: {file}")
            continue
        title = item.get("title", file)
        desc = item.get("desc", "Rövid ismertető hamarosan…")
        url = f"tanulmanyok/{file}"
        data_text = (title + " " + desc).lower()
        entries.append(dict(title=title, desc=desc, url=url, data_text=data_text))
    return entries

def build_html(entries):
    cards_html = []
    for e in entries:
        cards_html.append(f"""
      <article class="card" data-text="{html.escape(e['data_text'])}">
        <h2>{html.escape(e['title'])}</h2>
        <p>{html.escape(e['desc'])}</p>
        <a href="{html.escape(e['url'])}">Megnyitás</a>
      </article>""")
    cards = "\n".join(cards_html) if cards_html else "<p>Még nincs elérhető tanulmány.</p>"

    template = f"""<!doctype html>
<html lang="hu">
<head>
  <meta charset="utf-8">
  <title>Tanulmányok – Index</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root {{ --maxw: 1000px; }}
    body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin:0; color:#111; line-height:1.55; }}
    header {{ padding: 2rem 1rem 1rem; background: #f7f7f7; border-bottom: 1px solid #eaeaea; }}
    header h1 {{ margin:0 0 .5rem; font-size: clamp(1.6rem, 2.6vw, 2.2rem); }}
    main {{ max-width: var(--maxw); margin: 1rem auto 3rem; padding: 0 1rem; }}
    .intro {{ max-width: var(--maxw); margin: 1rem auto 1.5rem; padding: 0 1rem; }}
    .intro blockquote {{ margin: 0.6rem 0; padding: 0.6rem 0.8rem; border-left: 4px solid #ddd; background:#fafafa; }}
    .search {{ width: 100%; padding: .8rem 1rem; font-size: 1rem; border: 1px solid #ddd; border-radius: .6rem; }}
    .grid {{ display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); margin-top: 1rem; }}
    .card {{ border: 1px solid #e5e5e5; border-radius: .8rem; padding: 1rem; background: #fff; transition: box-shadow .2s ease; }}
    .card:hover {{ box-shadow: 0 6px 16px rgba(0,0,0,.06); }}
    .card h2 {{ margin: 0 0 .5rem; font-size: 1.1rem; }}
    .card p {{ margin: .3rem 0 .8rem; color: #555; font-size: .95rem; }}
    .card a {{ text-decoration: none; padding: .6rem .8rem; display: inline-block; border: 1px solid #ddd; border-radius: .5rem; }}
    footer {{ max-width: var(--maxw); margin: 0 auto; padding: 1rem; color:#666; font-size:.9rem; }}
  </style>
</head>
<body>
  <header>
    <h1>Tanulmányok</h1>
    <p>Válogatás a LaTeX-ből konvertált írásokból.</p>
  </header>

  <section class="intro">
    {INTRO_HTML}
  </section>

  <main>
    <input class="search" id="q" type="search" placeholder="Keresés cím és leírás szerint…">

    <section class="grid" id="list">
      {cards}
    </section>
  </main>

  <footer>
    <p>© <span id="y"></span> Szerző</p>
  </footer>

  <script>
    // kereső – kliens oldali szűrés
    const q = document.getElementById('q');
    const cards = [...document.querySelectorAll('.card')];
    q.addEventListener('input', () => {{
      const s = q.value.toLowerCase().trim();
      cards.forEach(c => {{
        const hay = (c.innerText + ' ' + (c.dataset.text || '')).toLowerCase();
        c.style.display = hay.includes(s) ? '' : 'none';
      }});
    }});
    // év a láblécben
    document.getElementById('y').textContent = new Date().getFullYear();
  </script>
</body>
</html>"""
    return template

def main():
    entries = gather_entries()
    html_out = build_html(entries)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"✓ Elkészült: {OUT_FILE} ({len(entries)} kártya)")

if __name__ == "__main__":
    main()

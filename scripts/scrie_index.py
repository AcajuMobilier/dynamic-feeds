#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scrie pagina de index lângă feeduri: pentru fiecare feed, adresa completă
cu buton de copiere, starea ultimei rulări, numărul de produse și mărimea.
Nu e cerută de niciun consumator; e pentru oamenii care dau linkurile mai departe.

Rulare:  python scripts/scrie_index.py public
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import Configurare, feeduri_disponibile, magazine  # noqa: E402
from src.consola import pregateste as pregateste_consola            # noqa: E402

pregateste_consola()

SABLON = """<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Feeduri de produse</title>
<style>
  :root { color-scheme: light dark;
    --fundal:#f6f6f4; --card:#fff; --text:#1b1b1b; --slab:#6b6b6b; --linie:#e3e3df;
    --accent:#0b7a4b; --accent-text:#fff; --cod:#f0f0ec;
    --ok:#0b7a4b; --ok-fundal:#e3f3ea; --atentie:#8a5a00; --atentie-fundal:#fdf1d8;
    --eroare:#a3221b; --eroare-fundal:#fbe4e2; }
  @media (prefers-color-scheme: dark) { :root {
    --fundal:#111; --card:#1b1b1b; --text:#ececec; --slab:#9a9a9a; --linie:#2e2e2e;
    --accent:#3cc48a; --accent-text:#0b1a12; --cod:#242424;
    --ok:#3cc48a; --ok-fundal:#13291e; --atentie:#e8b24d; --atentie-fundal:#2c2412;
    --eroare:#f07a70; --eroare-fundal:#2e1715; } }
  * { box-sizing:border-box; }
  body { background:var(--fundal); color:var(--text); margin:0;
         font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif; }
  main { max-width:56rem; margin:0 auto; padding:2.5rem 1rem 3rem; }
  header { display:flex; flex-wrap:wrap; gap:1rem; align-items:flex-end; justify-content:space-between;
           margin-bottom:2rem; }
  h1 { font-size:1.6rem; line-height:1.2; margin:0 0 .3rem; letter-spacing:-.01em; }
  .sub { color:var(--slab); margin:0; }
  h2 { font-size:.8rem; font-weight:650; text-transform:uppercase; letter-spacing:.06em;
       color:var(--slab); margin:2rem 0 .75rem; }
  .feed { background:var(--card); border:1px solid var(--linie); border-radius:12px;
          padding:1rem 1.1rem; margin-bottom:.75rem; }
  .cap { display:flex; flex-wrap:wrap; gap:.5rem .75rem; align-items:baseline; margin-bottom:.6rem; }
  .nume { font-weight:650; font-size:1.05rem; }
  .meta { color:var(--slab); font-size:.88rem; font-variant-numeric:tabular-nums; }
  .stare { font-size:.78rem; font-weight:600; padding:.1rem .5rem; border-radius:999px; }
  .stare.ok { color:var(--ok); background:var(--ok-fundal); }
  .stare.vechi { color:var(--atentie); background:var(--atentie-fundal); }
  .stare.picat { color:var(--eroare); background:var(--eroare-fundal); }
  .adresa { display:flex; gap:.5rem; align-items:stretch; }
  code { flex:1; min-width:0; display:block; background:var(--cod); border-radius:8px;
         padding:.55rem .7rem; font:14px/1.45 ui-monospace,"Cascadia Mono",Consolas,monospace;
         overflow-wrap:anywhere; user-select:all; }
  button, .buton { font:inherit; font-size:.9rem; font-weight:600; border-radius:8px; cursor:pointer;
                   padding:.5rem .85rem; white-space:nowrap; text-decoration:none;
                   display:inline-flex; align-items:center; justify-content:center; }
  .copiaza { background:var(--accent); color:var(--accent-text); border:0; min-width:6.5rem; }
  .copiaza.gata { opacity:.85; }
  .secundar { background:transparent; color:var(--text); border:1px solid var(--linie); }
  button:focus-visible, .buton:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
  footer { color:var(--slab); font-size:.85rem; margin-top:2.5rem; }
  footer a { color:var(--accent); }
  @media (max-width:560px) {
    .adresa { flex-direction:column; }
    .copiaza { width:100%; }
  }
</style>
</head>
<body>
<main>
<header>
  <div>
    <h1>Feeduri de produse</h1>
    <p class="sub">Generate automat din Shopify, actualizate la fiecare 2 ore. Adresele nu se schimbă.</p>
  </div>
  <button type="button" class="buton secundar" id="copiaza-toate">Copiază toate linkurile</button>
</header>
%%GRUPURI%%
<footer>Ultima generare: %%MOMENT%% UTC%%RULARE%%</footer>
</main>
<script>
(function () {
  function copiaza(text, buton, eticheta) {
    function gata(ok) {
      buton.textContent = ok ? "Copiat ✓" : "Selectează și copiază";
      buton.classList.toggle("gata", ok);
      setTimeout(function () { buton.textContent = eticheta; buton.classList.remove("gata"); }, 1800);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { gata(true); }, function () { rezerva(); });
    } else { rezerva(); }
    function rezerva() {
      var t = document.createElement("textarea");
      t.value = text; t.setAttribute("readonly", ""); t.style.position = "fixed"; t.style.opacity = "0";
      document.body.appendChild(t); t.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(t);
      gata(ok);
    }
  }
  document.querySelectorAll(".copiaza").forEach(function (b) {
    b.addEventListener("click", function () { copiaza(b.dataset.url, b, "Copiază"); });
  });
  var toate = document.getElementById("copiaza-toate");
  toate.addEventListener("click", function () {
    var linii = [];
    document.querySelectorAll(".feed").forEach(function (f) {
      linii.push(f.dataset.eticheta + ": " + f.dataset.url);
    });
    copiaza(linii.join("\\n"), toate, "Copiază toate linkurile");
  });
})();
</script>
</body>
</html>
"""

ORDINE_CANALE = ["Favi", "Google Shopping", "Facebook", "RTB House", "Google Ads DSA"]


def marime_lizibila(octeti: int) -> str:
    for unitate in ("B", "KB", "MB", "GB"):
        if octeti < 1024 or unitate == "GB":
            return f"{octeti:.0f} {unitate}" if unitate == "B" else f"{octeti:.1f} {unitate}"
        octeti /= 1024
    return f"{octeti:.1f} GB"


def canal(cfg) -> str:
    """Numele consumatorului, din formatul și șablonul feedului."""
    if cfg.format == "favi":
        return "Favi"
    if cfg.format == "rtb":
        return "RTB House"
    if cfg.format == "dsa":
        return "Google Ads DSA"
    if str(cfg.extra.get("sablon", "")).endswith("_fb"):
        return "Facebook"
    return "Google Shopping"


def numar_produse(fisier: Path) -> str:
    try:
        if fisier.suffix == ".xml":
            return str(len(re.findall(r"<SHOPITEM>|<item>", fisier.read_text(encoding="utf-8"))))
        if fisier.suffix == ".csv":
            with open(fisier, encoding="utf-8-sig") as f:
                return str(max(0, sum(1 for _ in f) - 1))
    except OSError:
        return "?"
    return ""


def main() -> int:
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    if not folder.is_dir():
        print(f"EROARE: folderul {folder} nu există.")
        return 1

    # starea scrisă de genereaza.py: ce feed a fost regenerat și ce a rămas vechi
    stare = {}
    try:
        for f in json.loads((folder / "stare.json").read_text(encoding="utf-8")).get("feeduri", []):
            stare[f.get("fisier")] = f
    except (OSError, ValueError):
        pass

    # feedurile din configurare, cu magazinul și canalul lor
    toate_magazinele = magazine()
    pe_fisier = {}
    for nume in feeduri_disponibile():
        cfg = Configurare(nume)
        pe_fisier[cfg.fisier] = cfg

    grupuri: dict[str, list[tuple]] = {k: [] for k in toate_magazinele}
    altele = []
    for fisier in sorted(folder.iterdir()):
        if fisier.name in ("index.html", "stare.json") or not fisier.is_file():
            continue
        cfg = pe_fisier.get(fisier.name)
        url = (cfg.url_baza if cfg else "") + fisier.name
        if cfg:
            grupuri[cfg.magazin.cheie].append((canal(cfg), fisier, url))
        else:
            altele.append(("Alt fișier", fisier, url))

    blocuri, total = [], 0
    for cheie, lista in list(grupuri.items()) + [("_altele", altele)]:
        if not lista:
            continue
        titlu = toate_magazinele[cheie].nume if cheie in toate_magazinele else "Alte fișiere"
        lista.sort(key=lambda x: (ORDINE_CANALE.index(x[0]) if x[0] in ORDINE_CANALE else 99, x[1].name))
        carduri = []
        for eticheta_canal, fisier, url in lista:
            total += 1
            st = stare.get(fisier.name) or {}
            if not st:
                pastila = ""
            elif st.get("ok"):
                pastila = '<span class="stare ok">regenerat</span>'
            elif st.get("pastrat_live"):
                pastila = '<span class="stare vechi">a picat, a rămas versiunea veche</span>'
            else:
                pastila = '<span class="stare picat">a picat</span>'
            produse = numar_produse(fisier)
            meta = " · ".join(x for x in [
                f"{produse} produse" if produse else "",
                marime_lizibila(fisier.stat().st_size)] if x)
            eticheta = f"{eticheta_canal} {titlu}"
            u, n = html.escape(url, quote=True), html.escape(fisier.name)
            carduri.append(
                f'<section class="feed" data-url="{u}" data-eticheta="{html.escape(eticheta, quote=True)}">\n'
                f'  <div class="cap"><span class="nume">{html.escape(eticheta_canal)}</span>'
                f'<span class="meta">{n} · {meta}</span>{pastila}</div>\n'
                f'  <div class="adresa"><code>{u}</code>'
                f'<button type="button" class="buton copiaza" data-url="{u}">Copiază</button>'
                f'<a class="buton secundar" href="{html.escape(fisier.name, quote=True)}" download>Descarcă</a>'
                f'</div>\n</section>'
            )
        blocuri.append(f"<h2>{html.escape(titlu)}</h2>\n" + "\n".join(carduri))

    rulare = ""
    server, repo, run_id = (os.environ.get("GITHUB_SERVER_URL"),
                            os.environ.get("GITHUB_REPOSITORY"),
                            os.environ.get("GITHUB_RUN_ID"))
    if server and repo and run_id:
        rulare = f' · <a href="{server}/{repo}/actions/runs/{run_id}">vezi rularea</a>'

    pagina = (SABLON
              .replace("%%GRUPURI%%", "\n".join(blocuri) or "<p>Niciun feed publicat.</p>")
              .replace("%%MOMENT%%", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"))
              .replace("%%RULARE%%", rulare))
    (folder / "index.html").write_text(pagina, encoding="utf-8")
    print(f"Index scris în {folder / 'index.html'} ({total} feeduri).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

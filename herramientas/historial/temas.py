import re, sys, pathlib
FUENTES = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&family=Fraunces:ital,opsz,wght@0,9..144,600;1,9..144,600&family=Source+Sans+3:wght@400;600;700&family=Nunito:wght@800&family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">'
TEMA = '<script>try{var t=localStorage.getItem("bt-tema");if(t)document.documentElement.dataset.tema=t;}catch(e){}</script>'
def logo(m):
    w = m.group(1)
    return (f'<svg class="logo" viewBox="0 0 32 32" width="{w}" height="{w}" aria-hidden="true">'
            '<rect class="logo__fondo" width="32" height="32" rx="8"/>'
            '<g class="logo__a" fill="currentColor" stroke="currentColor" stroke-width="1.6">'
            '<line x1="9" y1="9" x2="9" y2="25"/><rect x="6.5" y="14" width="5" height="8" rx="1" stroke="none"/>'
            '<line x1="16" y1="6" x2="16" y2="22"/><rect x="13.5" y="9" width="5" height="9" rx="1" stroke="none"/></g>'
            '<g class="logo__b" fill="currentColor" stroke="currentColor" stroke-width="1.6">'
            '<line x1="23" y1="4" x2="23" y2="17"/><rect x="20.5" y="6" width="5" height="8" rx="1" stroke="none"/></g></svg>')
PROB = '''<div class="probador" role="group" aria-label="Probar estilo">Estilo:
  <button data-tema="">Original</button><button data-tema="analista">Analista</button><button data-tema="mentor">Mentor</button><button data-tema="mesa">Mesa</button>
</div>
'''
for f in ["index.html", "guias/velas-japonesas.html"]:
    p = pathlib.Path(f); s = p.read_text(encoding="utf-8")
    s = re.sub(r'<link href="https://fonts.googleapis.com/css2[^"]*" rel="stylesheet">', FUENTES, s)
    s = re.sub(r'(<link rel="stylesheet" href="[^"]*estilos.css">)', r'\1\n  ' + TEMA, s)
    s = re.sub(r'<img src="(?:\.\./)?assets/logo.svg" alt="" width="(\d+)" height="\d+">', logo, s)
    s = re.sub(r'(<script src="[^"]*velas.js"></script>)', PROB + r'\1', s)
    p.write_text(s, encoding="utf-8")
    print(f, s.count('class="logo"'), s.count('probador'), s.count('bt-tema'))

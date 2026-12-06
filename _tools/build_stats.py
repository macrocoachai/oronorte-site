"""Build the sourced statistics page (EN + ES). Edit STATS below; every number must keep its primary source link."""
import json, html
CHECKED = '2026-12-05'
STATS = [
 dict(n='44.9M', en='people age 5 and older speak Spanish at home in the United States, about 1 in 7.', es='personas de 5 años o más hablan español en casa en Estados Unidos, alrededor de 1 de cada 7.',
      src='USAFacts, from U.S. Census Bureau American Community Survey', yr='latest ACS', url='https://usafacts.org/answers/how-many-people-speak-spanish-at-home/country/united-states/', cat='market'),
 dict(n='74.2M', en='people age 5+ (22.9%) speak a language other than English at home; Spanish is more than half of them.', es='personas de 5+ años (22.9%) hablan en casa un idioma distinto al inglés; el español es más de la mitad.',
      src='USAFacts, from U.S. Census Bureau American Community Survey', yr='2025', url='https://usafacts.org/answers/how-many-people-speak-a-language-other-than-english-at-home/country/united-states/', cat='market'),
 dict(n='39%', en='of people who speak Spanish at home said they speak English “less than very well.”', es='de quienes hablan español en casa dijeron hablar inglés “menos que muy bien”.',
      src='U.S. Census Bureau, Language Use in the United States: 2019', yr='2019', url='https://census.gov/library/stories/2022/12/languages-we-speak-in-united-states.html', cat='market'),
 dict(n='76%', en='of online shoppers prefer to buy products with information in their native language (8,709 consumers, 29 countries).', es='de los compradores en línea prefieren comprar productos con información en su idioma (8,709 consumidores, 29 países).',
      src='CSA Research, “Can’t Read, Won’t Buy – B2C”', yr='2020', url='https://csa-research.com/l/media/Consumers-Prefer-their-Own-Language', cat='language'),
 dict(n='65%', en='prefer content in their own language, even if it is poor quality.', es='prefieren contenido en su idioma, aunque sea de mala calidad.',
      src='CSA Research, “Can’t Read, Won’t Buy – B2C”', yr='2020', url='https://csa-research.com/l/media/Consumers-Prefer-their-Own-Language', cat='language'),
 dict(n='40%', en='say they will never buy from websites in other languages.', es='dicen que nunca comprarán en sitios web en otros idiomas.',
      src='CSA Research via tcworld, “Can’t Read, Won’t Buy”', yr='2020', url='https://www.tcworld.info/news/cant-read-wont-buy-1061', cat='language'),
 dict(n='90%', en='of consumers rate an “immediate” response as important or very important when they have a customer service question; 60% define “immediate” as 10 minutes or less.', es='de los consumidores califican una respuesta “inmediata” como importante o muy importante cuando tienen una pregunta de servicio; 60% define “inmediata” como 10 minutos o menos.',
      src='HubSpot Research', yr='2018', url='https://blog.hubspot.com/sales/live-chat-go-to-market-flaw', cat='speed'),
 dict(n='42 hrs', en='was the average time to answer a web lead among 2,241 U.S. companies audited; 23% never answered at all.', es='fue el tiempo promedio para responder a un contacto web entre 2,241 empresas de EE. UU. auditadas; 23% nunca respondió.',
      src='Oldroyd, McElheran & Elkington, “The Short Life of Online Sales Leads,” Harvard Business Review', yr='2011', url='https://scholarsarchive.byu.edu/facpub/9711', cat='speed'),
 dict(n='7×', en='more likely to qualify a lead when a firm tries to contact it within an hour, versus an hour later (1.25 million leads analyzed).', es='más probable calificar un contacto cuando la empresa intenta contactarlo en la primera hora, frente a una hora después (1.25 millones de contactos analizados).',
      src='Oldroyd, McElheran & Elkington, Harvard Business Review', yr='2011', url='https://scholarsarchive.byu.edu/facpub/9711', cat='speed'),
 dict(n='36.2M', en='small businesses operate in the U.S., 99.9% of all U.S. businesses.', es='pequeñas empresas operan en EE. UU., el 99.9% de todas las empresas del país.',
      src='U.S. SBA Office of Advocacy, 2025 Small Business Profile', yr='2025', url='https://advocacy.sba.gov/wp-content/uploads/2025/06/United_States_2025-State-Profile.pdf', cat='business'),
 dict(n='406,086', en='Hispanic-owned employer firms (about 7.1% of U.S. employer firms) generated $572.9 billion in revenue.', es='empresas empleadoras de propietarios hispanos (cerca del 7.1% del total) generaron $572.9 mil millones en ingresos.',
      src='U.S. Census Bureau, Annual Business Survey', yr='2021 data', url='https://census.gov/library/stories/2024/10/hispanic-owned-businesses.html', cat='business'),
 dict(n='$3T', en='was U.S. Latino consumption in 2024; U.S. Latino GDP reached $4.4 trillion.', es='fue el consumo de los latinos en EE. UU. en 2024; el PIB latino de EE. UU. llegó a $4.4 billones.',
      src='UCLA / Cal Lutheran, U.S. Latino GDP Report', yr='2024', url='https://newsroom.ucla.edu/releases/us-latino-gdp', cat='business'),
]
CATS = {'en': {'market': 'The bilingual market', 'language': 'Language and buying', 'speed': 'Response speed', 'business': 'Small and Hispanic-owned business'},
        'es': {'market': 'El mercado bilingüe', 'language': 'Idioma y compras', 'speed': 'Velocidad de respuesta', 'business': 'Pequeñas empresas y empresas hispanas'}}
T = {
 'en': dict(path='/stats/bilingual-customer-service/', alt='/es/stats/atencion-bilingue/', lang='en', title='Bilingual Customer Service Statistics (2026) | ORONORTE',
   desc='Sourced statistics on Spanish-speaking customers, language preferences and response speed for U.S. small businesses. Every number links to its original source.',
   eye='Research · updated ' + CHECKED, h1='Bilingual customer service statistics', lead='Numbers for anyone writing about Spanish-speaking customers, language and response speed in U.S. small business. Every figure links to its original publisher. Free to cite with a link to this page.',
   src='Source', open='Open source', cite_h='Cite this page', cite='ORONORTE, “Bilingual Customer Service Statistics,” oronorte.com/stats/bilingual-customer-service/, checked ' + CHECKED + '.', copy='Copy citation', copied='Copied',
   take_h='What it means for a small business', take=['A large share of U.S. customers live in Spanish at home, and most shoppers prefer to buy in their own language.', 'Customers expect replies in minutes, while many companies take hours or never answer.', 'For a small business that serves both languages, answering fast in the customer’s language is the gap worth closing.'],
   take_note='This section is ORONORTE’s reading of the figures above, not a finding of the cited studies.',
   meth_h='How we check these numbers', meth='We only list figures we could trace to the original publisher (government data, the research firm or the journal). Years are shown so you can judge how current each number is; some widely cited studies are older. Global surveys are labeled as global. Spot an error or a newer figure? Email hello@oronorte.com and we will correct it.',
   cta_h='Want answers in both languages, day and night?', cta='See NORTE', cta2='Is it worth it for me? 1-minute check', other='Leer en español', home='/', pilot='/pilot/'),
 'es': dict(path='/es/stats/atencion-bilingue/', alt='/stats/bilingual-customer-service/', lang='es', title='Estadísticas de atención al cliente bilingüe (2026) | ORONORTE',
   desc='Estadísticas con fuentes sobre clientes hispanohablantes, preferencias de idioma y velocidad de respuesta para pequeñas empresas en EE. UU. Cada número enlaza a su fuente original.',
   eye='Investigación · actualizado ' + CHECKED, h1='Estadísticas de atención al cliente bilingüe', lead='Datos para quien escriba sobre clientes hispanohablantes, idioma y velocidad de respuesta en pequeñas empresas de EE. UU. Cada cifra enlaza a su fuente original. Puedes citarla libremente con un enlace a esta página.',
   src='Fuente', open='Abrir fuente', cite_h='Cita esta página', cite='ORONORTE, “Estadísticas de atención al cliente bilingüe”, oronorte.com/es/stats/atencion-bilingue/, consultado ' + CHECKED + '.', copy='Copiar cita', copied='Copiado',
   take_h='Qué significa para una pequeña empresa', take=['Una gran parte de los clientes en EE. UU. vive en español en casa, y la mayoría prefiere comprar en su idioma.', 'Los clientes esperan respuesta en minutos, mientras muchas empresas tardan horas o nunca contestan.', 'Para un negocio que atiende en los dos idiomas, responder rápido en el idioma del cliente es la brecha que vale la pena cerrar.'],
   take_note='Esta sección es la lectura de ORONORTE sobre las cifras anteriores, no una conclusión de los estudios citados.',
   meth_h='Cómo verificamos estas cifras', meth='Solo publicamos cifras que pudimos rastrear hasta su publicador original (datos del gobierno, la firma de investigación o la revista). Mostramos el año para que juzgues qué tan actual es cada número; algunos estudios muy citados son antiguos. Las encuestas globales están marcadas como globales. ¿Ves un error o una cifra más nueva? Escribe a hello@oronorte.com y lo corregimos.',
   cta_h='¿Quieres responder en los dos idiomas, de día y de noche?', cta='Conoce NORTE', cta2='¿Me conviene? Evaluación de 1 minuto', other='Read in English', home='/es/', pilot='/pilot/?lang=es'),
}
CSS = '''*{box-sizing:border-box}:root{--ink:#04050A;--text:#F2EEE4;--soft:#C9C2B2;--mute:#8E8878;--gold:#E9C25A;--gold2:#F7DC86;--line:rgba(255,236,190,.12);--line2:rgba(255,236,190,.24);--metal:linear-gradient(120deg,#B8872E,#FFF3C4 28%,#E9C25A 46%,#A97B26 66%,#F7DC86)}
html{background:#04050A}body{margin:0;background:#04050A radial-gradient(ellipse 120% 700px at 50% -10%,#1d1608 0%,#04050A 70%) no-repeat;color:var(--text);font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--gold2)}:focus-visible{outline:2px solid #FFF3C4;outline-offset:3px}
.top{display:flex;align-items:center;gap:14px;max-width:1100px;margin:0 auto;padding:18px 20px}
.brand{display:flex;align-items:center;gap:10px;color:var(--text);text-decoration:none;font:700 13px Inter;letter-spacing:.32em;min-height:44px}.top .sp{flex:1}
.pill{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line2);color:var(--soft);text-decoration:none;font:600 13px Inter}
main{max-width:1100px;margin:0 auto;padding:30px 20px 60px}
.eye{font:600 12px Inter;letter-spacing:.3em;text-transform:uppercase;color:var(--gold)}
h1{font:800 clamp(36px,6vw,68px)/1.02 Inter;letter-spacing:-.035em;margin:16px 0 0;max-width:16ch}
.lead{color:var(--soft);font-size:18px;line-height:1.6;max-width:62ch;margin:20px 0 0}
h2{font:700 clamp(24px,3vw,32px)/1.15 Inter;letter-spacing:-.02em;margin:56px 0 18px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.stat{border:1px solid var(--line2);border-radius:20px;padding:24px;background:linear-gradient(180deg,rgba(233,194,90,.05),rgba(255,255,255,.015));display:flex;flex-direction:column;gap:12px}
.stat b{font:800 46px/1 Inter;letter-spacing:-.03em;background:var(--metal);-webkit-background-clip:text;background-clip:text;color:transparent;padding-bottom:.08em}
.stat p{margin:0;font-size:16px;line-height:1.5}
.stat .s{margin-top:auto;font-size:13px;line-height:1.45;color:var(--mute)}.stat .s a{display:inline-flex;align-items:center;min-height:32px}
.box{border:1px solid var(--line2);border-radius:20px;padding:24px;background:rgba(255,255,255,.02)}
.box ul{margin:0;padding-left:20px;line-height:1.65;color:var(--soft);font-size:16px}.note{color:var(--mute);font-size:13px;margin:12px 0 0}
.cite{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.cite code{flex:1;min-width:240px;font:13px/1.5 ui-monospace,Menlo,monospace;color:var(--soft);background:rgba(0,0,0,.35);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
button{min-height:44px;padding:0 18px;border-radius:999px;border:1px solid var(--line2);background:none;color:var(--gold2);font:600 14px Inter;cursor:pointer}
.meth{color:var(--soft);line-height:1.65;font-size:15px;max-width:75ch}
.cta{margin-top:56px;text-align:center;border:1px solid var(--line2);border-radius:24px;padding:40px 20px;background:linear-gradient(180deg,rgba(233,194,90,.08),transparent)}
.cta h2{margin:0 0 20px}.btn{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 24px;border-radius:999px;text-decoration:none;font:600 15px Inter;margin:6px}
.gold{background:linear-gradient(135deg,#FCE7A2,#E9C25A 48%,#C2913A);color:#140E04}.ghost{border:1px solid var(--line2);color:var(--text)}
footer{max-width:1100px;margin:0 auto;padding:30px 20px;color:var(--mute);font-size:13px;border-top:1px solid var(--line)}footer a{color:var(--soft);display:inline-flex;min-height:44px;align-items:center}
@media (max-width:520px){.stat b{font-size:40px}.lead{font-size:17px}}'''
for L, t in T.items():
    secs = ''
    for c in ['market', 'language', 'speed', 'business']:
        def tr(x):
            if L != 'es': return x
            for a, b in [(', from ', ', con datos de '), (' via ', ' vía '), ('latest ACS', 'ACS más reciente'), ('2021 data', 'datos de 2021')]: x = x.replace(a, b)
            return x
        cards = ''.join(f'<article class="stat"><b>{s["n"]}</b><p>{html.escape(s[L])}</p><div class="s">{t["src"]}: {html.escape(tr(s["src"]))} ({html.escape(tr(s["yr"]))}) · <a href="{s["url"]}" rel="noopener" target="_blank">{t["open"]} ↗</a></div></article>' for s in STATS if s['cat'] == c)
        secs += f'<h2>{CATS[L][c]}</h2><div class="grid">{cards}</div>'
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": t['h1'], "description": t['desc'], "inLanguage": L, "dateModified": CHECKED, "url": "https://oronorte.com" + t['path'],
         "author": {"@type": "Organization", "@id": "https://oronorte.com/#org", "name": "ORONORTE"}, "publisher": {"@id": "https://oronorte.com/#org"},
         "citation": sorted({s['url'] for s in STATS})},
        {"@type": "Organization", "@id": "https://oronorte.com/#org", "name": "ORONORTE", "url": "https://oronorte.com/"}]}
    page = f'''<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']}</title><meta name="description" content="{t['desc']}"><link rel="canonical" href="https://oronorte.com{t['path']}">
<link rel="alternate" hreflang="en" href="https://oronorte.com{T['en']['path']}"><link rel="alternate" hreflang="es" href="https://oronorte.com{T['es']['path']}"><link rel="alternate" hreflang="x-default" href="https://oronorte.com{T['en']['path']}">
<meta property="og:type" content="article"><meta property="og:title" content="{t['h1']}"><meta property="og:description" content="{t['desc']}"><meta property="og:url" content="https://oronorte.com{t['path']}"><meta property="og:image" content="https://oronorte.com/og-{L}.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.svg"><meta name="theme-color" content="#04050A">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body>
<header class="top"><a class="brand" href="{t['home']}"><svg width="20" height="20" viewBox="-50 -50 100 100" aria-hidden="true"><path d="M0 -48 L7 -7 L48 0 L7 7 L0 48 L-7 7 L-48 0 L-7 -7 Z" fill="#E9C25A"/></svg>ORONORTE</a><span class="sp"></span><a class="pill" href="{t['alt']}" hreflang="{'es' if L=='en' else 'en'}">{t['other']}</a></header>
<main><div class="eye">{t['eye']}</div><h1>{t['h1']}</h1><p class="lead">{t['lead']}</p>
{secs}
<h2>{t['take_h']}</h2><div class="box"><ul>{''.join(f'<li>{x}</li>' for x in t['take'])}</ul><p class="note">{t['take_note']}</p></div>
<h2>{t['cite_h']}</h2><div class="cite"><code id="c">{t['cite']}</code><button type="button" id="cb">{t['copy']}</button></div>
<h2>{t['meth_h']}</h2><p class="meth">{t['meth']}</p>
<section class="cta"><h2>{t['cta_h']}</h2><a class="btn gold" href="{t['pilot']}">{t['cta2']}</a><a class="btn ghost" href="{t['home']}">{t['cta']}</a></section>
</main><footer>© ORONORTE · <a href="{t['home']}">oronorte.com</a> · <a href="/privacy.html">Privacy</a> · <a href="mailto:hello@oronorte.com">hello@oronorte.com</a></footer>
<script>document.getElementById('cb').onclick=async e=>{{try{{await navigator.clipboard.writeText(document.getElementById('c').textContent);e.target.textContent='{t['copied']}'}}catch(_){{}}}}</script>
</body></html>'''
    out = t['path'].strip('/') + '/index.html'
    open(out, 'w').write(page); print('built', out, len(page))

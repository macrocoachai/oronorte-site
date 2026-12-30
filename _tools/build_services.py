"""Build one page per service and per type of business (EN + ES), so search engines and AI assistants
(ChatGPT search, Perplexity, Gemini) can find and quote each offer on its own page.

Every fact here must match the homepage offer (_src/classic/*.html): price, setup, refund, plans.
Example questions are labeled as examples. No invented results, reviews or statistics.
Run: python3 _tools/build_services.py   (then update sitemap.xml lastmod)
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSS = re.search(r"CSS = '''(.*?)'''", open(os.path.join(HERE, 'build_stats.py')).read(), re.S).group(1)
CSS += '''
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin:34px 0 0;padding:0}
.facts div{border:1px solid var(--line2);border-radius:16px;padding:16px 18px;background:rgba(255,255,255,.02)}
.facts dt{font:600 12px Inter;letter-spacing:.22em;text-transform:uppercase;color:var(--gold)}.facts dd{margin:8px 0 0;font-size:17px;line-height:1.45}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
.qa{border-top:1px solid var(--line);padding:18px 0}.qa h3{font:700 18px/1.35 Inter;margin:0}.qa p{color:var(--soft);line-height:1.6;margin:8px 0 0}
.links{display:flex;flex-wrap:wrap;gap:10px}.links a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid var(--line2);border-radius:999px;color:var(--soft);text-decoration:none;font:600 14px Inter}
.plan{border:1px solid var(--line2);border-radius:20px;padding:24px;background:linear-gradient(180deg,rgba(233,194,90,.05),rgba(255,255,255,.015))}
.plan h3{font:800 22px Inter;letter-spacing:.06em;margin:0}.plan .p{font:800 40px/1.1 Inter;margin:12px 0 4px}.plan .p small{font:500 15px Inter;color:var(--mute)}
.plan .s{color:var(--mute);font-size:14px;margin:0 0 12px}.plan ul{margin:0;padding-left:20px;color:var(--soft);line-height:1.6}
.box p{margin:0;color:var(--soft);line-height:1.65}'''
STAR = '<svg width="20" height="20" viewBox="-50 -50 100 100" aria-hidden="true"><path d="M0 -48 L7 -7 L48 0 L7 7 L0 48 L-7 7 L-48 0 L-7 -7 Z" fill="#E9C25A"/></svg>'
BASE = 'https://oronorte.com'

# ---------- shared NORTE facts (must match the homepage NORTE card) ----------
FACTS = {
 'en': [('Price', '$197 per month, founding pilot'), ('Setup', 'One 30-minute call. No setup fee.'), ('Hours', 'Answers day and night, every day'),
        ('Languages', 'English and Spanish'), ('Contract', 'Month to month'), ('Guarantee', 'Full refund in the first 30 days')],
 'es': [('Precio', '$197 USD al mes, piloto fundador'), ('Configuración', 'Una llamada de 30 minutos. Sin costo de configuración.'), ('Horario', 'Responde de día y de noche, todos los días'),
        ('Idiomas', 'Español e inglés'), ('Contrato', 'Mes a mes'), ('Garantía', 'Reembolso completo en los primeros 30 días')],
}
HOW = {
 'en': ['Trained only on what you give it: your FAQ, prices, hours and policies.', 'Shows the source of every answer, and says “I don’t know” instead of guessing.',
        'Hands refunds, complaints and sensitive questions to you.', 'Keeps a log of every conversation you can read.'],
 'es': ['Aprende solo de lo que tú le das: tus preguntas frecuentes, precios, horarios y políticas.', 'Muestra la fuente de cada respuesta y dice “no lo sé” en vez de inventar.',
        'Te pasa a ti los reembolsos, las quejas y las preguntas delicadas.', 'Guarda un registro de cada conversación que puedes leer.'],
}

# ---------- industries ----------
IND = [
 dict(key='restaurants', en_slug='restaurants', es_slug='restaurantes',
  en=dict(name='restaurants', h1='Bilingual AI support agent for restaurants',
    lead='NORTE answers your guests in English and Spanish, day and night, from your own menu, hours and policies: opening times, reservations policy, parking, dietary options. Anything it can’t confirm goes to you.',
    qs=['Are you open on Sunday night?', '¿Tienen opciones vegetarianas?', 'Can I bring a group of 10?', '¿Cobran por descorche?', 'Do you deliver to my area?'],
    hand=['Allergy and medical questions', 'Complaints and refund requests', 'Anything not in the information you gave it']),
  es=dict(name='restaurantes', h1='Agente de soporte con IA bilingüe para restaurantes',
    lead='NORTE responde a tus clientes en español e inglés, de día y de noche, con tu propio menú, horarios y políticas: horario, reservaciones, estacionamiento, opciones de dieta. Lo que no puede confirmar te lo pasa a ti.',
    qs=['¿Abren el domingo en la noche?', 'Do you have vegetarian options?', '¿Puedo ir con un grupo de 10?', 'Is there a corkage fee?', '¿Hacen entregas a mi zona?'],
    hand=['Preguntas de alergias o de salud', 'Quejas y solicitudes de reembolso', 'Todo lo que no esté en la información que le diste'])),
 dict(key='salons', en_slug='salons', es_slug='salones-de-belleza',
  en=dict(name='salons and barbershops', h1='Bilingual AI support agent for salons and barbershops',
    lead='NORTE answers clients in English and Spanish, day and night, from your own service list, prices, hours and policies: what a service costs, how long it takes, your cancellation policy. Anything it can’t confirm goes to you.',
    qs=['How much is a balayage?', '¿Cuánto dura un corte con barba?', 'Do you take walk-ins on Saturday?', '¿Cuál es su política de cancelación?', 'Do you do kids’ haircuts?'],
    hand=['Complaints about a service and refund requests', 'Questions about skin or scalp reactions', 'Anything not in the information you gave it']),
  es=dict(name='salones de belleza y barberías', h1='Agente de soporte con IA bilingüe para salones de belleza y barberías',
    lead='NORTE responde a tus clientes en español e inglés, de día y de noche, con tu propia lista de servicios, precios, horarios y políticas: cuánto cuesta un servicio, cuánto dura, tu política de cancelación. Lo que no puede confirmar te lo pasa a ti.',
    qs=['¿Cuánto cuesta un balayage?', 'How long is a cut and beard trim?', '¿Atienden sin cita el sábado?', 'What is your cancellation policy?', '¿Cortan el cabello a niños?'],
    hand=['Quejas sobre un servicio y solicitudes de reembolso', 'Preguntas sobre reacciones en la piel o el cuero cabelludo', 'Todo lo que no esté en la información que le diste'])),
 dict(key='auto', en_slug='auto-repair', es_slug='talleres-mecanicos',
  en=dict(name='auto repair shops', h1='Bilingual AI support agent for auto repair shops',
    lead='NORTE answers customers in English and Spanish, day and night, from your own services, posted prices, hours and policies: what you work on, your hours, how drop-off works. Anything it can’t confirm, like a diagnosis, goes to you.',
    qs=['Do you work on diesel trucks?', '¿Cuánto cobran por un cambio de aceite?', 'Can I drop my car off before you open?', '¿Dan garantía en las reparaciones?', 'Are you open on Saturday?'],
    hand=['Diagnoses, repair quotes and whether a car is safe to drive', 'Complaints, warranty claims and refund requests', 'Anything not in the information you gave it']),
  es=dict(name='talleres mecánicos', h1='Agente de soporte con IA bilingüe para talleres mecánicos',
    lead='NORTE responde a tus clientes en español e inglés, de día y de noche, con tus propios servicios, precios publicados, horarios y políticas: en qué trabajas, tu horario, cómo dejar el carro. Lo que no puede confirmar, como un diagnóstico, te lo pasa a ti.',
    qs=['¿Trabajan camionetas diésel?', 'How much is an oil change?', '¿Puedo dejar el carro antes de que abran?', 'Do you offer a warranty on repairs?', '¿Abren el sábado?'],
    hand=['Diagnósticos, cotizaciones de reparación y si es seguro manejar el carro', 'Quejas, reclamos de garantía y solicitudes de reembolso', 'Todo lo que no esté en la información que le diste'])),
 dict(key='home', en_slug='home-services', es_slug='servicios-para-el-hogar',
  en=dict(name='home service businesses', h1='Bilingual AI support agent for home service businesses',
    lead='For cleaning, plumbing, HVAC, landscaping and other home services. NORTE answers customers in English and Spanish, day and night, from your own services, service area, hours and policies. Anything it can’t confirm, like a custom quote, goes to you.',
    qs=['Do you serve my zip code?', '¿Hacen limpieza profunda al mudarse?', 'Do you charge for estimates?', '¿Atienden emergencias en fin de semana?', 'Are you licensed and insured?'],
    hand=['Custom quotes and anything that needs a site visit', 'Emergencies', 'Complaints, refund requests and anything not in the information you gave it']),
  es=dict(name='negocios de servicios para el hogar', h1='Agente de soporte con IA bilingüe para servicios para el hogar',
    lead='Para limpieza, plomería, aire acondicionado, jardinería y otros servicios para el hogar. NORTE responde a tus clientes en español e inglés, de día y de noche, con tus propios servicios, zona de cobertura, horarios y políticas. Lo que no puede confirmar, como una cotización a la medida, te lo pasa a ti.',
    qs=['¿Dan servicio en mi código postal?', 'Do you do move-out deep cleaning?', '¿Cobran por la cotización?', 'Do you take weekend emergencies?', '¿Tienen licencia y seguro?'],
    hand=['Cotizaciones a la medida y todo lo que requiera una visita', 'Emergencias', 'Quejas, solicitudes de reembolso y todo lo que no esté en la información que le diste'])),
]

UI = {
 'en': dict(lang='en', home='/', hub='/bilingual-ai-support-agent/', team='/ai-agent-team/', pilot='/pilot/', demo='/support/', stats='/stats/bilingual-customer-service/',
   other='Leer en español', eye='NORTE · Bilingual AI support agent', facts_h='Quick facts', how_h='How it works', q_h='Questions it can answer', q_note='Examples. NORTE answers only from the information you give it, in the language the customer writes in.',
   hand_h='What it hands to you', fit_h='Is it worth it?', fit='If your business gets fewer than about 20 customer questions a week, NORTE is probably not worth it yet. The 1-minute check tells you honestly.',
   ind_h='Built for', ind_more='Other businesses', faq_h='Questions', cta_h='See if NORTE fits your business', cta1='Is it worth it for me? 1-minute check', cta2='Try NORTE live',
   more_h='More from ORONORTE', l_stats='Bilingual customer service statistics', l_team='AI agent team plans', l_start='Free AI-readiness check', l_hub='NORTE overview', web='/websites/', l_web='Websites for small business',
   foot='No promises. Measured results.', priv='Privacy'),
 'es': dict(lang='es', home='/es/', hub='/es/agente-de-soporte-bilingue/', team='/es/equipo-de-agentes-ia/', pilot='/pilot/?lang=es', demo='/support/', stats='/es/stats/atencion-bilingue/',
   other='Read in English', eye='NORTE · Agente de soporte con IA bilingüe', facts_h='Datos clave', how_h='Cómo funciona', q_h='Preguntas que puede responder', q_note='Ejemplos. NORTE responde solo con la información que tú le das, en el idioma en que escribe el cliente.',
   hand_h='Lo que te pasa a ti', fit_h='¿Me conviene?', fit='Si tu negocio recibe menos de unas 20 preguntas de clientes por semana, probablemente NORTE todavía no te conviene. La evaluación de 1 minuto te lo dice con honestidad.',
   ind_h='Hecho para', ind_more='Otros negocios', faq_h='Preguntas frecuentes', cta_h='Descubre si NORTE le conviene a tu negocio', cta1='¿Me conviene? Evaluación de 1 minuto', cta2='Prueba NORTE en vivo',
   more_h='Más de ORONORTE', l_stats='Estadísticas de atención bilingüe', l_team='Planes del equipo de agentes de IA', l_start='Test gratis de preparación para IA', l_hub='Resumen de NORTE', web='/es/sitios-web/', l_web='Sitios web para negocios',
   foot='Sin promesas. Resultados medibles.', priv='Privacidad'),
}


def faqs(L, name=None):
    if L == 'en':
        who = f' for {name}' if name else ''
        return [
         (f'How much does a bilingual AI support agent{who} cost with ORONORTE?', 'NORTE costs $197 per month as a founding pilot, with no setup fee, month to month, and a full refund in the first 30 days.'),
         ('What does NORTE answer from?', 'Only from what you give it: your FAQ, prices, hours and policies. It shows the source of every answer and says “I don’t know” instead of guessing.'),
         ('What happens with complaints, refunds or sensitive questions?', 'NORTE hands them to you. Every conversation is logged so you can read it.'),
         ('How long does setup take?', 'Setup starts from one 30-minute call. There is no setup fee for founding pilots.'),
         ('Is it worth it for a small business?', 'If you get fewer than about 20 customer questions a week, probably not yet. The free 1-minute check at oronorte.com/pilot tells you honestly.')]
    who = f' para {name}' if name else ''
    return [
     (f'¿Cuánto cuesta un agente de soporte con IA bilingüe{who} con ORONORTE?', 'NORTE cuesta $197 USD al mes como piloto fundador, sin costo de configuración, mes a mes y con reembolso completo en los primeros 30 días.'),
     ('¿De dónde saca NORTE sus respuestas?', 'Solo de lo que tú le das: tus preguntas frecuentes, precios, horarios y políticas. Muestra la fuente de cada respuesta y dice “no lo sé” en vez de inventar.'),
     ('¿Qué pasa con las quejas, los reembolsos o las preguntas delicadas?', 'NORTE te las pasa a ti. Cada conversación queda registrada para que la leas.'),
     ('¿Cuánto tarda la configuración?', 'Empieza con una llamada de 30 minutos. Los pilotos fundadores no pagan configuración.'),
     ('¿Le conviene a un negocio pequeño?', 'Si recibes menos de unas 20 preguntas de clientes por semana, probablemente todavía no. La evaluación gratis de 1 minuto en oronorte.com/pilot te lo dice con honestidad.')]


def page(L, path, alt, title, desc, h1, lead, body, faq, crumbs, extra_ld=None, eye=None, cta=None):
    u = UI[L]
    ld = [{"@type": "Organization", "@id": BASE + "/#org", "name": "ORONORTE", "url": BASE + "/", "email": "hello@oronorte.com"},
          {"@type": "WebPage", "url": BASE + path, "name": title, "description": desc, "inLanguage": L, "isPartOf": {"@id": BASE + "/#website"}},
          {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(crumbs)]}]
    if faq:
        ld.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld += extra_ld or []
    faq_html = (f'<h2>{u["faq_h"]}</h2>' + ''.join(f'<div class="qa"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in faq)) if faq else ''
    more = f'''<h2>{u["more_h"]}</h2><div class="links"><a href="{u['hub']}">{u['l_hub']}</a><a href="{u['team']}">{u['l_team']}</a><a href="{u['web']}">{u['l_web']}</a><a href="/start/">{u['l_start']}</a><a href="{u['stats']}">{u['l_stats']}</a></div>'''
    other_lang = 'es' if L == 'en' else 'en'
    return f'''<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{BASE}{path}">
<link rel="alternate" hreflang="{L}" href="{BASE}{path}"><link rel="alternate" hreflang="{other_lang}" href="{BASE}{alt}"><link rel="alternate" hreflang="x-default" href="{BASE}{path if L == 'en' else alt}">
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(h1)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/og-{L}.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.svg"><meta name="theme-color" content="#04050A">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body>
<header class="top"><a class="brand" href="{u['home']}">{STAR}ORONORTE</a><span class="sp"></span><a class="pill" href="{alt}" hreflang="{other_lang}">{u['other']}</a></header>
<main><div class="eye">{eye or (u['eye'] if 'team' not in path and 'equipo' not in path else 'ORONORTE')}</div><h1>{html.escape(h1)}</h1><p class="lead">{html.escape(lead)}</p>
{body}
{faq_html}
{cta or ('<section class="cta"><h2>' + u['cta_h'] + '</h2><a class="btn gold" href="' + u['pilot'] + '">' + u['cta1'] + '</a><a class="btn ghost" href="' + u['demo'] + '">' + u['cta2'] + '</a></section>')}
{more}
</main><footer>© ORONORTE · {u['foot']} · <a href="{u['home']}">oronorte.com</a> · <a href="/privacy.html">{u['priv']}</a> · <a href="mailto:hello@oronorte.com">hello@oronorte.com</a></footer>
</body></html>'''


def facts_html(L):
    return '<dl class="facts">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in FACTS[L]) + '</dl>'


def service_ld(L, path, name, audience=None):
    s = {"@type": "Service", "name": name, "serviceType": "Bilingual AI customer support agent", "provider": {"@id": BASE + "/#org"},
         "url": BASE + path, "availableLanguage": ["en", "es"], "areaServed": ["US", "Latin America"],
         "offers": {"@type": "Offer", "price": "197", "priceCurrency": "USD", "url": BASE + path,
                    "priceSpecification": {"@type": "UnitPriceSpecification", "price": "197", "priceCurrency": "USD", "unitText": "MONTH"}}}
    if audience:
        s["audience"] = {"@type": "BusinessAudience", "name": audience}
    return s


def ind_path(L, ind):
    return UI[L]['hub'] + (ind['en_slug'] if L == 'en' else ind['es_slug']) + '/'


def write(path, content):
    out = os.path.join(ROOT, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(content)
    BUILT.append(path)


BUILT = []
for L in ('en', 'es'):
    u = UI[L]; o = 'es' if L == 'en' else 'en'
    # hub
    how = '<div class="box"><ul>' + ''.join(f'<li>{x}</li>' for x in HOW[L]) + '</ul></div>'
    inds = '<div class="links">' + ''.join(f'<a href="{ind_path(L, i)}">{html.escape(i[L]["name"].capitalize())}</a>' for i in IND) + '</div>'
    if L == 'en':
        title, desc = 'Bilingual AI Support Agent for Small Business, $197/mo | ORONORTE', 'NORTE answers your customers in English and Spanish, day and night, from your own prices, hours and policies. $197/month founding pilot, no setup fee, month to month, full refund in 30 days.'
        h1, lead = 'Bilingual AI support agent for small businesses', 'NORTE answers your customers in English and Spanish, day and night, using only your own prices, hours and policies. It shows where every answer came from and hands anything sensitive to you.'
    else:
        title, desc = 'Agente de soporte con IA bilingüe para pequeños negocios, $197/mes | ORONORTE', 'NORTE responde a tus clientes en español e inglés, de día y de noche, con tus propios precios, horarios y políticas. Piloto fundador $197 USD/mes, sin configuración, mes a mes, reembolso completo en 30 días.'
        h1, lead = 'Agente de soporte con IA bilingüe para pequeños negocios', 'NORTE responde a tus clientes en español e inglés, de día y de noche, solo con tus propios precios, horarios y políticas. Muestra de dónde salió cada respuesta y te pasa a ti todo lo delicado.'
    body = facts_html(L) + f'<h2>{u["how_h"]}</h2>' + how + f'<h2>{u["ind_h"]}</h2>' + inds + f'<h2>{u["fit_h"]}</h2><div class="box"><p>{u["fit"]}</p></div>'
    crumbs = [('ORONORTE', u['home']), ('NORTE', u['hub'])]
    write(u['hub'], page(L, u['hub'], UI[o]['hub'], title, desc, h1, lead, body, faqs(L), crumbs, [service_ld(L, u['hub'], h1)]))
    # industries
    for ind in IND:
        d = ind[L]; p = ind_path(L, ind); alt = ind_path(o, ind)
        if L == 'en':
            title = f'Bilingual AI Support Agent for {d["name"].title()}, $197/mo | ORONORTE'
            desc = f'An AI support agent for {d["name"]} that answers customers in English and Spanish, day and night, from your own prices, hours and policies. $197/month founding pilot, no setup fee.'
        else:
            title = f'Agente de soporte con IA bilingüe para {d["name"]} | ORONORTE'
            desc = f'Un agente de soporte con IA para {d["name"]} que responde en español e inglés, de día y de noche, con tus propios precios, horarios y políticas. Piloto fundador $197 USD/mes, sin configuración.'
        qs = '<div class="box"><ul>' + ''.join(f'<li>“{html.escape(q)}”</li>' for q in d['qs']) + f'</ul><p class="note">{u["q_note"]}</p></div>'
        hand = '<div class="box"><ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in d['hand']) + '</ul></div>'
        others = '<div class="links">' + ''.join(f'<a href="{ind_path(L, i)}">{html.escape(i[L]["name"].capitalize())}</a>' for i in IND if i is not ind) + '</div>'
        body = (facts_html(L) + f'<h2>{u["q_h"]}</h2>' + qs + f'<div class="cols"><div><h2>{u["hand_h"]}</h2>{hand}</div><div><h2>{u["fit_h"]}</h2><div class="box"><p>{u["fit"]}</p></div></div></div>'
                + f'<h2>{u["how_h"]}</h2><div class="box"><ul>' + ''.join(f'<li>{x}</li>' for x in HOW[L]) + '</ul></div>' + f'<h2>{u["ind_more"]}</h2>' + others)
        crumbs = [('ORONORTE', u['home']), ('NORTE', u['hub']), (d['name'].capitalize(), p)]
        write(p, page(L, p, alt, title, desc, d['h1'], d['lead'], body, faqs(L, d['name']), crumbs, [service_ld(L, p, d['h1'], d['name'])]))

# ---------- AI agent team plans (must match the homepage pricing section) ----------
PLANS = [
 ('LAUNCH', '29.40', '49', {'en': 'For one business getting its first AI team.', 'es': 'Para un negocio que estrena su primer equipo de IA.'},
  {'en': ['POLARIS (CEO) + ATLAS, ORION and LYRA', '1 business', 'Command center and weekly briefing', 'English and Spanish', 'Live ledger and data export'],
   'es': ['POLARIS (CEO) + ATLAS, ORION y LYRA', '1 negocio', 'Centro de mando y reporte semanal', 'Español e inglés', 'Registro en vivo y exportación de datos']}),
 ('SYNDICATE', '89.40', '149', {'en': 'The full syndicate for a growing business.', 'es': 'El equipo completo para un negocio que crece.'},
  {'en': ['All 7 agents, including SIRIUS (leads) and NOVA (trading desk, paper first)', 'Up to 3 businesses', 'The Board and Scenario Lab', 'Compliant lead finder', '2 seats'],
   'es': ['Los 7 agentes, incluidos SIRIUS (clientes) y NOVA (mesa de trading, primero en simulación)', 'Hasta 3 negocios', 'The Board y Scenario Lab', 'Buscador de clientes que respeta las reglas', '2 usuarios']}),
 ('EMPIRE', '239.40', '399', {'en': 'For operators running several businesses.', 'es': 'Para quien opera varios negocios.'},
  {'en': ['Everything in Syndicate', 'Unlimited businesses', 'Agents that prove 3× earn their own team', '5 seats and priority onboarding', 'White-label briefings for your clients'],
   'es': ['Todo lo de Syndicate', 'Negocios ilimitados', 'Los agentes que demuestran 3× ganan su propio equipo', '5 usuarios y alta prioritaria', 'Reportes con tu marca para tus clientes']}),
]
TEAM = {
 'en': dict(title='AI Agent Team for Small Business: Plans and Founding Prices | ORONORTE', desc='Plans for an AI agent team that researches, finds clients, writes content and reports weekly, with your approval on what matters. Launch $29.40/mo, Syndicate $89.40/mo, Empire $239.40/mo founding prices.',
   h1='AI agent team for small business: plans and prices', lead='A team of AI agents that researches your market, finds clients, writes content and sends you a weekly briefing. You set the limits and approve what matters. Every action goes to a ledger you can check.',
   offer='Founding price for the first 100 paying members, locked while you stay subscribed.', mo='/mo', std='Founding price · ${s}/mo standard after the first 100',
   perf_h='PERFORMANCE', perf='$79/mo + 8% of new sales ORONORTE brings in above $500 a month, capped at $1,500 a month. Never on existing sales, trading or investments. Switch to a flat plan any time.',
   status_h='Availability', status='Founding members get early access first. Reserving is free and doesn’t hold a seat: the founding price goes to the first 100 paying members once checkout opens. Plus your own AI usage, paid directly to your provider at their price, with a daily cap you set.',
   reserve='Reserve on the homepage', disc='ORONORTE is software. It does not manage, hold or invest your money and does not guarantee any income, profit or return.'),
 'es': dict(title='Equipo de agentes de IA para pequeños negocios: planes y precios | ORONORTE', desc='Planes de un equipo de agentes de IA que investiga, busca clientes, crea contenido y te reporta cada semana, con tu aprobación en lo importante. Precios fundadores: Launch $29.40, Syndicate $89.40, Empire $239.40 USD/mes.',
   h1='Equipo de agentes de IA para pequeños negocios: planes y precios', lead='Un equipo de agentes de IA que estudia tu mercado, busca clientes, crea contenido y te manda un reporte semanal. Tú pones los límites y apruebas lo importante. Cada acción queda en un registro que puedes revisar.',
   offer='Precio fundador para los primeros 100 miembros que paguen, fijo mientras sigas suscrito.', mo='USD/mes', std='Precio fundador · ${s} USD/mes después de los primeros 100',
   perf_h='PERFORMANCE', perf='$79 USD/mes + 8% de las ventas nuevas que ORONORTE genere por encima de $500 al mes, con tope de $1,500 al mes. Nunca sobre ventas existentes, trading ni inversiones. Cambia a un plan fijo cuando quieras.',
   status_h='Disponibilidad', status='Los miembros fundadores tienen acceso anticipado primero. Reservar es gratis y no aparta un lugar: el precio fundador es para los primeros 100 miembros que paguen cuando abra el pago. Además, tu propio uso de IA se paga directo a tu proveedor a su precio, con un límite diario que tú pones.',
   reserve='Reserva en la página principal', disc='ORONORTE es software. No administra, guarda ni invierte tu dinero y no garantiza ingresos, ganancias ni rendimientos.'),
}
for L in ('en', 'es'):
    u = UI[L]; t = TEAM[L]; o = 'es' if L == 'en' else 'en'
    plans = '<div class="cols">' + ''.join(
        f'<div class="plan"><h3>{n}</h3><div class="p">${f} <small>{t["mo"]}</small></div><p class="s">{t["std"].replace('${s}', '$' + s)}</p><ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in feats[L]) + f'</ul><p class="note">{blurb[L]}</p></div>'
        for n, f, s, blurb, feats in PLANS) + '</div>'
    body = (f'<p class="lead" style="color:var(--gold2)">✦ {t["offer"]}</p>' + f'<h2>Plans</h2>'.replace('Plans', 'Planes' if L == 'es' else 'Plans') + plans
            + f'<h2>{t["perf_h"]}</h2><div class="box"><p>{t["perf"]}</p></div><h2>{t["status_h"]}</h2><div class="box"><p>{t["status"]}</p></div>'
            + f'<p style="margin-top:22px"><a class="btn gold" href="{u["home"]}#pricing">{t["reserve"]}</a></p><p class="note">{t["disc"]}</p>')
    offers = [{"@type": "Offer", "name": n, "price": f, "priceCurrency": "USD", "url": BASE + u['team'],
               "priceSpecification": {"@type": "UnitPriceSpecification", "price": f, "priceCurrency": "USD", "unitText": "MONTH"}} for n, f, s, b, x in PLANS]
    ld = [{"@type": "Service", "name": t['h1'], "serviceType": "AI agent team for small business", "provider": {"@id": BASE + "/#org"}, "url": BASE + u['team'], "offers": offers}]
    crumbs = [('ORONORTE', u['home']), (t['h1'], u['team'])]
    write(u['team'], page(L, u['team'], UI[o]['team'], t['title'], t['desc'], t['h1'], t['lead'], body, None, crumbs, ld))


# ---------- Websites (prices and contents from the web studio price list, references/price-list.md) ----------
WPACKS = [
 ('Launch', 'Inicial', 2500, {'en': ['Complete site in English and Spanish', 'Guided request form that reaches your inbox', 'SEO foundations on every page'],
                             'es': ['Sitio completo en español e inglés', 'Solicitud guiada que llega a tu correo', 'Bases de SEO en cada página']}),
 ('Global', 'Global', 4000, {'en': ['Everything in Launch', 'Four more languages', 'Walk-through and presentation'],
                            'es': ['Todo lo de Inicial', 'Cuatro idiomas más', 'Recorrido y presentación']}),
 ('Partner', 'Socio', 6500, {'en': ['Everything in Global', '12 months of improvements and reports'],
                            'es': ['Todo lo de Global', '12 meses de mejoras y reportes']}),
]
WEXTRA = {'en': [('Sister site, with any plan', '$1,500'), ('Sister site on its own', '$2,500'), ('Extra language, up to 12 pages', '$350'), ('Care plan, monthly after the first year', '$150/mo')],
          'es': [('Sitio hermano, con cualquier plan', '$1,500 USD'), ('Sitio hermano por separado', '$2,500 USD'), ('Idioma extra, hasta 12 páginas', '$350 USD'), ('Plan de cuidado, mensual después del primer año', '$150 USD/mes')]}
WT = {
 'en': dict(path='/websites/', title='Bilingual Websites for Small Business, from $2,500 | ORONORTE',
   desc='Premium websites in English and Spanish for small businesses, built to be found on Google and by AI assistants like ChatGPT. Launch $2,500, Global $4,000, Partner $6,500. Half on approval, half on launch.',
   eye='ORONORTE · Websites', h1='Bilingual websites for small businesses', lead='A premium website in English and Spanish, with a guided request form that sends new clients to your inbox, built so Google and AI assistants like ChatGPT can find, read and quote it.',
   facts=[('Price', 'From $2,500, before tax'), ('Languages', 'English and Spanish, more on request'), ('Payment', 'Half on approval, half on launch'), ('Preview', 'You see and approve the site before it goes live'), ('Built to be found', 'Text in the HTML, one page per service, sitemap and structured data'), ('After launch', 'Optional care plan, $150/mo after the first year')],
   plans_h='Plans', extras_h='Add-ons', terms='Prices in US dollars, before tax. Online stores, payment systems and custom software are quoted separately.',
   ai_h='Built for Google and for ChatGPT', ai=['All your text in the page itself, so search engines and AI assistants can read it without running scripts.', 'One page per service, with price, hours and turnaround, so assistants have facts to quote.', 'A sitemap, structured data and an llms.txt file, submitted after launch.', 'A checklist for the sites assistants cite: directories, best-of lists and detailed reviews.'],
   ai_note='We never promise a ranking. We report clicks, searches and requests every month on the Partner plan.',
   cta_h='Want a quote for your business?', cta_b='Email hello@oronorte.com', subj='Website quote',
   faq=[('How much does a website from ORONORTE cost?', 'Launch is $2,500, Global is $4,000 and Partner is $6,500 for the first year, in US dollars before tax. Half is paid on approval and half on launch.'),
        ('Is the website in English and Spanish?', 'Yes. Every plan includes English and Spanish. Global adds four more languages, and extra languages are $350 each for up to 12 pages.'),
        ('Will ChatGPT and Google be able to find my website?', 'Every site is built with its text in the HTML, one page per service, a sitemap and structured data, so search engines and AI assistants can read it. No one can promise a ranking.'),
        ('What is not included?', 'Online stores, payment systems and custom software are quoted separately.')]),
 'es': dict(path='/es/sitios-web/', title='Sitios web bilingües para negocios, desde $2,500 USD | ORONORTE',
   desc='Sitios web premium en español e inglés para pequeños negocios, hechos para aparecer en Google y en asistentes de IA como ChatGPT. Inicial $2,500, Global $4,000, Socio $6,500 USD. Mitad al aprobar, mitad al publicar.',
   eye='ORONORTE · Sitios web', h1='Sitios web bilingües para pequeños negocios', lead='Un sitio web premium en español e inglés, con una solicitud guiada que manda nuevos clientes a tu correo, hecho para que Google y asistentes de IA como ChatGPT lo encuentren, lo lean y lo citen.',
   facts=[('Precio', 'Desde $2,500 USD, antes de impuestos'), ('Idiomas', 'Español e inglés, más si los necesitas'), ('Pago', 'Mitad al aprobar, mitad al publicar'), ('Vista previa', 'Ves y apruebas el sitio antes de publicarlo'), ('Hecho para aparecer', 'Texto en el HTML, una página por servicio, mapa del sitio y datos estructurados'), ('Después de publicar', 'Plan de cuidado opcional, $150 USD/mes después del primer año')],
   plans_h='Planes', extras_h='Extras', terms='Precios en dólares estadounidenses, antes de impuestos. Tiendas en línea, sistemas de pago y software a la medida se cotizan aparte.',
   ai_h='Hecho para Google y para ChatGPT', ai=['Todo tu texto dentro de la página, para que buscadores y asistentes de IA lo lean sin ejecutar código.', 'Una página por servicio, con precio, horario y tiempo de entrega, para que los asistentes tengan datos que citar.', 'Mapa del sitio, datos estructurados y archivo llms.txt, enviados después de publicar.', 'Una lista para los sitios que citan los asistentes: directorios, listas de recomendados y reseñas detalladas.'],
   ai_note='Nunca prometemos una posición. En el plan Socio reportamos cada mes clics, búsquedas y solicitudes.',
   cta_h='¿Quieres una cotización para tu negocio?', cta_b='Escribe a hello@oronorte.com', subj='Cotización de sitio web',
   faq=[('¿Cuánto cuesta un sitio web de ORONORTE?', 'Inicial cuesta $2,500, Global $4,000 y Socio $6,500 el primer año, en dólares antes de impuestos. La mitad se paga al aprobar y la otra mitad al publicar.'),
        ('¿El sitio está en español e inglés?', 'Sí. Todos los planes incluyen español e inglés. Global agrega cuatro idiomas más, y cada idioma extra cuesta $350 USD hasta 12 páginas.'),
        ('¿ChatGPT y Google podrán encontrar mi sitio?', 'Cada sitio lleva su texto en el HTML, una página por servicio, mapa del sitio y datos estructurados, para que buscadores y asistentes de IA lo puedan leer. Nadie puede prometer una posición.'),
        ('¿Qué no está incluido?', 'Tiendas en línea, sistemas de pago y software a la medida se cotizan aparte.')]),
}
from urllib.parse import quote
for L in ('en', 'es'):
    u = UI[L]; t = WT[L]; o = 'es' if L == 'en' else 'en'
    fx = '<dl class="facts">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in t['facts']) + '</dl>'
    plans = '<div class="cols">' + ''.join(
        f'<div class="plan"><h3>{(ne if L == "en" else ns).upper()}</h3><div class="p">${pr:,} <small>{"USD" if L == "es" else ""}</small></div><ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in feats[L]) + '</ul></div>'
        for ne, ns, pr, feats in WPACKS) + '</div>'
    extras = '<div class="box"><ul>' + ''.join(f'<li>{k}: <b>{v}</b></li>' for k, v in WEXTRA[L]) + f'</ul><p class="note">{t["terms"]}</p></div>'
    ai = '<div class="box"><ul>' + ''.join(f'<li>{x}</li>' for x in t['ai']) + f'</ul><p class="note">{t["ai_note"]}</p></div>'
    body = fx + f'<h2>{t["plans_h"]}</h2>' + plans + f'<h2>{t["extras_h"]}</h2>' + extras + f'<h2>{t["ai_h"]}</h2>' + ai
    cta = f'<section class="cta"><h2>{t["cta_h"]}</h2><a class="btn gold" href="mailto:hello@oronorte.com?subject={quote(t["subj"])}">{t["cta_b"]}</a></section>'
    offers = [{"@type": "Offer", "name": ne if L == 'en' else ns, "price": str(pr), "priceCurrency": "USD", "url": BASE + t['path']} for ne, ns, pr, f in WPACKS]
    ld = [{"@type": "Service", "name": t['h1'], "serviceType": "Website design and development", "provider": {"@id": BASE + "/#org"}, "url": BASE + t['path'], "availableLanguage": ["en", "es"], "areaServed": ["US", "Latin America"], "offers": offers}]
    crumbs = [('ORONORTE', u['home']), (t['h1'], t['path'])]
    write(t['path'], page(L, t['path'], WT[o]['path'], t['title'], t['desc'], t['h1'], t['lead'], body, t['faq'], crumbs, ld, eye=t['eye'], cta=cta))

print('\n'.join(BUILT))

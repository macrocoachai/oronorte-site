"""Build the homepage (/, /es/, /pt/) = v2 opening (_src/v2/home_top.*) + the full classic page (platform/*).
Run from repo root: python3 _tools/build_home.py   (_src/classic/*.html are the editable sources for the classic sections)"""
import json, re
S = json.load(open('_src/v2/strings.json'))
CSS = open('_src/v2/home_top.css').read()
TOP = open('_src/v2/home_top.html').read()
META = {
 'en': ('/', '_src/classic/en.html', 'index.html', 'Bilingual AI Support Agent, Open 24/7 | ORONORTE',
        'NORTE answers your customers in English and Spanish, day and night, from your own prices and policies. Founding pilot $197/month, no setup fee.'),
 'es': ('/es/', '_src/classic/es.html', 'es/index.html', 'Agente de soporte con IA bilingüe, 24/7 | ORONORTE',
        'NORTE atiende a tus clientes en español e inglés, día y noche, con tus propios precios y políticas. Piloto fundador $197 USD/mes, sin configuración.'),
 'pt': ('/pt/', '_src/classic/pt.html', 'pt/index.html', 'Agente de suporte com IA bilíngue, 24/7 | ORONORTE',
        'O NORTE atende seus clientes em inglês e espanhol, dia e noite, com seus próprios preços e políticas. Piloto fundador US$197/mês, sem configuração.')}
V = 'const V=' + json.dumps(S, ensure_ascii=False) + ';'
for L, (path, src, dst, title, desc) in META.items():
    s = open(src).read()
    s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://oronorte.com{path}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="https://oronorte.com{path}">', s, count=1)
    s = re.sub(r'(hreflang="[a-z-]+" href="https://oronorte.com/(?:es/|pt/)?)platform/"', r'\1"', s)
    s = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="https://oronorte.com/og-{L}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', s, count=1)
    s = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="https://oronorte.com/og-{L}.jpg">', s, count=1)
    s = s.replace('</head>', '<link rel="preload" href="/assets/v2/gsap.min.js" as="script">\n<style>\n' + CSS + '</style>\n</head>', 1)
    # replace the classic hero with the v2 opening
    a = s.index('<header class="hero" id="top">'); b = s.index('</header>', a) + len('</header>')
    top = TOP
    for k, v in S[L].items(): top = top.replace('{{' + k + '}}', v)
    s = s[:a] + top + s[b:]
    s = s.replace("const c = $('#sky'); const sp =", "const c = $('#sky'); if (!c) return; const sp =", 1)
    s = s.replace('<script src="/hero3d.js" defer></script>', '')
    # merge v2 strings into the page's language data so EN/ES/PT switching also switches the opening
    i = s.rindex('render();\n</script>') + len('render();\n</script>')
    s = s[:i] + '\n<script>' + V + "for(const k in V)if(T[k])Object.assign(T[k],V[k]);if(lang!==document.documentElement.lang||lang!=='" + L + "')render();</script>" + s[i:]
    s = s.replace('</body>', '<script src="/assets/v2/gsap.min.js"></script><script src="/assets/v2/ScrollTrigger.min.js"></script><script src="/assets/v2/SplitText.min.js"></script>\n<script src="/assets/v2/scene.min.js"></script><script src="/assets/v2/home.js"></script>\n</body>', 1)
    assert 'id="sky"' not in s and 'class="v-hero"' in s
    open(dst, 'w').write(s); print('built', dst, len(s))

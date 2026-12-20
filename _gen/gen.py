#!/usr/bin/env python3
"""Gera uma prévia de site (página única) a partir de um config JSON.
Uso: python3 gen.py pasta/config.json  -> escreve pasta/index.html
"""
import json, sys, os, html

def esc(s):
    return html.escape(str(s), quote=True)

cfg_path = sys.argv[1]
c = json.load(open(cfg_path, encoding='utf-8'))
out_dir = os.path.dirname(cfg_path)

A = c['accent']; A2 = c.get('accent2', A); BG = c.get('bg', '#0d0a12'); BG2 = c.get('bg2', '#17111f')
TXT = c.get('text', '#f4f1f8'); MUTED = c.get('muted', '#b8aec6')
font_head = c.get('font_head', 'Montserrat'); font_extra = c.get('font_extra')
fonts = ['Montserrat:wght@400;600;800;900']
if font_head != 'Montserrat': fonts.append(font_head.replace(' ', '+') + ':wght@400;700')
if font_extra: fonts.append(font_extra.replace(' ', '+'))
font_url = 'https://fonts.googleapis.com/css2?' + '&'.join('family=' + f for f in fonts) + '&display=swap'

phone = c['whatsapp']  # 55DDNNNNNNNNN
wa = f'https://wa.me/{phone}'

marquee = ''.join(f'<span>{esc(m)}</span><span class="dot">✦</span>' for m in c['marquee']) * 2

cards = ''.join(f'''<div class="card reveal"><div class="ic">{x["icon"]}</div><h3>{esc(x["title"])}</h3><p>{esc(x["text"])}</p></div>''' for x in c['highlights'])

gallery = ''.join(f'<figure class="reveal"><img src="{esc(g["src"])}" alt="{esc(g["alt"])}" loading="lazy"><figcaption>{esc(g["alt"])}</figcaption></figure>' for g in c.get('gallery', []))

# itens (cardápio / serviços)
items_html = ''
for grp in c['items']:
    lis = ''.join(f'<li><span>{esc(i[0])}</span>' + (f'<em>{esc(i[1])}</em>' if len(i) > 1 and i[1] else '') + '</li>' for i in grp['list'])
    items_html += f'<div class="menu-col reveal"><h3>{esc(grp["title"])}</h3><ul>{lis}</ul></div>'

# simulador: grupos de opções
sim = c['simulator']
sim_html = ''
for gi, g in enumerate(sim['groups']):
    typ = 'radio' if g.get('single') else 'checkbox'
    opts = ''.join(f'<label class="chip"><input type="{typ}" name="g{gi}" value="{esc(o)}"{" checked" if (g.get("single") and k == 0) else ""}><span>{esc(o)}</span></label>' for k, o in enumerate(g['options']))
    sim_html += f'<div class="sim-group" data-label="{esc(g["label"])}"><h4>{esc(g["label"])}</h4><div class="chips">{opts}</div></div>'

steps = ''.join(f'<div class="step reveal"><b>{i+1}</b><h3>{esc(s[0])}</h3><p>{esc(s[1])}</p></div>' for i, s in enumerate(c['steps']))

info_rows = ''.join(f'<li><span class="k">{esc(k)}</span><span>{esc(v)}</span></li>' for k, v in c['info'])

hero_img = c.get('hero_img')
hero_visual = f'<div class="hero-photo"><img src="{esc(hero_img)}" alt="{esc(c["name"])}"></div>' if hero_img else ''

name_extra_css = f".script{{font-family:'{font_extra.split(':')[0].replace('+',' ')}',cursive}}" if font_extra else ''

page = f'''<!DOCTYPE html>
<html lang="{c.get('lang','pt-BR')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(c['title'])}</title>
<meta name="description" content="{esc(c['description'])}">
<meta property="og:title" content="{esc(c['title'])}">
<meta property="og:description" content="{esc(c['description'])}">
<meta property="og:image" content="{esc(c.get('og_image', c['logo']))}">
<link rel="icon" href="{esc(c['logo'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{font_url}" rel="stylesheet">
<style>
:root{{--a:{A};--a2:{A2};--bg:{BG};--bg2:{BG2};--t:{TXT};--m:{MUTED}}}
*{{box-sizing:border-box;margin:0;padding:0}}html{{scroll-behavior:smooth}}
body{{font-family:Montserrat,system-ui,sans-serif;background:var(--bg);color:var(--t);line-height:1.6;overflow-x:hidden}}
a{{color:inherit;text-decoration:none}}img{{max-width:100%;display:block}}
h1,h2,h3,.head{{font-family:'{font_head}',Montserrat,sans-serif}}
{name_extra_css}
.wrap{{width:min(1140px,92%);margin:auto}}
nav{{position:fixed;inset:0 0 auto;z-index:50;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid #ffffff12}}
nav .wrap{{display:flex;align-items:center;justify-content:space-between;height:68px}}
nav .brand{{display:flex;align-items:center;gap:10px;font-weight:900;letter-spacing:.5px}}
nav .brand img{{height:46px;width:auto;background:#fff;border-radius:12px;padding:4px 8px}}
nav .links{{display:flex;gap:26px;font-weight:600;font-size:.92rem}}nav .links a:hover{{color:var(--a)}}
.btn{{display:inline-flex;align-items:center;gap:8px;background:var(--a);color:{c.get('btn_text','#111')};font-weight:800;padding:14px 26px;border-radius:999px;box-shadow:0 0 28px color-mix(in srgb,var(--a) 55%,transparent);transition:.25s;border:0;cursor:pointer;font-family:inherit;font-size:1rem}}
.btn:hover{{transform:translateY(-2px);box-shadow:0 0 44px var(--a)}}
.btn.ghost{{background:transparent;color:var(--t);border:2px solid #ffffff30;box-shadow:none}}
header{{min-height:100vh;display:flex;align-items:center;padding:110px 0 60px;position:relative;overflow:hidden}}
header:before{{content:"";position:absolute;width:720px;height:720px;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a) 38%,transparent),transparent 65%);top:-160px;right:-200px;animation:float 9s ease-in-out infinite}}
header:after{{content:"";position:absolute;width:520px;height:520px;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a2) 30%,transparent),transparent 65%);bottom:-200px;left:-160px;animation:float 11s ease-in-out infinite reverse}}
@keyframes float{{50%{{transform:translate(30px,40px) scale(1.08)}}}}
.hero{{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center;position:relative;z-index:2}}
.tag{{display:inline-block;padding:6px 14px;border-radius:999px;border:1px solid color-mix(in srgb,var(--a) 60%,transparent);color:var(--a);font-weight:700;font-size:.82rem;letter-spacing:1px;text-transform:uppercase;margin-bottom:18px}}
.hero h1{{font-size:clamp(2.3rem,5.4vw,4.2rem);line-height:1.04;font-weight:900;margin-bottom:18px}}
.hero h1 .hl{{color:var(--a);text-shadow:0 0 30px color-mix(in srgb,var(--a) 60%,transparent)}}
.hero p.lead{{color:var(--m);font-size:1.1rem;max-width:540px;margin-bottom:30px}}
.hero .cta{{display:flex;gap:14px;flex-wrap:wrap}}
.hero-logo{{background:{c.get('logo_bg','#fff')};border-radius:28px;padding:28px;box-shadow:0 30px 80px #0008,0 0 60px color-mix(in srgb,var(--a) 35%,transparent);animation:bob 5s ease-in-out infinite}}
@keyframes bob{{50%{{transform:translateY(-14px) rotate(-1deg)}}}}
.hero-side{{display:grid;gap:18px}}
.hero-photo img{{border-radius:22px;aspect-ratio:16/10;object-fit:cover;width:100%;border:1px solid #ffffff18}}
.stats{{display:flex;gap:28px;margin-top:34px;flex-wrap:wrap}}.stats b{{display:block;font-size:1.7rem;font-weight:900;color:var(--a)}}.stats span{{color:var(--m);font-size:.85rem}}
.marquee{{background:var(--a);color:{c.get('btn_text','#111')};overflow:hidden;white-space:nowrap;padding:14px 0;font-weight:900;text-transform:uppercase;letter-spacing:1px;transform:rotate(-1.2deg);margin:10px -10px}}
.marquee div{{display:inline-block;animation:mq 28s linear infinite}}.marquee span{{margin:0 18px}}.marquee .dot{{opacity:.6}}
@keyframes mq{{to{{transform:translateX(-50%)}}}}
section{{padding:96px 0}}
.title{{text-align:center;margin-bottom:52px}}.title small{{color:var(--a);font-weight:800;letter-spacing:2px;text-transform:uppercase;font-size:.8rem}}
.title h2{{font-size:clamp(1.9rem,4vw,2.9rem);font-weight:900;line-height:1.1;margin-top:8px}}.title p{{color:var(--m);max-width:620px;margin:12px auto 0}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:22px}}
.card{{background:var(--bg2);border:1px solid #ffffff12;border-radius:22px;padding:30px;transition:.3s}}
.card:hover{{transform:translateY(-8px);border-color:var(--a);box-shadow:0 18px 50px #0007,0 0 30px color-mix(in srgb,var(--a) 30%,transparent)}}
.card .ic{{font-size:2rem;margin-bottom:12px}}.card h3{{font-size:1.15rem;margin-bottom:8px;font-weight:800}}.card p{{color:var(--m);font-size:.95rem}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}}
.gallery figure{{border-radius:20px;overflow:hidden;position:relative;background:var(--bg2)}}
.gallery img{{aspect-ratio:1;object-fit:cover;width:100%;transition:.5s}}.gallery figure:hover img{{transform:scale(1.07)}}
.gallery figcaption{{position:absolute;inset:auto 0 0;padding:14px 16px;background:linear-gradient(transparent,#000c);font-weight:700;font-size:.9rem}}
.menu{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:22px}}
.menu-col{{background:var(--bg2);border-radius:22px;padding:28px;border:1px solid #ffffff12}}
.menu-col h3{{color:var(--a);font-size:1.2rem;margin-bottom:14px;font-weight:900}}
.menu-col li{{list-style:none;display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px dashed #ffffff18}}
.menu-col li em{{font-style:normal;color:var(--a);font-weight:800;white-space:nowrap}}
.sim{{display:grid;grid-template-columns:1.2fr .8fr;gap:28px;background:var(--bg2);border-radius:28px;padding:36px;border:1px solid color-mix(in srgb,var(--a) 35%,transparent);box-shadow:0 0 60px color-mix(in srgb,var(--a) 15%,transparent)}}
.sim-group{{margin-bottom:22px}}.sim-group h4{{font-weight:800;margin-bottom:10px}}
.chips{{display:flex;flex-wrap:wrap;gap:10px}}.chip input{{display:none}}
.chip span{{display:inline-block;padding:9px 16px;border-radius:999px;border:1.5px solid #ffffff28;cursor:pointer;font-weight:600;font-size:.9rem;transition:.2s}}
.chip input:checked+span{{background:var(--a);border-color:var(--a);color:{c.get('btn_text','#111')};box-shadow:0 0 18px color-mix(in srgb,var(--a) 60%,transparent)}}
.resumo{{background:var(--bg);border-radius:20px;padding:24px;display:flex;flex-direction:column;gap:14px}}
.resumo h4{{font-weight:900;color:var(--a)}}#res{{color:var(--m);font-size:.95rem;white-space:pre-line;min-height:80px}}
.resumo input,.resumo select,.form input,.form textarea,.form select{{width:100%;padding:13px 15px;border-radius:12px;border:1px solid #ffffff22;background:#ffffff0a;color:var(--t);font-family:inherit;font-size:.95rem}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:22px}}
.step{{padding:28px;border-radius:22px;background:var(--bg2);border:1px solid #ffffff12;position:relative}}
.step b{{width:46px;height:46px;border-radius:50%;display:grid;place-items:center;background:var(--a);color:{c.get('btn_text','#111')};font-weight:900;margin-bottom:14px;box-shadow:0 0 20px var(--a)}}
.step h3{{font-weight:800;margin-bottom:6px}}.step p{{color:var(--m);font-size:.95rem}}
.contact{{display:grid;grid-template-columns:1fr 1fr;gap:28px}}
.info{{background:var(--bg2);border-radius:22px;padding:30px;border:1px solid #ffffff12}}
.info li{{list-style:none;display:grid;grid-template-columns:110px 1fr;gap:10px;padding:11px 0;border-bottom:1px solid #ffffff12}}.info .k{{color:var(--a);font-weight:800}}
.form{{display:grid;gap:12px;background:var(--bg2);border-radius:22px;padding:30px;border:1px solid #ffffff12}}
.map{{border-radius:22px;overflow:hidden;margin-top:28px;border:1px solid #ffffff18}}.map iframe{{width:100%;height:320px;border:0;display:block;filter:grayscale(.2)}}
footer{{padding:40px 0;text-align:center;color:var(--m);font-size:.85rem;border-top:1px solid #ffffff12}}
footer img{{height:56px;margin:0 auto 12px;width:auto}}
.wa{{position:fixed;right:20px;bottom:20px;z-index:60;width:62px;height:62px;border-radius:50%;background:#25d366;display:grid;place-items:center;box-shadow:0 8px 30px #25d36688;animation:pulse 2.2s infinite}}
@keyframes pulse{{0%{{box-shadow:0 0 0 0 #25d36699}}70%{{box-shadow:0 0 0 18px #25d36600}}}}
.reveal{{opacity:0;transform:translateY(34px);transition:.8s cubic-bezier(.2,.7,.2,1)}}.reveal.on{{opacity:1;transform:none}}
@media(max-width:860px){{.hero,.sim,.contact{{grid-template-columns:1fr}}nav .links{{display:none}}.hero-logo{{max-width:420px;margin:auto}}section{{padding:72px 0}}.sim{{padding:24px}}}}
</style>
</head>
<body>
<nav><div class="wrap"><a href="#" class="brand"><img src="{esc(c['logo'])}" alt="{esc(c['name'])}"></a>
<div class="links">{''.join(f'<a href="#{l[1]}">{esc(l[0])}</a>' for l in c['nav'])}</div>
<a class="btn" href="{wa}" target="_blank" rel="noopener">{esc(c.get('nav_cta','Chamar no WhatsApp'))}</a></div></nav>
<header><div class="wrap hero">
<div class="reveal"><span class="tag">{esc(c['tag'])}</span>
<h1>{c['h1']}</h1>
<p class="lead">{esc(c['lead'])}</p>
<div class="cta"><a class="btn" href="#{c.get('cta_target','monte')}">{esc(c['cta1'])}</a><a class="btn ghost" href="{wa}" target="_blank" rel="noopener">WhatsApp</a></div>
<div class="stats">{''.join(f'<div><b>{esc(s[0])}</b><span>{esc(s[1])}</span></div>' for s in c['stats'])}</div></div>
<div class="hero-side reveal"><div class="hero-logo"><img src="{esc(c['logo'])}" alt="Logo {esc(c['name'])}"></div>{hero_visual}</div>
</div></header>
<div class="marquee"><div>{marquee}</div></div>
<section id="sobre"><div class="wrap"><div class="title reveal"><small>{esc(c['about_kicker'])}</small><h2>{esc(c['about_title'])}</h2><p>{esc(c['about_text'])}</p></div><div class="cards">{cards}</div></div></section>
{f'<section id="fotos" style="padding-top:0"><div class="wrap"><div class="gallery">{gallery}</div></div></section>' if gallery else ''}
<section id="{c.get('items_id','cardapio')}" style="background:var(--bg2)"><div class="wrap"><div class="title reveal"><small>{esc(c['items_kicker'])}</small><h2>{esc(c['items_title'])}</h2><p>{esc(c.get('items_note',''))}</p></div><div class="menu">{items_html}</div></div></section>
<section id="monte"><div class="wrap"><div class="title reveal"><small>{esc(sim['kicker'])}</small><h2>{esc(sim['title'])}</h2><p>{esc(sim['text'])}</p></div>
<div class="sim reveal"><div id="simg">{sim_html}</div>
<div class="resumo"><h4>{esc(sim['summary_title'])}</h4><div id="res"></div>
<input id="nome" placeholder="{esc(c.get('t_name','Seu nome'))}">
{''.join(f'<input id="x{i}" placeholder="{esc(p)}">' for i,p in enumerate(sim.get('extra_fields',[])))}
<button class="btn" id="enviar" type="button">{esc(sim['button'])}</button></div></div></div></section>
<section id="como" style="background:var(--bg2)"><div class="wrap"><div class="title reveal"><small>{esc(c.get('t_steps_kicker','Simples assim'))}</small><h2>{esc(c.get('steps_title','Como funciona'))}</h2></div><div class="steps">{steps}</div></div></section>
<section id="contato"><div class="wrap"><div class="title reveal"><small>{esc(c.get('t_contact_kicker','Fale com a gente'))}</small><h2>{esc(c.get('contact_title','Contato e localização'))}</h2></div>
<div class="contact"><ul class="info reveal">{info_rows}</ul>
<form class="form reveal" id="form"><input id="fn" placeholder="{esc(c.get('t_name','Seu nome'))}" required><textarea id="fm" rows="4" placeholder="{esc(c.get('form_placeholder','Escreva sua mensagem'))}" required></textarea><button class="btn" type="submit">{esc(c.get('t_form_btn','Enviar pelo WhatsApp'))}</button></form></div>
<div class="map reveal"><iframe loading="lazy" src="https://www.google.com/maps?q={esc(c['map_q'])}&output=embed" title="Mapa"></iframe></div></div></section>
<footer><img src="{esc(c['logo'])}" alt=""><p>{esc(c['name'])} · {esc(c['footer_addr'])}</p></footer>
<a class="wa" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp"><svg width="32" height="32" viewBox="0 0 32 32" fill="#fff"><path d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.3.6 4.4 1.7 6.3L3 29l7.3-1.9c1.8 1 3.8 1.5 5.8 1.5 7 0 12.7-5.7 12.7-12.6C28.8 8.6 23.1 3 16 3zm0 23.2c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.3 1.1 1.2-4.2-.3-.4a10.4 10.4 0 0 1-1.6-5.5C5.2 9.8 10 5.1 16 5.1s10.7 4.7 10.7 10.5S22 26.2 16 26.2zm5.9-7.8c-.3-.2-1.9-1-2.2-1.1-.3-.1-.5-.2-.7.2l-1 1.2c-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6.3-.5v-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8s1.2 3.2 1.4 3.4c.2.2 2.4 3.6 5.7 5 2.8 1.1 3.4.9 4 .8.6-.1 1.9-.8 2.2-1.5.3-.7.3-1.4.2-1.5-.1-.1-.3-.2-.6-.4z"/></svg></a>
<script>
const WA="{phone}";
const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting){{e.target.classList.add('on');io.unobserve(e.target)}}}}),{{threshold:.12}});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
const groups=[...document.querySelectorAll('.sim-group')];
function resumo(){{return groups.map(g=>{{const v=[...g.querySelectorAll('input:checked')].map(i=>i.value);return v.length?g.dataset.label+': '+v.join(', '):''}}).filter(Boolean).join('\\n')}}
function upd(){{document.getElementById('res').textContent=resumo()||'{esc(sim.get("empty","Escolha as opções ao lado"))}'}}
document.getElementById('simg').addEventListener('change',upd);upd();
const EXTRA={json.dumps(sim.get('extra_fields',[]), ensure_ascii=False)};
document.getElementById('enviar').onclick=()=>{{const n=document.getElementById('nome').value.trim();
let t={json.dumps(sim['msg_intro'], ensure_ascii=False)}+(n?{json.dumps(c.get('t_myname',' Meu nome é '), ensure_ascii=False)}+n+'.':'')+'\\n\\n'+resumo();
EXTRA.forEach((p,i)=>{{const v=document.getElementById('x'+i).value.trim();if(v)t+='\\n'+p+': '+v}});
window.open('https://wa.me/'+WA+'?text='+encodeURIComponent(t),'_blank')}};
document.getElementById('form').onsubmit=e=>{{e.preventDefault();const t={json.dumps(c.get('t_hello','Olá! Meu nome é '), ensure_ascii=False)}+document.getElementById('fn').value+'.\\n'+document.getElementById('fm').value;window.open('https://wa.me/'+WA+'?text='+encodeURIComponent(t),'_blank')}};
</script>
</body>
</html>'''
open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', out_dir)

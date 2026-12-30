"""Monta o site da newsletter a partir de dados/edicao-NNN.json e dados/numeros-NNN.json.  python gera.py"""
import html, json, re
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).parent
SITE = "https://guilhevimu.github.io/optcg-connections/lorcana/"
MAIL, SAIR, NOME = "guilhevimu+lorcana@gmail.com", "guilhevimu+lorcana-sair@gmail.com", "Lorcana Connections"
COR = dict(amber="#f2a900", amethyst="#8246a8", emerald="#2a8f4a", ruby="#d1223b", sapphire="#1b7fc4", steel="#8a96a3")
EN = {"amber-sapphire|Detectives": "Detectives", "amber-emerald|Circle of Life": "Circle of Life", "amethyst-steel|Midrange": "Amethyst/Steel", "amber-emerald|Princess Aggro": "Princess Aggro", "emerald-steel|Midrange": "Emerald/Steel", "amber-amethyst|Midrange": "Amber/Amethyst", "amethyst-emerald|Retro Device": "Retro", "emerald-ruby|Action Retro": "Emerald/Ruby Actions", "amber-emerald|Aggro Songs": "Aggro Songs", "amber-steel|Rockstar Aggro": "Lilo & Stitch aggro", "amethyst-ruby|Midrange": "Amethyst/Ruby", "sapphire-steel|Big Ramp": "Cinderella Ramp", "emerald-sapphire|Mouse House": "Mickey & Minnie", "amber-sapphire|Control": "Amber/Sapphire Control", "amber-amethyst|Remember Merida": "Merida"}
T = dict(
    pt=dict(lang="pt-BR", ed="Edição", rec="Receber por e-mail", ant="Edições anteriores", lab="Laboratório de decks", fon="Fontes", ass="Quero receber a Lorcana Connections", cor="Quero receber as próximas edições.", cham="Receba a próxima edição", exp="O botão abre um e-mail pronto. É só enviar. Grátis, e você sai quando quiser.", sug="Tem torneio, loja ou assunto para sugerir? Escreva para o mesmo endereço.", rod="Newsletter de fã, escrita com inteligência artificial a partir das fontes indicadas em cada parte. Sem ligação com a Disney ou a Ravensburger.", sair="Sair da lista", ou="Ou escreva para", antes="semana de 13/12", dep="semana de 20/12", mov="Parcela dos decks no simulador, por semana", nota="Do ponto vazado, semana de 13 a 19/12, ao ponto cheio, 20 a 26/12. Partida única, nível Legendary ou acima, entre os decks que o simulador identifica.", con="Chance de cada deck vencer o campeão de Tampa", nco="Partida única, desde 15/11, nível Legendary ou acima. Só decks com 1.000 partidas ou mais contra ele.", gota="dos decks", nesta="Nesta edição"),
    en=dict(lang="en", ed="Issue", rec="Get it by email", ant="Past issues", lab="Deck lab (Portuguese)", fon="Sources", ass="I want to receive Lorcana Connections", cor="Please send me the next issues.", cham="Get the next issue", exp="The button opens a ready-made email. Just send it. Free, and you can leave anytime.", sug="Got an event, a store or a topic to suggest? Write to the same address.", rod="A fan newsletter written with artificial intelligence from the sources listed in each section. Not affiliated with Disney or Ravensburger.", sair="Unsubscribe", ou="Or write to", antes="week of Dec 13", dep="week of Dec 20", mov="Share of simulator decks, by week", nota="From the hollow dot, December 13 to 19, to the solid one, December 20 to 26. Single games, Legendary rank or above, among decks the simulator identifies.", con="How often each deck beats the Tampa winner", nco="Single games since November 15, Legendary rank or above. Only decks with 1,000 or more games against it.", gota="of decks", nesta="In this issue"),
)
e = lambda s: html.escape(s, quote=False)
rico = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s))
num = lambda x, l, d=1: f"{x:.{d}f}".replace(".", "," if l == "pt" else ".")
nome = lambda x, l: x["pt"] if l == "pt" else EN[x["k"]]
gota = lambda c: f'<i class="g" style="--a:{COR[c[0]]};--b:{COR[c[1]]}"></i>'


def g_mov(N, l):
    m = 14.5; R = "".join(f'<li{" class=d" if x["k"] == "amber-amethyst|Midrange" else ""}><span>{gota(x["cores"])}{e(nome(x, l))}</span><div class="tr"><i class="ln" style="left:{min(x["a"], x["b"]) / m * 100:.2f}%;width:{abs(x["b"] - x["a"]) / m * 100:.2f}%"></i><i class="p0" style="left:{x["a"] / m * 100:.2f}%"></i><i class="p1" style="left:{x["b"] / m * 100:.2f}%"></i></div><b>{num(x["b"], l)}%</b></li>' for x in N["mov"][:12])
    return f'<figure><figcaption>{T[l]["mov"]}</figcaption><ul class="mv">{R}</ul><p class="n">{T[l]["nota"]}</p></figure>'


def g_contra(N, l):
    R = "".join(f'<li{" class=d" if x["v"] >= 55 else ""}><span>{gota(x["cores"])}{e(nome(x, l))}</span><div class="tr ba"><i style="width:{x["v"]:.1f}%"></i></div><b>{num(x["v"], l, 0)}%</b></li>' for x in N["contra"])
    return f'<figure><figcaption>{T[l]["con"]}</figcaption><ul class="mv">{R}</ul><p class="n">{T[l]["nco"]}</p></figure>'


def bloco(b, N, l, base):
    k = b[0]
    if k == "p": return f"<p>{rico(b[1])}</p>"
    if k == "g": return dict(mov=g_mov, contra=g_contra)[b[1]](N, l)
    if k == "l": return f'<p><a class="bt" href="{base}{b[2]}">{e(b[1])}</a></p>'
    if k == "o": return "<ol>" + "".join(f"<li>{rico(x)}</li>" for x in b[1]) + "</ol>"
    if k == "t": return '<div class="tb"><table><thead><tr>' + "".join(f"<th>{e(x)}</th>" for x in b[1]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in b[2]) + "</tbody></table></div>"
    raise ValueError(k)


def edicao(E, N, l, base):
    X, t = E[l], T[l]; c = next(x for x in N["mov"] if x["k"] == "amber-amethyst|Midrange"); r = (c["a"] / c["b"]) ** 0.5  # área da gota proporcional à parcela
    mail = f"mailto:{MAIL}?subject={t['ass'].replace(' ', '%20')}&amp;body={t['cor'].replace(' ', '%20')}"
    S = "".join(f'<section id="{l}-{s["id"]}"><h2>{e(s["t"])}</h2>{"".join(bloco(b, N, l, base) for b in s["b"])}<p class="fo">{t["fon"]}: ' + ", ".join(f'<a href="{u}">{e(n)}</a>' for n, u in s["f"]) + "</p></section>" for s in X["secoes"])
    return f'''<div class="ed" id="{l}" lang="{t["lang"]}"{"" if l == "pt" else " hidden"}><header><div class="in cb"><div><p class="ep">{t["ed"]} {E["numero"]}, {X["periodo"]}</p><h1>{e(X["titulo"])}</h1><p class="lf">{e(X["linha"])}</p><div class="bs"><a class="bt am" href="{mail}">{t["rec"]}</a><a class="bt cl" href="{base}laboratorio/index.html">{t["lab"]}</a></div></div>
<div class="gt" role="img" aria-label="{num(c["a"], l)}% > {num(c["b"], l)}%"><div style="--r:{r:.4f}"><i></i><b>{num(c["a"], l)}%</b><span>{t["antes"]}</span></div><div style="--r:1"><i></i><b>{num(c["b"], l)}%</b><span>{t["dep"]}</span></div></div></div></header>
<main class="in"><nav class="ix" aria-label="{t["nesta"]}"><h2>{t["nesta"]}</h2><ol>{"".join(f'<li><a href="#{l}-{s["id"]}">{e(s["t"])}</a></li>' for s in X["secoes"])}</ol></nav><article>{S}</article></main>
<aside><div class="in"><h2>{t["cham"]}</h2><p>{t["exp"]}</p><div class="bs"><a class="bt am" href="{mail}">{t["rec"]}</a><a class="bt cl" href="{base}edicoes/index.html">{t["ant"]}</a></div><p class="pq">{t["ou"]} <b>{MAIL}</b>. {t["sug"]}</p></div></aside>
<footer class="in"><p>{t["rod"]}</p><p><a href="mailto:{SAIR}?subject=SAIR">{t["sair"]}</a>, <a href="{base}feed.xml">RSS</a>, <a href="https://github.com/guilhevimu/optcg-connections/tree/main/lorcana">GitHub</a></p></footer></div>'''


CSS = (AQUI / "estilo.css").read_text() if (AQUI / "estilo.css").exists() else ""
FONTE = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gabarito:wght@400;600;800;900&display=swap">'


def pagina(E, N, base, canon):
    X = E["pt"]
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(X["titulo"])} | {NOME}</title><meta name="description" content="{html.escape(X["linha"])}"><link rel="canonical" href="{canon}">
<meta property="og:site_name" content="{NOME}"><meta property="og:title" content="{html.escape(X["titulo"])}"><meta property="og:description" content="{html.escape(X["linha"])}"><meta property="og:type" content="article"><meta property="og:url" content="{canon}">
<link rel="alternate" type="application/rss+xml" title="{NOME}" href="{base}feed.xml">{FONTE}<style>{CSS}</style></head><body>
<div class="tp"><div class="in"><a class="mk" href="{base}index.html">{NOME}</a><div class="lg" role="group" aria-label="Idioma / Language"><button data-l="pt" aria-pressed="true">PT</button><button data-l="en" aria-pressed="false">EN</button></div></div></div>
{edicao(E, N, "pt", base)}{edicao(E, N, "en", base)}
<script>
{{const f=(l,g)=>{{for(const x of ['pt','en']){{document.getElementById(x).hidden=x!==l;document.querySelector('[data-l='+x+']').setAttribute('aria-pressed',x===l)}}document.documentElement.lang=l==='pt'?'pt-BR':'en';if(g)try{{localStorage.setItem('lorcana-lang',l)}}catch{{}}}};
let l=location.hash.startsWith('#en')?'en':location.hash.startsWith('#pt')?'pt':'';if(!l)try{{l=localStorage.getItem('lorcana-lang')}}catch{{}}if(l==='en'){{f(l);if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView()}}
document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{{history.replaceState(null,'',location.pathname+(b.dataset.l==='en'?'#en':''));f(b.dataset.l,1)}})}}
</script></body></html>
'''


def main():
    L = sorted((json.loads(p.read_text()) for p in (AQUI / "dados").glob("edicao-*.json")), key=lambda E: -E["numero"])
    for E in L:
        n = f"{E['numero']:03d}"; N = json.loads((AQUI / "dados" / f"numeros-{n}.json").read_text()); assert [s["id"] for s in E["pt"]["secoes"]] == [s["id"] for s in E["en"]["secoes"]]
        d = AQUI / "edicoes" / n; d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(pagina(E, N, "../../", f"{SITE}edicoes/{n}/"))
        if E is L[0]: (AQUI / "index.html").write_text(pagina(E, N, "", SITE))
    itens = "".join(f'<li><p class="ep">Edição {E["numero"]}, {E["pt"]["periodo"]}</p><h2><a href="{E["numero"]:03d}/index.html">{e(E["pt"]["titulo"])}</a></h2><p>{e(E["pt"]["linha"])}</p><p><a lang="en" href="{E["numero"]:03d}/index.html#en">{e(E["en"]["titulo"])} (English)</a></p></li>' for E in L)
    (AQUI / "edicoes" / "index.html").write_text(f'<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Edições | {NOME}</title>{FONTE}<style>{CSS}</style></head><body><div class="tp"><div class="in"><a class="mk" href="../index.html">{NOME}</a></div></div><div class="ar in"><h1>Edições</h1><ul>{itens}</ul></div></body></html>\n')
    dt = lambda E: datetime.fromisoformat(E["data"] + "T12:00:00-03:00").strftime("%a, %d %b %Y %H:%M:%S %z"); x = lambda s: html.escape(s)
    (AQUI / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{NOME}</title><link>{SITE}</link><description>O Lorcana da semana, em português e inglês.</description><language>pt-BR</language>' + "".join(f'<item><title>{x(E["pt"]["titulo"])}</title><link>{SITE}edicoes/{E["numero"]:03d}/</link><guid>{SITE}edicoes/{E["numero"]:03d}/</guid><pubDate>{dt(E)}</pubDate><description>{x(E["pt"]["linha"])}</description></item>' for E in L) + "</channel></rss>\n")
    print(len(L), "edição(ões)")


if __name__ == "__main__": main()

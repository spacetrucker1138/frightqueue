#!/usr/bin/env python3
"""Build static pages from data/*.json: index.html, games/<id>.html, submit.html, sitemap.xml, robots.txt."""
import json, html
from datetime import date, datetime, timezone
from urllib.parse import urlencode, quote
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SITE = "https://frightqueue.thejurn.com"
JURN = "https://thejurn.com/"
data = json.loads((R/"data/games.json").read_text())
games = [g for g in data["games"] if g.get("id")]  # skip entries with a blank id (would yield games/.html)
arcade = json.loads((R/"data/arcade.json").read_text())
e = lambda s: html.escape(str(s or ""), quote=True)
# AFFILIATE HOOK: set per-store affiliate params here once programs are approved (none signed up yet).
AFFILIATE = {"Steam": "", "itch.io": ""}  # e.g. "itch.io": "?ac=XXXX"

GA = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-RG06HTMTSE"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-RG06HTMTSE');
</script>
<script id="jurn-ga-events">
/* JURN GA4 events: amazon_click + generate_lead */
(function(){
  var SITE = "frightqueue";
  function ok(){ return typeof window.gtag === 'function'; }
  document.addEventListener('click', function(e){
    if (!ok() || !e.target || !e.target.closest) return;
    var a = e.target.closest('a[href]');
    if (!a) return;
    var h = a.hostname || '';
    if (!/(^|[.])amazon[.]com$|(^|[.])amzn[.]to$/i.test(h)) return;
    window.gtag('event', 'amazon_click', {
      link_url: a.href, page_location: location.href,
      item: (a.textContent || '').trim().slice(0, 100), site: SITE,
      transport_type: 'beacon'
    });
  }, true);
  document.addEventListener('submit', function(e){
    var f = e.target;
    if (!ok() || !f || !f.getAttribute) return;
    if ((f.getAttribute('action') || '').indexOf('buttondown.com') === -1) return;
    window.gtag('event', 'generate_lead', {form: 'weekly_fright', site: SITE, transport_type: 'beacon'});
  }, true);
})();
</script>
"""

PLAY_TRACKER = """<script id="fq-play-events">
/* User-initiated play links; no new trackers or attribution parameters. */
document.addEventListener('click', function(e){
  var a = e.target && e.target.closest && e.target.closest('a[data-game-title][data-placement]');
  if (!a || typeof window.gtag !== 'function') return;
  window.gtag('event', 'game_play_click', {
    game_title: a.dataset.gameTitle, link_url: a.href,
    placement: a.dataset.placement, site: 'frightqueue', transport_type: 'beacon'
  });
}, true);
</script>"""
def own_game(g): return g.get("store") == "thejurn.com" and g.get("developer") == "Spacetrucker / The JURN"

def head(title, desc, path, img=None, extra=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
{GA}<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:type" content="website">
{f'<meta property="og:image" content="{e(img)}">' if img else ''}<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🎃</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Creepster&family=Inter:wght@300;400;600;700&display=swap">
<link rel="stylesheet" href="/assets/style.css">{extra}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="/">Fright Queue</a>
<nav><a href="/#this-week">This Week</a><a href="/#queue">The Queue</a><a href="/#arcade">JURN Arcade</a><a href="/next-fest/">Next Fest</a><a href="/jams/">Jams</a><a href="/dev-planner/">Dev Planner</a><a href="/submit.html">Submit</a><a href="{JURN}ghoulbox/">Ghoul Box</a><a href="{JURN}">The JURN ↗</a></nav></div></header>"""

def foot():
    return f"""<footer><div class="wrap jurn"><a href="{JURN}" aria-label="The JURN"><img src="/assets/jurn-logo.png" alt="The JURN logo" loading="lazy" width="96" height="48"></a>
<div>Fright Queue is dug up nightly by <a href="{JURN}">The JURN</a>, horror punk from the grave in Amityville, NY.
Watch the <a href="https://www.youtube.com/@Spacetrucker138">24/7 stream</a> · play the <a href="{JURN}games.html">JURN Arcade</a> · <a href="https://discord.gg/4aWt5h52t">Discord</a>.<br>
Game names, art and trademarks belong to their owners. Data comes from public Steam and itch.io pages. As an Amazon Associate, Fright Queue earns from qualifying purchases.</div></div></footer>"""

def news():
    # Buttondown HTML embed (official format: standard <form> POST, no fetch). Newsletter: buttondown.com/frightqueue
    return """<section class="news" id="newsletter">
<div class="eyebrow">The Weekly Fright</div><h2 class="sec" style="margin-top:.3rem">Get the Queue in your inbox</h2>
<p>Free demos to play this weekend, new releases, what's coming, and one cursed JURN transmission. Weekly. No spam, unsubscribe anytime.</p>
<form action="https://buttondown.com/api/emails/embed-subscribe/frightqueue" method="post" target="popupwindow" onsubmit="window.open('https://buttondown.com/frightqueue', 'popupwindow')" class="embeddable-buttondown-form">
<label for="bd-email" class="sr-only">Email address</label><input type="email" name="email" id="bd-email" placeholder="you@crypt.com" required>
<input type="hidden" value="1" name="embed"><input type="hidden" name="tag" value="frightqueue-site">
<button class="btn" type="submit">Summon me</button></form>
<p class="meta" style="margin-top:.6rem">Powered by <a href="https://buttondown.com/refer/frightqueue" target="_blank" rel="noopener">Buttondown</a>. You'll get a confirmation email.</p></section>"""

# Amazon Associates: generic search links only (no specific products).
AMAZON_TAG = "frightqueue-20"
GEAR = [("🎧 Gaming headsets", "gaming headset"), ("🎮 Horror games for PS5", "horror game PS5"),
        ("🕹 Horror games for Nintendo Switch", "horror game Nintendo Switch"), ("💡 LED gaming room lights", "LED gaming room lights"),
        ("🎮 PC game controllers", "PC game controller"), ("🖼 Horror movie posters", "horror movie posters")]
def gear():
    from urllib.parse import quote_plus
    items = "".join(f'<a class="btn" href="https://www.amazon.com/s?k={quote_plus(q)}&amp;tag={AMAZON_TAG}" target="_blank" rel="sponsored noopener">{e(label)}</a> ' for label, q in GEAR)
    return f"""<section id="gear" class="gear"><h2 class="sec">Horror Gaming Gear</h2>
<p class="sub">Kit out your crypt. These are Amazon searches; we earn a small commission on qualifying purchases.</p>
<p class="gear-links" style="display:flex;flex-wrap:wrap;gap:.5rem">{items}</p></section>"""

def link(g): return g["link"] + AFFILIATE.get(g["store"], "")

# ---------- game pages ----------
(R/"games").mkdir(exist_ok=True)
_keep = {f"{g['id']}.html" for g in games}
for _f in (R/"games").glob("*.html"):  # drop pages for games no longer in the data
    if _f.name not in _keep: _f.unlink()
for g in games:
    desc = f'{g["title"]} by {g["developer"]}: {g["blurb"]}'[:300]
    ld = {"@context":"https://schema.org","@type":"VideoGame","name":g["title"],"author":{"@type":"Organization","name":g["developer"]},
          "gamePlatform":g["platforms"],"image":g["image"],"url":g["link"],"description":g["blurb"],"genre":g["tags"]}
    if g["release_date"][:2] in ("19","20"): ld["datePublished"]=g["release_date"]
    p = head(f'{g["title"]} | Fright Queue', desc, f'/games/{g["id"]}.html', g["image"],
             f'<script type="application/ld+json">{json.dumps(ld)}</script>')
    demo = f' <a class="btn" href="{e(g["demo_link"])}" rel="noopener">Get the demo</a>' if g.get("demo_link") else ""
    own = own_game(g)
    play = (f'<a class="btn" href="{e(link(g))}" data-game-title="{e(g["title"].removesuffix(" (Early Access)"))}" data-placement="fq_listing">Play free in your browser</a>' if own and g.get("free") else
            f'<a class="btn" href="{e(link(g))}" rel="noopener sponsored">View on {e(g["store"])}</a>')
    owned_badge = '<span class="pill">Our own game</span>' if own else ''
    p += f"""<main class="wrap"><div class="detail"><img src="{e(g["image"])}" alt="{e(g["title"])} key art" width="460" height="215">
<div><span class="pill {g["status"]}">{ {"demo":"Free demo","released":"Out now","upcoming":"Upcoming"}[g["status"]] }</span>{'<span class="pill free">Free</span>' if g["free"] else ''}{owned_badge}
<h1>{e(g["title"])}</h1><p class="meta">by {e(g["developer"])} · {e(g["release_date"])} · {e(", ".join(g["platforms"]))}{' · '+e(g["price"]) if g.get("price") else ''}</p>
<p style="margin:1rem 0">{e(g["blurb"])}</p><p>{"".join(f'<span class="pill">{e(t)}</span>' for t in g["tags"])}</p>
<p style="margin-top:1rem">{play}{demo}</p>
<p style="margin-top:1rem"><a href="/#queue">← Back to the Queue</a></p></div></div>{news()}</main>{foot()}{PLAY_TRACKER if own else ''}</body></html>"""
    (R/f"games/{g['id']}.html").write_text(p)


# ---------- Halloween banner (home only; hides itself after Nov 1, 2026 ET via JS date check) ----------
BANNER = """<div id="hween-banner" hidden style="background:linear-gradient(90deg,rgba(255,110,0,.22),rgba(191,0,255,.22));border-bottom:1px solid rgba(255,140,0,.45);text-align:center;padding:.55rem 1rem;font-size:.9rem">
🎃 <strong style="color:#ffb15c">Happy Halloween!</strong> Not sure what to play tonight? <a href="/tonight/" style="color:#fff;font-weight:700">See our Halloween night picks →</a></div>
<script>(function(){try{var d=new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
if(d<='2026-11-01'){var b=document.getElementById('hween-banner');if(b)b.hidden=false;}}catch(e){}})();</script>
"""

today_iso = date.today().isoformat()
# ---------- index ----------
arc = "".join(f"""<article class="card"><a href="{e(a.get("url") or JURN+a["path"])}" data-game-title="{e(a["title"])}" data-placement="fq_arcade"><img src="{e(a.get("image_url") or "/"+a["img"])}" alt="{e(a["title"])}" loading="lazy" width="320" height="180"></a>
<div class="b"><span class="meta">{e(a["genre"])} · free in your browser</span><h3><a href="{e(a.get("url") or JURN+a["path"])}" data-game-title="{e(a["title"])}" data-placement="fq_arcade">{e(a["title"])}</a></h3></div></article>""" for a in arcade)
noscript = "".join(f'<li><a href="/games/{g["id"]}.html">{e(g["title"])}</a> ({e(g["developer"])})</li>' for g in games)
idx = head("Fright Queue: New & Upcoming Indie Horror Games and Free Demos",
           "A living tracker of new, upcoming and free-demo indie horror games on Steam and itch.io, from The JURN.", "/")
idx += f"""{BANNER}<main class="wrap">
<section class="hero"><div class="eyebrow">Indie horror radar · updated {e(data["updated"][:10])}</div><h1>Fright Queue</h1>
<p>New and upcoming indie horror, plus free demos you can play tonight. Dug up from Steam and itch.io so you don't have to.</p>
<p style="margin-top:1.2rem"><a class="btn" href="#queue">Browse the Queue</a> <a class="btn" href="/submit.html">Submit your game</a></p>
<p style="font-size:.9rem"><strong>Games made by the Fright Queue team:</strong><br>
<a href="https://thejurn.com/games/graveyard-shift/" data-game-title="Grave Hog's Graveyard Shift" data-placement="fq_home_feature">Play Graveyard Shift</a> ·
<a href="https://thejurn.com/games/grave-hog-late-for-dieanna/" data-game-title="Grave Hog: Late for Dieanna" data-placement="fq_home_feature">Play Late for Dieanna</a> ·
<a href="https://thejurn.com/games/jurn-riot-city/" data-game-title="JURN: Riot City" data-placement="fq_home_feature">Play Riot City</a><br>
Free browser games, no download. <a href="{JURN}games.html">Browse our full arcade and videos →</a></p></section>
<section id="this-week"><h2 class="sec">This Week</h2><p class="sub">Releasing within 7 days of today, or newly out in the last 7 days.</p><div class="grid" id="week-grid"></div></section>
<section id="queue"><h2 class="sec">The Queue</h2>
<div class="filters" role="group" aria-label="Filters">
<button data-f="all" class="on">All</button><button data-f="demo">Demos</button><button data-f="released">Out now</button><button data-f="upcoming">Upcoming</button><button data-f="free">Free</button>
<select id="plat" aria-label="Platform"><option value="">All platforms</option><option>Windows</option><option>Mac</option><option>Linux</option><option>Browser</option><option>Android</option></select>
<select id="store" aria-label="Store"><option value="">All stores</option><option>Steam</option><option>itch.io</option><option value="thejurn.com">The JURN (our own games)</option></select>
<input type="search" id="q" placeholder="Search titles, devs, tags…" aria-label="Search"></div>
<p class="sub" id="count"></p><div class="grid" id="grid"></div>
<noscript><ul>{noscript}</ul></noscript></section>
{news()}
{gear()}
<section id="arcade" class="arcade"><h2 class="sec">JURN Arcade</h2><p class="sub">Our own free browser games from the Graveyard Dimension, made by <a href="{JURN}">The JURN</a>, the team behind Fright Queue. No downloads, just play.</p><div class="grid">{arc}</div>
<p style="margin-top:1rem"><a class="btn" href="{JURN}games.html">Enter the full Arcade</a></p></section>
</main>{foot()}{PLAY_TRACKER}<script src="/assets/app.js" defer></script></body></html>"""
(R/"index.html").write_text(idx)

# ---------- submit ----------
sub = head("Submit Your Indie Horror Game | Fright Queue", "Making an indie horror game or demo? Submit it to Fright Queue.", "/submit.html")
sub += """<main class="wrap prose"><h2 class="sec">Submit your game</h2>
<p>Got a horror game, demo or jam entry? Send it in. Indie and solo devs come first. Steam, itch.io, Game Jolt and browser games are all welcome.</p>
<!-- SUBMISSION METHOD: mailto (opens the visitor's mail app). To switch to GitHub Issues later, point the form at
     https://github.com/OWNER/REPO/issues/new?template=submit-game.yml (placeholder: no repo exists yet). -->
<form class="submit" id="submit-form">
<label>Game title<input name="title" required></label><label>Developer / studio<input name="developer" required></label>
<label>Store link (Steam / itch.io)<input name="link" type="url" required></label>
<label>Status<select name="status"><option>Demo</option><option>Out now</option><option>Upcoming</option></select></label>
<label>Release date<input name="date" placeholder="2026-10-31 or TBA"></label><label>Platforms<input name="platforms" placeholder="Windows, Mac, Browser…"></label>
<label>Short pitch (1–2 sentences)<textarea name="blurb" rows="3"></textarea></label>
<button class="btn" type="submit">Send submission</button></form>
<p class="meta">This opens your email app with everything filled in, addressed to contact@thejurn.com. We don't store anything on this site.</p></main>"""
sub += foot() + """<script>document.getElementById('submit-form').addEventListener('submit',ev=>{ev.preventDefault();const f=new FormData(ev.target);
let b='';for(const[k,v]of f)b+=k+': '+v+'\\n';location.href='mailto:contact@thejurn.com?subject='+encodeURIComponent('Fright Queue submission: '+f.get('title'))+'&body='+encodeURIComponent(b);});</script></body></html>"""
(R/"submit.html").write_text(sub)

# ---------- Steam Next Fest horror demo tracker (/next-fest/) ----------
# Dates from Steamworks: https://partner.steamgames.com/doc/marketing/upcoming_events  (update when Valve posts new editions)
FESTS = [("October 2026", "2026-10-19T17:00:00Z", "2026-10-26T17:00:00Z"),
         ("February 2027", "2027-02-22T18:00:00Z", "2027-03-01T18:00:00Z"),
         ("June 2027", "2027-06-14T17:00:00Z", "2027-06-21T17:00:00Z")]
_nf_path = R/"data/nextfest.json"
nf = json.loads(_nf_path.read_text()) if _nf_path.exists() else {"updated": "", "demos": []}
cards = "".join(f"""<article class="card"><a href="{e(d["link"])}" rel="noopener"><img src="{e(d["image"])}" alt="{e(d["title"])} key art" loading="lazy" width="460" height="215"></a>
<div class="b">{'<span class="pill demo">Demo available</span>' if d.get("demo_available") else ''}<span class="meta">{e(d["release_date"])}</span>
<h3><a href="{e(d["link"])}" rel="noopener">{e(d["title"])}</a></h3><p class="meta">by {e(d["developer"])}</p><p>{e(d["blurb"])}</p>
<p style="margin-top:.6rem"><a class="btn" href="{e(d["demo_link"])}" rel="noopener">Play the demo on Steam</a></p></div></article>""" for d in nf["demos"])
fest_rows = "".join(f'<li><strong>Steam Next Fest: {e(n)}</strong>: <time datetime="{a}">{a[:10]}</time> to <time datetime="{b}">{b[:10]}</time> (10 AM Pacific)</li>' for n, a, b in FESTS)
nfp = head("Steam Next Fest Horror Demo Tracker | Fright Queue",
           "Steam Next Fest dates, a countdown, and the horror demos you can play now on Steam. Updated nightly by Fright Queue.", "/next-fest/")
nfp += f"""<main class="wrap">
<section class="hero"><div class="eyebrow">Steam Next Fest · demos updated {e(nf["updated"][:10])}</div><h1>Next Fest Horror Demo Tracker</h1>
<p id="nf-status">Steam Next Fest: February 2027 runs Feb 22 to Mar 1, 2027 (10 AM Pacific).</p>
<p id="nf-count" style="font-size:1.6rem;font-weight:700;margin-top:.6rem"></p></section>
<section><h2 class="sec">Festival dates</h2><ul>{fest_rows}</ul>
<p class="meta">Source: <a href="https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/feb_2027" rel="noopener">Steamworks: Steam Next Fest February 2027</a> · <a href="https://partner.steamgames.com/doc/marketing/upcoming_events" rel="noopener">Upcoming Steam Events</a></p></section>
<section id="demos"><h2 class="sec">Horror demos to play now</h2>
<p class="sub">{len(nf["demos"])} upcoming horror games with a playable Steam demo, pulled nightly from Steam's Horror tag. Many of these are in (or headed for) Next Fest.</p>
<div class="grid">{cards}</div></section>
{news()}</main>{foot()}
<script>(function(){{var F={json.dumps(FESTS)};var s=document.getElementById('nf-status'),c=document.getElementById('nf-count');
function fmt(ms){{var d=Math.floor(ms/864e5),h=Math.floor(ms%864e5/36e5),m=Math.floor(ms%36e5/6e4);return d+'d '+h+'h '+m+'m';}}
function tick(){{var now=Date.now();for(var i=0;i<F.length;i++){{var a=Date.parse(F[i][1]),b=Date.parse(F[i][2]);
if(now<a){{s.textContent='Next up: Steam Next Fest '+F[i][0]+'. Starts in';c.textContent=fmt(a-now);return;}}
if(now<b){{s.textContent='Steam Next Fest '+F[i][0]+' is LIVE. Ends in';c.textContent=fmt(b-now);return;}}}}
s.textContent='Check Steamworks for the next Next Fest dates.';c.textContent='';}}tick();setInterval(tick,30000);}})();</script></body></html>"""
(R/"next-fest").mkdir(exist_ok=True)
(R/"next-fest/index.html").write_text(nfp)

# ---------- Horror game jam tracker (/jams/) ----------
_jm_path = R/"data/jams.json"
jm = json.loads(_jm_path.read_text()) if _jm_path.exists() else {"updated": "", "jams": []}
def _jdt(v):
    """Parse an ISO UTC timestamp from jams.json; None if missing/invalid."""
    try: return datetime.fromisoformat(str(v or "").replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError: return None
def _jcal(j):
    """Add-to-calendar buttons (.ics built client-side by /assets/jams.js; Google link built here). Hidden unless start and end are valid."""
    s, en = _jdt(j.get("start")), _jdt(j.get("end"))
    if not s or not en or en <= s: return ''
    f = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
    g = "https://calendar.google.com/calendar/render?" + urlencode({"action": "TEMPLATE", "text": j["name"] + " (horror game jam)",
        "dates": f"{f(s)}/{f(en)}", "details": f'Horror game jam on itch.io: {j["link"]}\nTracked by Fright Queue: {SITE}/jams/', "location": j["link"]}, quote_via=lambda v, safe, enc, err: quote(v, safe="/:"))
    return (f'<p class="cal"><span class="meta">Add to calendar:</span> '
            f'<a class="calbtn" href="{e(j["link"])}" data-ics data-name="{e(j["name"])}" data-start="{f(s)}" data-end="{f(en)}" data-url="{e(j["link"])}" rel="noopener" title="Download .ics file with a reminder 1 day before the jam starts">.ics</a>'
            f'<a class="calbtn" href="{e(g)}" target="_blank" rel="noopener">Google Calendar</a></p>')
def _jcard(j):
    s, en = j.get("start") or "", j.get("end") or ""
    dates = f'<time datetime="{e(s)}">{e(s[:10])}</time> to <time datetime="{e(en)}">{e(en[:10])}</time> (UTC)' if s and en else (
            f'Starts <time datetime="{e(s)}">{e(s[:10])}</time> (UTC)' if s else (f'Ends <time datetime="{e(en)}">{e(en[:10])}</time> (UTC)' if en else 'Dates not listed'))
    prize = f'<p><strong>Prize:</strong> {e(j["prize"])}</p>' if j.get("prize") else ''
    img = f'<a href="{e(j["link"])}" rel="noopener"><img src="{e(j["image"])}" alt="{e(j["name"])} jam banner" loading="lazy" width="140" height="111"></a>' if j.get("image") else ''
    return f"""<article class="card">{img}<div class="b"><span class="pill">{e(j["status"])}</span>
<h3><a href="{e(j["link"])}" rel="noopener">{e(j["name"])}</a></h3><p class="meta">Hosted by {e(j["host"])}</p>
<p>{dates}</p><p><strong>{j["joined"]:,}</strong> joined</p>{prize}
<p style="margin-top:.6rem"><a class="btn" href="{e(j["link"])}" rel="noopener">View jam on itch.io</a></p>{_jcal(j)}</div></article>"""
_live = [j for j in jm["jams"] if j["status"] == "in progress"]; _up = [j for j in jm["jams"] if j["status"] == "upcoming"]
jp = head("Horror Game Jam Tracker | Fright Queue",
          "Current and upcoming horror game jams on itch.io: dates, joined counts, prizes and links. Updated nightly by Fright Queue.", "/jams/")
jp += f"""<main class="wrap">
<section class="hero"><div class="eyebrow">itch.io game jams · updated {e(jm["updated"][:10])}</div><h1>Horror Game Jam Tracker</h1>
<p>{len(jm["jams"])} horror game jams running now or coming up on itch.io, pulled nightly from <a href="https://itch.io/jams" rel="noopener">itch.io/jams</a>. Dates are in UTC; check each jam page for the official rules.</p></section>
<section id="live"><h2 class="sec">Running now ({len(_live)})</h2><div class="grid">{"".join(map(_jcard, _live)) or "<p>No horror jams running right now.</p>"}</div></section>
<section id="upcoming"><h2 class="sec">Upcoming ({len(_up)})</h2><div class="grid">{"".join(map(_jcard, _up)) or "<p>No upcoming horror jams listed right now.</p>"}</div></section>
<section id="feature"><h2 class="sec">Feature your jam</h2><p>Hosting a horror jam? Email <a href="mailto:contact@thejurn.com?subject=Fright%20Queue%20jam%20feature">contact@thejurn.com</a> with your itch.io jam link and we'll take a look. Jams listed on itch.io with horror in the name or description show up here automatically.</p></section>
{news()}</main>{foot()}<script src="/assets/jams.js" defer></script></body></html>"""
(R/"jams").mkdir(exist_ok=True)
(R/"jams/index.html").write_text(jp)

# ---------- Steam horror sale & fest planner for developers (/dev-planner/) ----------
# Every date below is copied from Steamworks "Upcoming Steam Events" (partner.steamgames.com/doc/marketing/upcoming_events),
# checked 2026-10-26. Update when Valve posts new dates. Never add unverified dates.
from datetime import date as _d, timedelta as _td
SRC_EV = "https://partner.steamgames.com/doc/marketing/upcoming_events"
SRC_DISC = "https://partner.steamgames.com/doc/marketing/discounts"
SRC_SEAS = "https://partner.steamgames.com/doc/marketing/discounts/seasonalsales"
SRC_NF = "https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/feb_2027"
EVENTS = [  # (start, end, name, kind, horror?, note)
    ("2026-10-19", "2026-10-26", "Steam Next Fest: October 2026", "nextfest", False, "Demos for unreleased games."),
    ("2026-10-26", "2026-11-02", "Steam Scream V", "fest", True, "Horror-category and explicitly Halloween-centric games."),
    ("2026-11-16", "2026-11-23", "Auto-Battler RPG Fest", "fest", False, ""),
    ("2026-12-17", "2027-01-04", "Steam Winter Sale 2026", "seasonal", False, "Seasonal sale: exempt from the 30-day discount cooldown."),
    ("2027-01-14", "2027-01-18", "Desktop Companion Fest", "fest", False, ""),
    ("2027-01-25", "2027-02-01", "Shop Keeper Fest", "fest", False, ""),
    ("2027-02-04", "2027-02-08", "Sheep Fest", "fest", False, ""),
    ("2027-02-08", "2027-02-15", "Couch Co-Op Fest", "fest", False, ""),
    ("2027-02-22", "2027-03-01", "Steam Next Fest: February 2027", "nextfest", False, "Demos for unreleased games."),
    ("2027-03-08", "2027-03-15", "Rhythm Fest", "fest", False, ""),
    ("2027-03-18", "2027-03-25", "Steam Spring Sale 2027", "seasonal", False, "Seasonal sale: exempt from the 30-day discount cooldown."),
    ("2027-03-29", "2027-04-05", "Dinos vs. Robots Fest", "fest", False, ""),
    ("2027-04-12", "2027-04-19", "Racing Fest", "fest", False, ""),
    ("2027-04-22", "2027-04-26", "Witch Fest", "fest", True, "Witchy games, a natural fit for occult and folk horror."),
    ("2027-04-26", "2027-05-03", "Fighting Fest", "fest", False, ""),
    ("2027-05-10", "2027-05-17", "Real-Time Strategy Fest", "fest", False, ""),
    ("2027-05-31", "2027-06-03", "Mountaineering Fest", "fest", False, ""),
    ("2027-06-14", "2027-06-21", "Steam Next Fest: June 2027", "nextfest", False, "Demos for unreleased games."),
    ("2027-06-24", "2027-07-08", "Steam Summer Sale 2027", "seasonal", False, "Seasonal sale: exempt from the 30-day discount cooldown."),
]
_D = lambda s: _d.fromisoformat(s)
_fmt = lambda d: d.strftime("%b %-d, %Y")
_today = date.today()
def _row(ev):
    a, b, n, k, h, note = ev; A, B = _D(a), _D(b)
    if k == "seasonal":
        plan = (f"To join, your game must be released (and any price increase made) by <strong>{_fmt(A - _td(days=30))}</strong>. "
                "Other discounts before or after do not block it.")
    elif k == "nextfest":
        plan = 'For unreleased games with a demo. See our <a href="/next-fest/">Next Fest horror demo tracker</a>.'
    else:
        plan = (f"To be on discount here: released by <strong>{_fmt(A - _td(days=30))}</strong>, and your previous non-seasonal discount must "
                f"have ended by <strong>{_fmt(A - _td(days=30))}</strong>. A discount here blocks your next non-seasonal discount until "
                f"<strong>{_fmt(B + _td(days=30))}</strong>. You can also join at full price.")
    cls = ' class="horror"' if h else ''
    past = ' style="opacity:.55"' if B < _today else ''
    return (f'<tr{cls}{past}><td><time datetime="{a}">{_fmt(A)}</time> to <time datetime="{b}">{_fmt(B)}</time></td>'
            f'<td><strong>{e(n)}</strong>{" 🎃" if h else ""}<br><span class="meta">{e(note)}</span></td><td>{plan}</td></tr>')
_rows = "".join(_row(ev) for ev in EVENTS if _D(ev[1]) >= _today - _td(days=7))
dp = head("Steam Sale & Fest Planner for Horror Devs | Fright Queue",
          "Upcoming Steam seasonal sales, horror fests and Next Fest, with Steam's 30-day discount cooldown explained and safe launch and discount windows. Sourced from Steamworks.", "/dev-planner/",
          extra="<style>.plan{width:100%;border-collapse:collapse}.plan td,.plan th{border-bottom:1px solid #333;padding:.6rem;vertical-align:top;text-align:left}.plan tr.horror{background:rgba(255,80,0,.08)}</style>")
dp += f"""<main class="wrap">
<section class="hero"><div class="eyebrow">For developers · dates checked against Steamworks</div><h1>Steam Sale &amp; Fest Planner for Horror Devs</h1>
<p>Every upcoming Steam seasonal sale, themed fest and Next Fest Valve has announced, with the dates you need to hit so the 30-day cooldowns don't lock you out. Horror-relevant events are marked 🎃.</p></section>
<section id="rules"><h2 class="sec">The 30-day rules in plain English</h2><ul>
<li><strong>Release cooldown:</strong> no discounts for 30 days after release (Early Access and full release both count). The only exception is an optional <em>launch discount</em> (7 to 14 days, max 40%), which must be set up before release.</li>
<li><strong>Discount cooldown:</strong> a discount can't start within 30 days of the end of your previous discount. This covers Daily/Midweek/Weekend/Weeklong deals, Steam Fests, publisher sales and custom discounts.</li>
<li><strong>Seasonal sales are the exception:</strong> the Spring, Summer, Autumn and Winter sales are exempt from the discount cooldown, so you can run a discount just before or after one and still join. They are <em>not</em> exempt from the release or price-increase cooldowns.</li>
<li><strong>Price-increase cooldown:</strong> no discounts for 30 days after raising your base price in any currency.</li>
<li><strong>Fests don't require a discount:</strong> themed fests prioritise discounted games, but free, Coming Soon and demo games can take part, and you can be featured at full price.</li>
<li>Discounts run 1 to 14 days at 10% to 95% off. A 20%+ discount can trigger wishlist emails.</li></ul>
<p class="meta">Source: <a href="{SRC_DISC}" rel="noopener">Steamworks: Discounting</a>.</p></section>
<section id="calendar"><h2 class="sec">Calendar &amp; safe windows</h2>
<p class="sub">Windows are calculated from the event dates with the 30-day rules above. Events usually start and end at 10 AM Pacific; always confirm in your Steamworks dashboard.</p>
<div style="overflow-x:auto"><table class="plan"><thead><tr><th>Dates</th><th>Event</th><th>Your launch &amp; discount window</th></tr></thead><tbody>{_rows}</tbody></table></div>
<p class="meta">Autumn Sale 2027 is listed by Valve as TBD, so it is not on this calendar yet. Sources: <a href="{SRC_EV}" rel="noopener">Steamworks: Upcoming Steam Events</a> · <a href="{SRC_SEAS}" rel="noopener">Steamworks: Seasonal Sales</a> · <a href="{SRC_NF}" rel="noopener">Steamworks: Next Fest February 2027</a>.</p></section>
<section><h2 class="sec">Planning a horror launch?</h2><p>Track the horror demos in the next Next Fest on our <a href="/next-fest/">Next Fest tracker</a>, find a jam to prototype in on the <a href="/jams/">horror jam tracker</a>, or <a href="/submit.html">submit your game</a> to Fright Queue.</p></section>
{news()}</main>{foot()}</body></html>"""
(R/"dev-planner").mkdir(exist_ok=True)
(R/"dev-planner/index.html").write_text(dp)


# ---------- /tonight/: curated Halloween-night picks, generated from data/games.json (survives nightly refresh) ----------
import re as _re
def _ok(g):  # playable now: released or demo, has an id and a store link (skips blank-id entries such as an unnamed game)
    return bool(g.get("id")) and bool(g.get("link")) and g.get("status") in ("released", "demo") and bool(g.get("title"))
def _hook(g, n=150):
    b = " ".join((g.get("blurb") or "").split())
    if not b: return ", ".join(g.get("tags") or []) or ""
    m = _re.match(r"(.+?[.!?])(\s|$)", b)
    h = m.group(1) if m and len(m.group(1)) >= 12 else b
    if len(h) > n: h = h[:n].rsplit(" ", 1)[0].rstrip(",;:- ") + "…"
    return h
_ids = {g["id"]: g for g in games if _ok(g)}
_used = set()
def _pick(prefer, rule, cap):
    out = []
    for g in [ _ids[i] for i in prefer if i in _ids ] + [g for g in games if _ok(g) and rule(g)]:
        if g["id"] in _used or g in out or not (g["id"] in prefer or rule(g)): continue
        out.append(g); _used.add(g["id"])
        if len(out) >= cap: break
    return out
_has = lambda g, pat: bool(_re.search(pat, (g.get("blurb") or ""), _re.I))
TONIGHT_GROUPS = [
    ("Quick scares", "Short and small, per their own store descriptions. Good for squeezing in before the trick-or-treaters arrive.",
     _pick(["rotten-machines", "bonbon", "project-kat"], lambda g: _has(g, r"\b(short|small)\b"), 3)),
    ("Play with friends", "Co-op and party horror, so you don't have to be scared alone.",
     _pick(["phasmophobia", "escape-the-backrooms", "invokyr", "machine-party"], lambda g: _has(g, r"co-?op|multiplayer|friends"), 4)),
    ("Free tonight", "Listed as free on itch.io, and some play right in your browser.",
     _pick(["syntaxia", "nosfer-a-tooth", "fears-to-fathom-home-alone", "madison-demo", "alisa-demo"],
           lambda g: g.get("free") and g.get("status") == "released" and "Browser" in g.get("platforms", []), 5)),
    ("Demos on Steam", "Try before you buy: each of these has a demo listed on Steam.",
     _pick(["dreadout", "among-the-sleep-enhanced-edition", "psalm-2"],
           lambda g: g.get("status") == "demo" and g.get("demo_link") and g.get("release_date", "9")[:2] in ("19", "20") and g["release_date"] <= today_iso, 3)),
]
def _tcard(g):
    bits = [g.get("store"), ", ".join(g.get("platforms") or [])]
    if g.get("free"): bits.append("Free")
    elif g.get("status") == "demo" and g.get("demo_link"): bits.append("Demo available")
    elif g.get("price"): bits.append(g["price"])
    meta = " · ".join(e(b) for b in bits if b)
    demo = f' <a href="{e(g["demo_link"])}" rel="noopener">Get the demo</a>' if g.get("status") == "demo" and g.get("demo_link") else ""
    return (f'<li class="tpick"><h3><a href="{e(link(g))}" rel="noopener sponsored">{e(g["title"])}</a></h3>'
            f'<p>{e(_hook(g))}</p><p class="meta">{meta}</p>'
            f'<p><a class="btn" href="{e(link(g))}" rel="noopener sponsored">View on {e(g["store"])}</a>{demo}</p></li>')
_tn = sum(len(x[2]) for x in TONIGHT_GROUPS)
_tsecs = "".join(f'<section><h2 class="sec">{e(t)}</h2><p class="sub">{e(sub)}</p><ul class="tlist">{"".join(map(_tcard, items))}</ul></section>'
                 for t, sub, items in TONIGHT_GROUPS if items)
_hero = """<section class="hw" aria-label="Halloween featured">
<a class="hc" href="https://thejurn.com/games/graveyard-shift/"><div class="eyebrow">Free · Early access</div><h2>🪦 Grave Hog's Graveyard Shift</h2><p>Fast, chaotic horror roguelite. Fight the undead, survive until sunrise. Free to play, still being worked on.</p><span class="btn">Play it free</span></a>
<a class="hc" href="https://www.youtube.com/@Spacetrucker138/live" target="_blank" rel="noopener"><div class="eyebrow">Live 24/7</div><h2>📻 Double Future Radio</h2><p>A TV-station loop of music videos, cursed ads and skits. Put it on while you carve pumpkins.</p><span class="btn">Watch the stream</span></a>
</section>
<p class="hnote">Want to be a playtester? <a href="https://thejurn.com/playtest/">Sign up</a></p>
"""
tn = head("What to Play This Halloween Night | Fright Queue",
          f"{_tn} indie horror games you can play tonight: quick scares, co-op for friends, free games and demos, picked from the Fright Queue.", "/tonight/",
          extra="<style>.tlist{list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:1rem}.tpick{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:1rem}.tpick h3{font-size:1.05rem;color:#fff;margin-bottom:.3rem}.tpick h3 a{color:inherit;text-decoration:none}.tpick h3 a:hover{color:var(--green)}.tpick p{margin:.35rem 0}.hw{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem;margin:1.2rem 0}.hc{display:block;background:var(--card);border:1px solid var(--green);border-radius:12px;padding:1rem 1.1rem;color:inherit;text-decoration:none;min-height:44px}.hc:hover,.hc:focus-visible{border-color:#ffb15c}.hc .eyebrow{margin-bottom:.2rem}.hc h2{font-size:1.15rem;color:#fff;margin:.1rem 0 .35rem}.hc p{margin:.3rem 0;color:var(--text,#ddd)}.hc .btn{display:inline-block;margin-top:.4rem}.hnote{margin:.2rem 0 1.4rem;font-size:.95rem}.hnote a{display:inline-block;padding:.65rem .2rem;min-height:44px}@media(max-width:700px){header.top nav a{display:inline-block;padding:.5rem .4rem;min-height:40px}.wrap.jurn a:not(:has(img)),.news .meta a{display:inline-block;padding:.7rem .45rem;min-height:44px}.tpick h3 a{display:block;padding:.45rem 0;min-height:44px}.tpick .btn,.hero .btn,.news .btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px}.news input[type=email]{min-height:44px}main section p a:not(.btn){display:inline-block;padding:.7rem .3rem}}</style>")
tn += f"""<main class="wrap">
<section class="hero"><div class="eyebrow">Halloween 2026 · {_tn} picks · data updated {e(data["updated"][:10])}</div><h1>What to Play This Halloween Night</h1>
<p>Lights off, snacks on. Playable-tonight horror from the Queue: quick scares, co-op with friends, and free stuff.</p>
<p style="margin-top:1.2rem"><a class="btn" href="/#queue">Browse the full Queue</a> <a class="btn" href="/jams/">Horror game jams</a> <a class="btn" href="/dev-planner/">Dev planner</a></p></section>
{_hero}
{_tsecs}
<section><h2 class="sec">Keep the scares coming</h2><p>Making your own horror game? Check the <a href="/jams/">horror jam tracker</a> for a jam to join, and the <a href="/dev-planner/">Steam sale &amp; fest planner</a> to time your launch.</p></section>
{news()}</main>{foot()}</body></html>"""
(R/"tonight").mkdir(exist_ok=True)
(R/"tonight/index.html").write_text(tn)

# ---------- 404, sitemap, robots ----------
today = today_iso
(R/"404.html").write_text(head("Lost in the crypt | Fright Queue","Page not found","/404.html")+'<main class="wrap hero"><h1>404</h1><p>This page has been buried. <a href="/">Back to the Queue</a></p></main>'+foot()+"</body></html>")
urls = ["/", "/tonight/", "/next-fest/", "/jams/", "/dev-planner/", "/submit.html"] + [f"/games/{g['id']}.html" for g in games]
(R/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(R/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"built {len(games)} game pages")

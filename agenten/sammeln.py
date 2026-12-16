"""Sammler: holt Neues von festen Quellen und von last30days. Braucht keinen Schlüssel."""
import datetime as dt, html, json, math, os, pathlib, re, subprocess, sys, urllib.request
import xml.etree.ElementTree as ET

HIER = pathlib.Path(__file__).parent
T = json.loads((HIER / "themen.json").read_text("utf-8"))
HEUTE = dt.datetime.now(dt.timezone.utc)
stuecke, partys, status = [], [], {}


def hol(url):
    r = urllib.request.Request(url, headers={"User-Agent": "trendboard/1.0 (privates Newsboard)"})
    with urllib.request.urlopen(r, timeout=30) as a:
        return a.read(4_000_000)


def klar(s, n=500):
    s = re.sub(r"\[/?[^\]]{1,80}\]|<[^>]+>", " ", html.unescape(s or ""))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()[:n]


def dazu(bereich, art, titel, text, quelle, url, datum, **mehr):
    if titel and str(url).startswith("https://"):
        stuecke.append(dict(id=f"n{len(stuecke) + 1}", bereich=bereich, art=art, titel=klar(titel, 200),
                            text=klar(text), quelle=quelle, url=url, datum=datum, **mehr))


def versuch(name, f):
    try:
        status[name] = f"ok, {f()} Funde"
    except Exception as e:
        status[name] = f"Fehler: {type(e).__name__}: {str(e)[:150]}"


def steam(app, name):
    d = json.loads(hol(f"https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={app}&count=6&maxlength=700&feeds=steam_community_announcements"))
    n = 0
    for x in d["appnews"]["newsitems"]:
        tag = dt.datetime.fromtimestamp(x["date"], dt.timezone.utc)
        if (HEUTE - tag).days <= 30:
            dazu("Spiele", "fakt", f"{name}: {x['title']}", x["contents"], "Steam",
                 f"https://store.steampowered.com/news/app/{app}/view/{x['gid']}", tag.date().isoformat())
            n += 1
    return n


def feed(f):
    n = 0
    for e in ET.fromstring(hol(f["url"]).strip()).iter():
        if e.tag.split("}")[-1] not in ("item", "entry") or n >= 15:
            continue
        w = {}
        for k in e:
            t = k.tag.split("}")[-1]
            w.setdefault(t, k.get("href") if t == "link" and k.get("href") else (k.text or ""))
        roh = w.get("pubDate") or w.get("published") or w.get("updated") or ""
        try:
            from email.utils import parsedate_to_datetime
            tag = parsedate_to_datetime(roh) if "," in roh else dt.datetime.fromisoformat(roh.replace("Z", "+00:00"))
        except ValueError:
            continue
        if tag.tzinfo is None:
            tag = tag.replace(tzinfo=dt.timezone.utc)
        if (HEUTE - tag).days <= 7:
            dazu(f["bereich"], "fakt", w.get("title"), w.get("description") or w.get("summary") or "", f["quelle"], w.get("link", "").strip(), tag.date().isoformat())
            n += 1
    return n


def goabase():
    g = T["goabase"]
    d = json.loads(hol("https://www.goabase.net/api/party/json/?country=DE&limit=250"))
    for x in d.get("partylist") or d.get("partys") or []:
        try:
            la, lo = math.radians(float(x["geoLat"])), math.radians(float(x["geoLon"]))
            a, o = math.radians(g["lat"]), math.radians(g["lon"])
            km = 6371 * math.acos(min(1, math.sin(a) * math.sin(la) + math.cos(a) * math.cos(la) * math.cos(o - lo)))
            start = dt.datetime.fromisoformat(x["dateStart"])
        except (KeyError, ValueError, TypeError):
            continue
        url = str(x.get("urlPartyHtml") or "").replace("http://", "https://")
        if km <= g["km"] and url.startswith("https://www.goabase.net/") and "cancel" not in str(x.get("nameStatus", "")).lower():
            partys.append(dict(bereich="Goa", datum=start.date().isoformat(),
                               zeit=start.strftime("%H:%M").removesuffix(":00").lstrip("0") + " Uhr" if start.hour else "",
                               titel=klar(f"{x['nameParty']}, {x.get('nameTown', '')}", 140), quelle="Goabase", url=url))
    partys.sort(key=lambda p: p["datum"])
    return len(partys)


def github():
    """Neue Projekte der letzten 30 Tage mit den meisten Sternen."""
    seit = (HEUTE - dt.timedelta(days=30)).date().isoformat()
    d = json.loads(hol(f"https://api.github.com/search/repositories?q=created:%3E{seit}+stars:%3E300&sort=stars&order=desc&per_page=25"))
    n = 0
    for x in d["items"]:
        if x.get("description") and not x.get("fork") and not x.get("archived"):
            dazu("KI", "github", x["full_name"], x["description"], "GitHub", x["html_url"], x["created_at"][:10], punkte=x["stargazers_count"])
            n += 1
    return n


def leute(l):
    skript = os.environ.get("LAST30DAYS")
    if not skript:
        raise RuntimeError("last30days ist nicht eingerichtet")
    # Saubere Umgebung: keine Schlüssel, keine Cookies
    env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("RUNNER_TEMP", "/tmp"), "LAST30DAYS_AUTO_CAPTURE": "off"}
    a = subprocess.run([sys.executable, skript, l["thema"], "--emit=json", "--quick", "--no-browser-cookies", "--search", l["quellen"],
                        "--dedicated-subreddits", l["subreddits"]], capture_output=True, text=True, timeout=420, env=env)
    if "{" not in a.stdout:
        raise RuntimeError((a.stderr or "keine Ausgabe")[-150:])
    d = json.loads(a.stdout[a.stdout.index("{"):])
    n = 0
    for x in d["results"][:12]:
        e = x.get("engagement") or {}
        dazu(l["bereich"], "stimme", x["title"], x.get("summary"), {"reddit": "Reddit", "hackernews": "Hacker News", "polymarket": "Polymarket"}.get(x["source"], x["source"]),
             x["url"], x.get("published_at") or "", punkte=e.get("score") or e.get("points") or 0, kommentare=e.get("num_comments") or 0)
        n += 1
    s = ", ".join(f"{k}: {v}" for k, v in d.get("source_status", {}).items())
    print("  ", l["thema"], "->", s)
    if not n:
        raise RuntimeError("nichts gefunden (" + s + ")")
    return n


if __name__ == "__main__":
    for app, name in T["steam"].items():
        versuch("Steam " + name, lambda: steam(app, name))
    for f in T["feeds"]:
        versuch(f["quelle"], lambda: feed(f))
    versuch("Goabase", goabase)
    versuch("GitHub-Trends", github)
    for l in T["leute"]:
        versuch("last30days " + l["thema"], lambda: leute(l))
    pathlib.Path("eingang.json").write_text(json.dumps(dict(stuecke=stuecke, partys=partys, status=status), ensure_ascii=False, indent=1), "utf-8")
    for k, v in status.items():
        print(f"{k}: {v}")
    for x in stuecke:
        print("*", x["bereich"], "|", x["quelle"], "|", x["datum"], "|", x["titel"][:90], "|", x.get("punkte", ""))
    for x in partys:
        print("*", x["datum"], x["zeit"], x["titel"])
    if not stuecke and not partys:
        sys.exit("Keine einzige Quelle hat geantwortet.")

import hashlib, json, os, re, sys, urllib.request
from html.parser import HTMLParser

# Hier die Seiten eintragen, die der Bot beobachten soll
SEITEN = [
    "https://osd.ma/home/calendrier",
    "https://www.goethe.de/ins/ma/fr/m/spr/prf/gzsd1.cfm",
]
DATEI = "stand.json"

class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.teile, self.aus = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self.aus += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style"): self.aus -= 1
    def handle_data(self, data):
        if not self.aus: self.teile.append(data)

def fingerabdruck(url):
    anfrage = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(anfrage, timeout=30).read().decode("utf-8", "replace")
    p = Text()
    p.feed(html)
    text = re.sub(r"\s+", " ", " ".join(p.teile)).strip()
    return hashlib.sha256(text.encode()).hexdigest()

def senden(nachricht):
    url = "https://ntfy.sh/" + os.environ["NTFY_TOPIC"].strip()
    urllib.request.urlopen(url, nachricht.encode(), timeout=30)

def main():
    try:
        with open(DATEI) as f: alt = json.load(f)
    except FileNotFoundError:
        alt = {}
        senden("Der Bot läuft jetzt.")
    neu, fehler = dict(alt), False
    for url in SEITEN:
        try:
            wert = fingerabdruck(url)
            if url in alt and alt[url] != wert:
                senden(f"Die Seite hat sich geändert! Schau nach Terminen:\n{url}")
            neu[url] = wert
        except Exception as e:
            print("Fehler bei", url, e)
            fehler = True
    with open(DATEI, "w") as f: json.dump(neu, f)
    if fehler: sys.exit(1)

if __name__ == "__main__":
    main()

import math, os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
W = H = 1024; CREAM = (248, 243, 232); INK = (26, 26, 26); RED = (176, 42, 42); NAVY = (31, 58, 95); GREY = (110, 105, 95); GREEN = (36, 90, 60)
def F(p, s):
    try: return ImageFont.truetype(p, s)
    except Exception: return ImageFont.load_default()
def SB(s): return F("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", s)
def SI(s): return F("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", s)
def DB(s): return F("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
def DS(s): return F("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
def trunc(d, t, f, mw):
    if d.textlength(t, font=f) <= mw: return t
    while t and d.textlength(t + "…", font=f) > mw: t = t[:-1]
    return t + "…"
def wrap(d, t, f, mw):
    lines = []; cur = ""
    for w in t.split(" "):
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines
def chip(d, x, y, t, f, bg, fg=(255, 255, 255), pad=6):
    w = int(d.textlength(t, font=f)) + pad * 2; h = f.size + 8
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg); d.text((x + pad, y + 3), t, font=f, fill=fg); return w
HEROES = [("MIDDLE EAST", "OIL", "US DISABLES BLOCKADE RUNNER OFF IRAN", "CENTCOM says the tanker defied the oil blockade; the crew is safe and the cargo seized.", "WHY IT MATTERS: First boarding; Tehran vows a response.", "US CENTCOM", "PACIFIC ARCHER", "ship"), ("E. EUROPE", "WAR", "155 DRONES IN ONE NIGHT — 83 JET SHAHEDS", "Air defences down 110, but 27 sites hit in 9 regions; 1 killed in Zaporizhzhia.", "WHY IT MATTERS: Heaviest drone night hits energy and rail.", "Kyiv Post", "155", "drones"), ("OCEANIA", "ELECTION", "NEW ZEALAND HUNG AT 65-65", "No bloc reaches 66 — Opportunity (7) decides who governs; count at 01:00 UTC.", "WHY IT MATTERS: Labour won the vote, trails by 4 seats.", "Electoral Commission", "65-65", "hemi")]
CARDS = [("EUROPE", "EU SUMMIT", "EU summit ends with no deal", "Leaders fail on the 2028-2034 budget and a €45bn Ukraine loan after 12+ hours.", "AP", "bars", "€45BN", NAVY), ("EUROPE", "GERMAN BUDGET", "German budget passes 317-260", "A €556bn budget passes 317-260, the biggest in years, after a long night.", "Reuters", "bars", "€556BN", RED), ("EAST ASIA", "CHINA STOCKS", "China stocks jump 4.2%", "Mainland shares post their best day in two years as Shanghai closes high.", "Brief Daily", "line", "+4.2%", GREEN), ("MIDDLE EAST", "BRENT CRUDE", "Hormuz tension lifts Brent", "Tanker rates jump in the Strait of Hormuz as supply fears lift crude to $97.71.", "OpenChronicle", "wave", "$97.71", (150, 90, 20)), ("MIDDLE EAST", "ARAMCO", "Houthi strike hits Jazan", "26 Nov: one Nepali worker killed as part of the Aramco plant halts.", "Brief Daily", "flame", "JAZAN", RED), ("MIDDLE EAST", "GAZA", "Ten killed in Gaza strikes", "Israeli strikes kill 10 Palestinians on Thursday, hospital officials say.", "Brief Daily", "dots", "10 KILLED", NAVY), ("AFRICA", "EBOLA", "Ebola passes 12,000 cases", "The outbreak tops 12,000 cases with 5,904 deaths, the latest tally shows.", "Reports", "dots", "12,000", (160, 60, 20)), ("SOUTH ASIA", "MECCA PACT", "Turkiye seals Mecca pact", "Turkiye ratifies the defence pact with Pakistan and Saudi Arabia.", "Reports", "bars", "3 NATIONS", GREEN), ("EUROPE", "UK AID", "UK sends 1,000 drones to Kyiv", "Britain pledges about 1,000 drones for Ukraine in its latest aid package.", "Brief Daily", "drones", "1,000", NAVY), ("N. AMERICA", "THANKSGIVING", "Storm cuts power to ~1M", "The East Coast storm leaves nearly a million customers dark and delays flights.", "Brief Daily", "wave", "~1M DARK", (90, 90, 90)), ("N. AMERICA", "FIGURE SKATING", "Malinin sets record 114.81", "Ilia Malinin sets a world record 114.81 in the free skate.", "Brief Daily", "line", "114.81", RED), ("AFRICA", "KENYA CULT", "Cult leader guilty, 123 dead", "Mackenzie is found guilty over 123 deaths in the forest cult case.", "Reports", "dots", "123", NAVY)]
ALSO = [("EUROPE", "UK benefits cyber outage, DWP offline", "AP"), ("EUROPE", "Norse Atlantic files for bankruptcy", "Reuters"), ("EUROPE", "SAP cuts more than 10,000 jobs", "Reuters"), ("EUROPE", "Putin unveils Zircon sub Perm", "AFP"), ("EUROPE", "EU sets 17-18 Dec budget retry", "AP"), ("EUROPE", "Macron: talks will not reopen after 31 Dec", "AFP"), ("E. EUROPE", "Zaporizhzhia: 1 killed as grid is hit", "Kyiv Post"), ("MIDDLE EAST", "F1 title race heads to Qatar", "AP"), ("MIDDLE EAST", "Hormuz tanker rates jump again", "OpenChronicle"), ("N. AMERICA", "Canada upholds Bill 21", "AP"), ("N. AMERICA", "Wall St has its best week, S&P 7,297.49", "Reuters"), ("LATIN AMERICA", "Mexico protests DEA tip line", "AP"), ("LATIN AMERICA", "El Nino floods kill 34 in Ecuador and Peru", "AFP"), ("AFRICA", "First Ebola mRNA trial opens in Uganda", "Reuters"), ("WORLD", "UN names 16 hunger hotspots", "AP"), ("OCEANIA", "Mariana Trench eruption at 6.5 km", "Reuters"), ("OCEANIA", "AFLW three-peat sealed", "AP"), ("OCEANIA", "Labour wins NZ party vote 29.88%", "Electoral Commission"), ("OCEANIA", "Wong holds the 7 kingmaker seats", "Electoral Commission"), ("EAST ASIA", "Seoul fishermen in standoff", "AP"), ("EAST ASIA", "Shanghai closes at a two-year high", "Brief Daily")]
DATECHECK = [("Thu 27", "NZ final count released 01:00 UTC", 1), ("Thu 27", "China stocks close +4.2%", 1), ("Thu 27", "German budget passes 317-260", 1), ("Thu 27", "Malinin sets record 114.81", 1), ("Thu 27", "US disables blockade runner", 1), ("Wed 26", "Houthi strike hits Jazan refinery", 1), ("Wed 26", "Gaza strikes kill 10", 1), ("Wed 26", "Thanksgiving storm cuts power", 1), ("Sat 29", "NZ kingmaker decision expected", 0), ("17-18 Dec", "EU budget retry summit", 0)]
RC = {"EUROPE": NAVY, "E. EUROPE": RED, "MIDDLE EAST": (150, 90, 20), "AFRICA": (200, 110, 30), "SOUTH ASIA": (0, 120, 120), "EAST ASIA": GREEN, "OCEANIA": (110, 60, 140), "N. AMERICA": (70, 110, 160), "LATIN AMERICA": (180, 40, 110), "WORLD": (100, 100, 100)}
ORDER = ["EUROPE", "E. EUROPE", "MIDDLE EAST", "AFRICA", "SOUTH ASIA", "EAST ASIA", "OCEANIA", "N. AMERICA", "LATIN AMERICA", "WORLD"]
def hero_art(d, x, y, w, h, kind):
    if kind == "ship":
        d.rectangle([x, y, x + w, y + h], fill=(18, 42, 80)); d.rectangle([x, y + 78, x + w, y + h], fill=(12, 30, 60))
        d.rectangle([x + 90, y + 52, x + 250, y + 78], fill=(200, 200, 200)); d.rectangle([x + 150, y + 30, x + 200, y + 52], fill=(220, 220, 220)); d.rectangle([x + 170, y + 12, x + 174, y + 30], fill=(220, 220, 220))
        d.polygon([(x + 174, y + 12), (x + 196, y + 20), (x + 174, y + 26)], fill=RED)
        for wx in range(x + 20, x + w - 20, 26): d.line([wx, y + 88, wx + 12, y + 88], fill=(255, 255, 255), width=2)
    elif kind == "drones":
        d.rectangle([x, y, x + w, y + h], fill=(16, 24, 54))
        for (dx, dy) in [(40, 30), (120, 55), (200, 28), (260, 60), (90, 80)]:
            d.ellipse([x + dx - 8, y + dy - 3, x + dx + 8, y + dy + 3], fill=(230, 230, 230)); d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], fill=(255, 180, 60))
        d.ellipse([x + 230, y + 70, x + 250, y + 90], fill=(255, 120, 40)); d.ellipse([x + 60, y + 60, x + 74, y + 74], fill=(255, 120, 40))
    else:
        d.rectangle([x, y, x + w, y + h], fill=(24, 64, 44)); cx, cy = x + w // 2, y + h - 4
        for (r, n), (nr, nb, ny) in zip([(88, 52), (66, 46), (44, 32)], [(26, 24, 2), (23, 21, 2), (16, 13, 3)]):
            idx = 0
            for ci, cnt in enumerate([nr, nb, ny]):
                for _ in range(cnt):
                    a = 180 - (idx + 0.5) * (180 / n); idx += 1; px = cx + r * math.cos(math.radians(a)); py = cy - r * math.sin(math.radians(a)); d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=[RED, (70, 120, 200), (240, 200, 40)][ci])
def card_art(d, x, y, w, bg, motif, label):
    d.rectangle([x, y, x + w, y + 20], fill=bg)
    if motif == "bars":
        for i, bh in enumerate([8, 14, 10, 18, 12]): d.rectangle([x + 14 + i * 16, y + 18 - bh, x + 24 + i * 16, y + 18], fill=(255, 255, 255))
    elif motif == "line":
        d.line([(x + 14, y + 14), (x + 60, y + 8), (x + 110, y + 12), (x + 170, y + 5), (x + 230, y + 9)], fill=(255, 255, 255), width=2)
    elif motif == "dots":
        for i in range(8): d.ellipse([x + 16 + i * 26, y + 8, x + 22 + i * 26, y + 14], fill=(255, 255, 255))
    elif motif == "wave":
        for i in range(6): d.arc([x + 10 + i * 40, y + 4, x + 42 + i * 40, y + 20], 180, 360, fill=(255, 255, 255), width=2)
    elif motif == "flame":
        d.polygon([(x + 30, y + 18), (x + 22, y + 8), (x + 34, y + 12), (x + 30, y + 2), (x + 42, y + 14)], fill=(255, 180, 60))
    else:
        d.ellipse([x + 20, y + 8, x + 36, y + 14], fill=(255, 255, 255)); d.ellipse([x + 60, y + 6, x + 76, y + 12], fill=(255, 255, 255))
    cw = int(d.textlength(label, font=DB(10))) + 12; d.rounded_rectangle([x + w - cw - 6, y + 2, x + w - 6, y + 18], radius=3, fill=(20, 20, 20)); d.text((x + w - cw, y + 4), label, font=DB(10), fill=(255, 255, 255))
def header(d):
    k = "T H E   W O R L D   I N   O N E   D A Y"; d.text(((W - d.textlength(k, font=DB(14))) / 2, 8), k, font=DB(14), fill=NAVY)
    f = SB(56); t1, t2 = "Friday ", "27 November 2026"; w1 = d.textlength(t1, font=f); w2 = d.textlength(t2, font=f); x0 = (W - w1 - w2) / 2
    d.text((x0, 24), t1, font=f, fill=NAVY); d.text((x0 + w1, 24), t2, font=f, fill=RED)
    dl = "36 STORIES · 10 REGIONS · US disables a blockade runner · China stocks soar · New Zealand falls a seat short"; d.text(((W - d.textlength(dl, font=SI(16))) / 2, 88), dl, font=SI(16), fill=RED)
    d.line([16, 108, W - 16, 108], fill=RED, width=2)
    stats = [("155", "DRONES OVERNIGHT"), ("€556BN", "GERMAN BUDGET"), ("65-65", "NZ DEADLOCK"), ("+4.2%", "CHINA STOCKS"), ("$97.71", "BRENT CRUDE"), ("12,000", "EBOLA CASES")]; cw = (W - 16) // 6
    for i, (n, l) in enumerate(stats):
        cx = 8 + i * cw + cw // 2; d.text((cx - d.textlength(n, font=SB(26)) / 2, 116), n, font=SB(26), fill=RED if i % 2 == 0 else NAVY); d.text((cx - d.textlength(l, font=DB(9)) / 2, 146), l, font=DB(9), fill=INK)
        if i: d.line([8 + i * cw, 118, 8 + i * cw, 154], fill=(200, 190, 170), width=1)
    cnt = Counter([h[0] for h in HEROES] + [c[0] for c in CARDS] + [a[0] for a in ALSO]); total = sum(cnt.values()); assert total == 36, total
    chips = [(r, "%s %d" % (r, cnt[r])) for r in ORDER if cnt[r]]; widths = [int(d.textlength(t, font=DB(11))) + 12 for _, t in chips]; tw = sum(widths) + 4 * (len(chips) - 1); x = (W - tw) / 2
    for (r, t), wd in zip(chips, widths):
        d.rectangle([x, 162, x + wd, 182], fill=RC[r]); d.text((x + 6, 166), t, font=DB(11), fill=(255, 255, 255)); x += wd + 4
    utc = "THE DAY IN UTC · 01:00 NZ final count · 07:00 Shanghai close · 08:34 UK benefits outage · 11:35 Malinin record · 17:22 US ship strike · 18:00 Wall St close"
    d.rectangle([8, 188, W - 8, 212], fill=NAVY); d.text(((W - d.textlength(utc, font=DS(11))) / 2, 195), utc, font=DS(11), fill=(255, 255, 255))
def heroes(d):
    for i, (reg, tag, head, deck, why, src, label, kind) in enumerate(HEROES):
        x = 8 + i * 340; w = 328
        hero_art(d, x, 220, w, 108, kind)
        d.rectangle([x, 220, x + 26, 246], fill=RED); d.text((x + 5, 225), "0%d" % (i + 1), font=DB(13), fill=(255, 255, 255))
        cw = int(d.textlength(label, font=DB(11))) + 12; d.rounded_rectangle([x + w - cw - 6, 306, x + w - 6, 324], radius=3, fill=(20, 20, 20)); d.text((x + w - cw, 308), label, font=DB(11), fill=(255, 255, 255))
        d.text((x, 334), "%s · %s" % (reg, tag), font=DB(11), fill=RED)
        hl = wrap(d, head, SB(23), w)[:2]
        for j, ln in enumerate(hl): d.text((x, 350 + j * 26), ln, font=SB(23), fill=INK)
        dl = wrap(d, deck, DS(12), w)[:2]
        for j, ln in enumerate(dl): d.text((x, 404 + j * 14), ln, font=DS(12), fill=INK)
        d.text((x, 436), trunc(d, why, DB(10), w), font=DB(10), fill=RED); d.text((x, 450), "Source: " + src, font=DS(10), fill=GREY)
def cards(d):
    for i, (reg, tag, head, deck, src, motif, label, bg) in enumerate(CARDS):
        x = 8 + (i % 3) * 340; y0 = 470 + (i // 3) * 92
        card_art(d, x, y0, 328, bg, motif, label)
        d.text((x, y0 + 25), "%02d · %s · %s" % (i + 4, reg, tag), font=DB(11), fill=RED)
        d.text((x, y0 + 41), trunc(d, head, DB(15), 328), font=DB(15), fill=INK)
        dl = wrap(d, deck, DS(11), 328)[:2]
        for j, ln in enumerate(dl): d.text((x, y0 + 60 + j * 13), ln, font=DS(11), fill=INK)
        d.text((x, y0 + 86), "Source: " + src, font=DS(9), fill=GREY)
def bottom(d):
    d.text((8, 846), "ALSO ON FRIDAY — 21 MORE", font=SB(15), fill=INK); d.line([8, 866, 620, 866], fill=INK, width=1)
    cols = [ALSO[:11], ALSO[11:]]
    for ci, col in enumerate(cols):
        cx = 8 + ci * 312
        for j, (reg, txt, src) in enumerate(col):
            y = 874 + j * 12; rp = reg + " · "; d.text((cx, y), rp, font=DB(10), fill=RED)
            rest = trunc(d, "%s — %s" % (txt, src), DS(10), 300 - d.textlength(rp, font=DB(10))); d.text((cx + d.textlength(rp, font=DB(10)), y), rest, font=DS(10), fill=INK)
    d.rectangle([632, 846, 1016, 1004], outline=RED, width=2); d.text((644, 852), "DATE CHECK", font=SB(14), fill=RED); d.line([644, 872, 1004, 872], fill=RED, width=1)
    for j, (day, txt, done) in enumerate(DATECHECK):
        y = 880 + j * 12; mark = "✓" if done else "○"; mc = GREEN if done else RED
        d.text((644, y), day, font=DB(10), fill=NAVY); d.text((644 + d.textlength(day + "  ", font=DB(10)), y), trunc(d, txt, DS(10), 268), font=DS(10), fill=INK); d.text((996, y), mark, font=DB(10), fill=mc)
    d.text(((W - d.textlength("Sources: Reuters · AP · AFP · BBC · Kyiv Post · NZ Electoral Commission · US CENTCOM", font=DS(9))) / 2, 1012), "Sources: Reuters · AP · AFP · BBC · Kyiv Post · NZ Electoral Commission · US CENTCOM", font=DS(9), fill=GREY)
def main():
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im); header(d); heroes(d); cards(d); bottom(d)
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
if __name__ == "__main__":
    main()

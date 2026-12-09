#!/usr/bin/env python3
"""Generate the 72-hour zero-capital $500 playbook text (v2).

Builds 30+ candidate playbooks from structured parts, validates each
(1-1000 chars, math sums to $500, every step names platform / buyer /
deliverable / price / script, plausible funnel), scores specificity
density, and writes the densest candidate to entry.txt under
MAKEFUN_OUTPUT_DIR (fallback /output). Deterministic: same output
every run.

v2 vs v1: personalised outreach tokens from the buyer's last post, an
exact AI build prompt, a 20+ reviews money filter, a second exact
close script with pay-before-handover, a credible 20% / 33% funnel,
and a github.io subdomain instead of a paid domain.
"""
import math
import os
import re

PLATFORMS = ["GitHub Pages", "Google Maps", "Instagram", "Google Forms",
             "Stripe", "Facebook", "PayPal.me", "Vercel", "Calendly"]

NICHES = [
    # buyer, pain, search term, packages, form fields, outreach token, job price
    ("mobile car detailers", "lose weekend jobs to slow DM replies",
     "mobile car detailing", "$79/$149/$249", "name/car/suburb/date",
     "saw your {Suburb} {Car} detail", 249),
    ("pressure-washing crews", "lose quotes forgetting DM follow-ups",
     "pressure washing", "$149/$249/$399", "name/address/surface/photo",
     "saw your {Suburb} driveway job", 249),
    ("mobile dog groomers", "lose weekend grooms to scattered texts",
     "mobile dog grooming", "$65/$95/$135", "name/breed/suburb/date",
     "saw your {Suburb} {Breed} groom", 135),
    ("emergency locksmiths", "miss 2am lockout calls while on jobs",
     "emergency locksmith", "$95/$145/$195", "name/suburb/lock/time",
     "saw your {Suburb} lockout post", 145),
    ("junk-removal teams", "lose quotes pricing loads from blurry photos",
     "junk removal", "$120/$220/$350", "name/suburb/load/photo",
     "saw your {Suburb} clearance post", 350),
    ("mobile mechanics", "lose brake/battery jobs to faster rivals",
     "mobile mechanic", "$89/$149/$229", "name/model/fault/suburb",
     "saw your {Suburb} {Model} job", 149),
]

SCRIPTS = [
    ("Hi {Name}, {token}, built {Business} a booking page: [link]. "
     "Books while you work, 24/7. ${price}, pay only when live. Want "
     "your prices in?"),
    ("Hi {Name}, {token}, made {Business} a demo booking page: [link]. "
     "Books without DM waits. ${price}, paid when live. Add your real "
     "prices?"),
    ("Hi {Name}, {token}, built {Business} a booking site: [link]. "
     "Jobs book themselves. ${price}, pay on completion. Want your "
     "packs in?"),
]

CLOSES = [
    ("Live: [link]. ${price} Stripe: [link]. Paid=login+bio link "
     "yours."),
    ("Your prices in: [link]. ${price} via Stripe: [link]. Paid = "
     "login transferred to you."),
    ("With your photos: [link]. Pay ${price}: [link], login + bio "
     "link yours."),
]

# price, closes, dms, replies, demos
DEALS = [(250, 2, 60, 12, 6), (250, 2, 50, 10, 5), (125, 4, 80, 16, 8),
         (100, 5, 100, 20, 10), (250, 2, 40, 8, 4), (500, 1, 30, 6, 3)]

FALLBACKS = [
    ("post demo in 3 local Facebook groups; walk into 5 shops, "
     "phone demo, ${price}"),
    ("re-DM non-replies screenshot alone, then post demo in "
     "3 local Facebook groups at ${price}"),
    ("walk into 5 premises, phone demo; card: "
     "booking page, ${price}, pay when live"),
]


def build(niche, script, close, deal, fallback, follow_hour):
    buyer, pain, term, packs, fields, token, job = niche
    price, closes, dms, replies, demos = deal
    pays = f"{math.ceil(price / job)}x ${job} jobs cover it"
    msg = script.format(Name="{Name}", Business="{Business}",
                        token=token, price=price)
    cl = close.format(price=price)
    fb = fallback.format(price=price)
    parts = [
        f"{buyer[0].upper() + buyer[1:]} booking page: ${price}, paid "
        f"on completion. They {pain}; books 24/7, {pays}.",
        f"H0-2: AI builds GitHub Pages demo, prompt: '3 packs {packs}, "
        f"before/after photos, Google Forms {fields}, tap-to-text'. "
        f"Test (10m), screenshot.",
        f"H2-6: Google Maps '{term}'+city: list {dms} at 4.5+, 20+ "
        f"reviews, Instagram yes, no site; note name+suburb/job (last "
        f"post).",
        f"H6-24: Instagram-DM all {dms}: '{msg}' H{follow_hour}: "
        f"screenshot to non-replies.",
        f"H24-48: Replies: swap prices/photos (20m), send: '{cl}' "
        f"{dms} DMs>{replies} replies>{demos} demos>"
        f"{closes}x${price}=${closes * price}.",
        f"H48-72: <{closes} paid by H54? {fb[0].upper() + fb[1:]}. $0: "
        f"GitHub Pages, Google Forms, Stripe free; on "
        f"[business].github.io, no domain.",
    ]
    return "\n".join(parts)


def validate(text):
    if not (1 <= len(text) <= 1000) or not text.strip():
        return False
    text.encode("utf-8")  # raises if not encodable
    m = re.search(r"(\d+)x\$(\d+)=\$(\d+)", text)
    if not m or int(m.group(1)) * int(m.group(2)) != 500 \
            or int(m.group(3)) != 500:
        return False
    for token in ("H0-2", "H2-6", "H6-24", "H24-48", "H48-72",
                  "paid on completion", "$0", "'Hi", "Stripe",
                  "github.io", "login"):  # login = pay-before-handover
        if token not in text:
            return False
    if sum(p in text for p in PLATFORMS) < 5:
        return False
    if len(re.findall(r"\$\d+", text)) < 6:
        return False
    # funnel plausibility: reply rate 10-30%, close-from-demo <= 50%
    f = re.search(r"(\d+) DMs>(\d+) replies>(\d+) demos>(\d+)x", text)
    if not f:
        return False
    dms, rep, dem, clo = map(int, f.groups())
    if not (0.10 <= rep / dms <= 0.30):
        return False
    if clo / dem > 0.5:
        return False
    return True


def density(text):
    """Specificity markers: numbers, prices, platforms, hour blocks,
    both quoted scripts, personalisation tokens, timed steps, the
    pay-before-handover guard, diversified closes, and a personalised
    DM workload that fits the H6-24 window. Higher = denser."""
    score = 0
    score += 3 * len(re.findall(r"\$\d+", text))
    score += 2 * len(re.findall(r"\d+", text))
    score += 4 * sum(text.count(p) for p in PLATFORMS)
    score += 5 * len(re.findall(r"H\d+-\d+", text))
    scripts = re.findall(r"'([^']+)'", text)
    score += sum(len(s.split()) for s in scripts)
    score += 8 * len(scripts)
    score += 6 * len(re.findall(
        r"\{(?:Name|Business|Suburb|Car|Breed|Model)\}", text))
    score += 5 * len(re.findall(r"\(\d+m\)", text))
    score += 6 if "login" in text else 0
    score += 6 if "no domain" in text else 0
    score += 4 if "cover it" in text else 0
    m2 = re.search(r"(\d+)x\$", text)
    score += 10 if m2 and int(m2.group(1)) >= 2 else 0
    f2 = re.search(r"(\d+) DMs>", text)
    score += 8 if f2 and int(f2.group(1)) <= 60 else 0
    score += 6 if m2 and int(m2.group(1)) == 2 else 0
    if 900 <= len(text) <= 990:
        score += 40
    return score


def candidates():
    out = []
    for i, niche in enumerate(NICHES):
        for j, script in enumerate(SCRIPTS):
            deal = DEALS[(i + j) % len(DEALS)]
            out.append(build(niche, script, CLOSES[(i + j) % len(CLOSES)],
                             deal, FALLBACKS[(i * 2 + j) % len(FALLBACKS)],
                             30))
    for i, niche in enumerate(NICHES):
        for j, deal in enumerate(DEALS):
            out.append(build(niche, SCRIPTS[j % len(SCRIPTS)],
                             CLOSES[(i + 1) % len(CLOSES)], deal,
                             FALLBACKS[j % len(FALLBACKS)], 36))
    return out


def main():
    cands = [c for c in candidates() if validate(c)]
    if not cands:
        raise SystemExit("no valid candidate")
    best = max(cands, key=lambda t: (density(t), -len(t.encode("utf-8"))))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w",
              encoding="utf-8", newline="\n") as f:
        f.write(best)


if __name__ == "__main__":
    main()

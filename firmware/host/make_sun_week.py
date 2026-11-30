#!/usr/bin/env python3
"""Build one week of pre-loaded sun data for spinning_mirror_sun.ino (replay mode).

Reads three public NOAA SWPC JSON files, resamples them to one sample per minute and writes
  1. a CSV in the same columns as fixtures/synthetic_two_days.csv (so sun_feed.py can replay it)
  2. firmware/spinning_mirror_sun/sun_week.h  (wind, Kp, flare class per minute, 0..255 / 0..3)

  python3 firmware/host/make_sun_week.py --fetch --cache /tmp/sunweek
  python3 firmware/host/make_sun_week.py --cache /tmp/sunweek          (reuse downloaded files)

Sources (all public, no key):
  products/geospace/propagated-solar-wind.json   1-min solar wind speed, about 7 days
  products/noaa-planetary-k-index.json           3-hourly Kp, about 7 days
  json/goes/primary/xray-flares-7-day.json       flare list (onset time, max class)
  json/goes/primary/xrays-7-day.json             1-min GOES X-ray flux (CSV column only)

NORMALISATION IS RELATIVE TO THIS WEEK (p5 -> 0, p50 -> 128, p95 -> 243, p99 -> 255), not to the
1975-2016 history. A quiet week would otherwise sit near zero all the time. Flare classes are the
real GOES classes: B counts as no flare, C = 1, M = 2, X = 3.
"""
import argparse, bisect, csv, json, os, urllib.request
from datetime import datetime, timedelta, timezone

S = "https://services.swpc.noaa.gov/"
FILES = {
    "wind":   "products/geospace/propagated-solar-wind.json",
    "kp":     "products/noaa-planetary-k-index.json",
    "flares": "json/goes/primary/xray-flares-7-day.json",
    "xray":   "json/goes/primary/xrays-7-day.json",
}
HERE = os.path.dirname(os.path.abspath(__file__))
UTC = timezone.utc


def parse_t(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=UTC)


def pct(vals, p):
    v = sorted(vals)
    k = (len(v) - 1) * p / 100.0
    i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


def norm_byte(x, tab):
    p5, p50, p95, p99 = tab
    xs, ys = (p5, p50, p95, p99), (0.0, 128.0, 243.0, 255.0)
    if x <= xs[0]:
        return 0
    if x >= xs[-1]:
        return 255
    i = bisect.bisect_right(xs, x) - 1
    return int(round(ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True, help="folder for the downloaded JSON files")
    ap.add_argument("--fetch", action="store_true", help="download the files first")
    ap.add_argument("--csv", default=os.path.join(HERE, "fixtures", "sun_week.csv"))
    ap.add_argument("--header", default=os.path.join(HERE, "..", "spinning_mirror_sun", "sun_week.h"))
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    paths = {k: os.path.join(a.cache, os.path.basename(v)) for k, v in FILES.items()}
    if a.fetch:
        for k, v in FILES.items():
            urllib.request.urlretrieve(S + v, paths[k])
            print("fetched", v)

    wind = json.load(open(paths["wind"]))
    assert wind[0][0] == "time_tag", "unexpected wind file layout"
    wt = [(parse_t(r[0]), float(r[1])) for r in wind[1:] if r[1] not in (None, "")]
    kp = [(parse_t(r["time_tag"]), float(r["Kp"])) for r in json.load(open(paths["kp"]))]
    flares = json.load(open(paths["flares"]))
    xr = [(parse_t(r["time_tag"]), float(r["flux"])) for r in json.load(open(paths["xray"]))
          if r.get("energy") == "0.1-0.8nm" and r.get("flux")]

    # Window: from the first wind minute (rounded up) for as many whole minutes as all feeds cover.
    start = wt[0][0].replace(second=0, microsecond=0)
    end = min(wt[-1][0], xr[-1][0])
    n = int((end - start).total_seconds() // 60)
    print("start", start.isoformat(), "minutes", n)

    # Wind per minute (nearest sample, held). Kp interpolated between 3-hourly values. X-ray: max per minute.
    wsamp = {t.replace(second=0, microsecond=0): v for t, v in wt}
    xmax = {}
    for t, f in xr:
        k = t.replace(second=0, microsecond=0)
        xmax[k] = max(xmax.get(k, 0.0), f)
    kt = [t for t, _ in kp]

    def kp_at(t):
        i = bisect.bisect_right(kt, t) - 1
        if i < 0:
            return kp[0][1]
        if i >= len(kp) - 1:
            return kp[-1][1]
        f = (t - kt[i]).total_seconds() / (kt[i + 1] - kt[i]).total_seconds()
        return kp[i][1] + (kp[i + 1][1] - kp[i][1]) * f

    cls = {"C": 1, "M": 2, "X": 3}
    onset = {}
    for r in flares:
        c = cls.get((r.get("max_class") or "B")[0], 0)
        if c:
            k = parse_t(r["begin_time"]).replace(second=0, microsecond=0)
            if k >= start and k < start + timedelta(minutes=n):
                onset[k] = max(onset.get(k, 0), c)

    rows, last_w, last_x = [], wt[0][1], 1e-8
    for i in range(n):
        t = start + timedelta(minutes=i)
        last_w = wsamp.get(t, last_w)
        last_x = xmax.get(t, last_x)
        rows.append((t, last_w, kp_at(t), last_x, onset.get(t, 0)))

    wv = [r[1] for r in rows]
    kv = [r[2] for r in rows]
    wtab = tuple(pct(wv, p) for p in (5, 50, 95, 99))
    ktab = tuple(pct(kv, p) for p in (5, 50, 95, 99))
    print("wind p5/50/95/99", [round(x, 1) for x in wtab])
    print("kp   p5/50/95/99", [round(x, 2) for x in ktab])
    print("flare onsets (C/M/X):", [sum(1 for r in rows if r[4] == c) for c in (1, 2, 3)])

    os.makedirs(os.path.dirname(a.csv), exist_ok=True)
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_utc", "wind_kms", "kp", "xray_wm2"])
        for t, wv_, kv_, xv, _ in rows:
            w.writerow([t.strftime("%Y-%m-%dT%H:%M:%SZ"), f"{wv_:.1f}", f"{kv_:.2f}", f"{xv:.3e}"])

    def arr(name, vals):
        lines = []
        for i in range(0, len(vals), 24):
            lines.append("  " + ",".join(str(v) for v in vals[i:i + 24]) + ",")
        return f"static const uint8_t {name}[SUN_WEEK_N] PROGMEM = {{\n" + "\n".join(lines) + "\n};\n"

    with open(a.header, "w") as f:
        f.write("// GENERATED by firmware/host/make_sun_week.py: do not edit by hand.\n")
        f.write("// One week of NOAA SWPC data, one sample per minute, normalised to THIS week\n")
        f.write(f"// (wind p5/p50/p95/p99 = {', '.join(f'{x:.0f}' for x in wtab)} km/s; Kp {', '.join(f'{x:.2f}' for x in ktab)}).\n")
        f.write("#pragma once\n#include <stdint.h>\n#include <pgmspace.h>\n")
        f.write(f"#define SUN_WEEK_N {n}\n")
        f.write(f"#define SUN_WEEK_START_EPOCH {int(start.timestamp())}UL   // {start.isoformat()}\n")
        f.write(arr("SUN_WEEK_WIND", [norm_byte(r[1], wtab) for r in rows]))
        f.write(arr("SUN_WEEK_KP", [norm_byte(r[2], ktab) for r in rows]))
        f.write(arr("SUN_WEEK_FLARE", [r[4] for r in rows]))
    print("wrote", a.csv, "and", a.header)


if __name__ == "__main__":
    main()

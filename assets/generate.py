"""Generates assets/banner.svg and assets/stack.svg.
Banner waveform: SPI mode 0 (CPOL=0, CPHA=0), one byte 0xA5 MSB first.
MOSI changes at the start of each bit period; SCK rises at T/2 (sample) and falls at T.
Figure label: CALCULATED (digital timing diagram, ideal edges)."""
THEMES = {
    "dark":  dict(BG="#0D1117", FG="#E6EDF3", MUTED="#8B949E", ACC="#F2A23A", LINE="#30363D", CHIP="#161B22"),
    "light": dict(BG="#FFFFFF", FG="#1F2328", MUTED="#59636E", ACC="#B25E00", LINE="#D1D9E0", CHIP="#F6F8FA"),
}
BG = FG = MUTED = ACC = LINE = CHIP = ""
def set_theme(name):
    global BG, FG, MUTED, ACC, LINE, CHIP
    t = THEMES[name]; BG, FG, MUTED, ACC, LINE, CHIP = (t[k] for k in ("BG", "FG", "MUTED", "ACC", "LINE", "CHIP"))
FONT = "JetBrains Mono, SFMono-Regular, Consolas, Liberation Mono, monospace"

def banner(suffix):
    W, H = 960, 280
    x0, T, byte = 470, 48, 0xA5
    bits = [(byte >> (7 - i)) & 1 for i in range(8)]
    yh, yl = 0, 26                      # high / low offsets
    def path(points, base):
        return " ".join(("M" if i == 0 else "L") + f"{x:.1f},{base + y}" for i, (x, y) in enumerate(points))
    # SCK: idle low, pulses high in 2nd half of each bit period
    ck = [(x0 - 30, yl), (x0, yl)]
    for i in range(8):
        a = x0 + i * T
        ck += [(a + T / 2, yl), (a + T / 2, yh), (a + T, yh), (a + T, yl)]
    ck.append((x0 + 8 * T + 40, yl))
    # MOSI
    d = [(x0 - 30, yl)]
    prev = 0
    for i, b in enumerate(bits):
        a = x0 + i * T
        y = yh if b else yl
        d += [(a, [yl, yh][prev]), (a, y), (a + T, y)] if i else [(a, yl), (a, y), (a + T, y)]
        prev = b
    d.append((x0 + 8 * T + 40, [yl, yh][prev]))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="ayoub benberkat - Embedded systems, FPGA, C/C++, graphics">',
         f'<!-- CALCULATED: SPI mode 0 timing, byte 0xA5 MSB first, ideal edges -->',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" fill="none" stroke="{LINE}"/>']
    # text
    s += [f'<text x="40" y="96" font-family="{FONT}" font-size="34" font-weight="700" fill="{FG}">ayoub benberkat</text>',
          f'<text x="40" y="130" font-family="{FONT}" font-size="15" fill="{MUTED}">Embedded systems · FPGA · C/C++</text>',
          f'<text x="40" y="154" font-family="{FONT}" font-size="15" fill="{MUTED}">Electronics · Graphics · Béjaïa, DZ</text>',
          f'<rect x="40" y="176" width="48" height="3" fill="{ACC}"/>']
    # traces
    for label, pts, base, col, sw in (("SCK", ck, 70, MUTED, 2), ("MOSI", d, 140, ACC, 2.5)):
        s.append(f'<text x="{x0-80}" y="{base+yl-6}" font-family="{FONT}" font-size="13" fill="{MUTED}">{label}</text>')
        s.append(f'<path d="{path(pts, base)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="miter"/>')
    # bit labels and sample markers
    for i, b in enumerate(bits):
        cx = x0 + i * T + T / 2
        s.append(f'<line x1="{cx}" y1="64" x2="{cx}" y2="200" stroke="{LINE}" stroke-dasharray="3 4"/>')
        s.append(f'<text x="{cx}" y="224" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{FG}">{b}</text>')
    s.append(f'<text x="{x0}" y="252" font-family="{FONT}" font-size="12" fill="{MUTED}">0xA5, MSB first · sample on SCK rising edge (SPI mode 0)</text>')
    s.append('</svg>')
    open(f"assets/banner{suffix}.svg", "w").write("\n".join(s))

def stack(suffix):
    items = ["C", "C++", "VHDL", "Python", "ESP32", "STM32", "AVR", "FreeRTOS", "OpenGL", "Linux", "Embedded Linux", "IoT", "Neovim", "PlatformIO"]
    cw, pad, gap, h = 8.4, 14, 10, 32
    x, rows, row_w, W = 0, [[]], 0, 860
    for it in items:
        w = len(it) * cw + 2 * pad
        if x + w > W:
            rows.append([]); x = 0
        rows[-1].append((it, x, w)); x += w + gap
    H = len(rows) * (h + gap) - gap
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack">']
    for r, row in enumerate(rows):
        total = row[-1][1] + row[-1][2]
        off = (W - total) / 2
        y = r * (h + gap)
        for it, x, w in row:
            s.append(f'<rect x="{off+x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="4" fill="{CHIP}" stroke="{LINE}"/>')
            s.append(f'<text x="{off+x+w/2:.1f}" y="{y+21}" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{FG}">{it}</text>')
    s.append('</svg>')
    open(f"assets/stack{suffix}.svg", "w").write("\n".join(s))


def stats(suffix):
    import json, subprocess, collections
    out = subprocess.check_output(["gh", "repo", "list", "99S7CK1GC", "--visibility", "public", "--source", "--limit", "100",
                                   "--json", "primaryLanguage"])
    repos = json.loads(out)
    langs = collections.Counter((r["primaryLanguage"] or {}).get("name") for r in repos if r["primaryLanguage"])
    top = langs.most_common(6)
    W, rowh = 860, 30
    H = 64 + len(top) * rowh
    mx = top[0][1]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Public repositories by primary language">',
         f'<!-- CALCULATED: count of public repos per primary language (gh repo list), generated {__import__("datetime").date.today()} -->',
         f'<rect width="{W}" height="{H}" fill="{BG}"/><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" fill="none" stroke="{LINE}"/>',
         f'<text x="24" y="36" font-family="{FONT}" font-size="16" font-weight="700" fill="{FG}">Public repos by language</text>',
         f'<text x="{W-24}" y="36" text-anchor="end" font-family="{FONT}" font-size="13" fill="{MUTED}">{len(repos)} public repos</text>']
    for i, (n, c) in enumerate(top):
        y = 60 + i * rowh
        bw = (W - 48 - 130 - 40) * c / mx
        s.append(f'<text x="24" y="{y+14}" font-family="{FONT}" font-size="13" fill="{FG}">{n}</text>')
        s.append(f'<rect x="154" y="{y+2}" width="{bw:.1f}" height="14" fill="{ACC}"/>')
        s.append(f'<text x="{154+bw+8:.1f}" y="{y+14}" font-family="{FONT}" font-size="13" fill="{MUTED}">{c}</text>')
    s.append('</svg>')
    open(f"assets/stats{suffix}.svg", "w").write("\n".join(s))

for name, suffix in (("dark", ""), ("light", "-light")):
    set_theme(name); banner(suffix); stack(suffix); stats(suffix)

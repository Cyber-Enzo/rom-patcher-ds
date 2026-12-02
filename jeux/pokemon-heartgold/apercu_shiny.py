# -*- coding: utf-8 -*-
"""Aperçu des sprites de face HeartGold (normal / shiny d'origine / shiny perso) en PNG, sans rien modifier.

Bibliothèque standard uniquement. À lancer dans le dossier qui contient la ROM d'origine et apply_patch_heartgold.py :
    python apercu_shiny.py 155 156 157                 -> palettes perso du script (dictionnaire PAL)
    python apercu_shiny.py 155 --pal essai.json        -> palettes d'essai : {"155": {"2": [46,46,54], ...}, ...}
    python apercu_shiny.py 155 --script apply_patch_heartgold.py --sortie apercu.png --zoom 4
"""
import argparse, importlib.util, json, os, struct, sys, zlib

def load_script(path):
    spec = importlib.util.spec_from_file_location("hgpatch", path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

def front_pixels(d, s, e):
    """NCGR chiffré (graine = premier mot, LCG 0x41C64E6D/0x6073), 160x80 linéaire 4 bpp -> 80x80 (1re image)"""
    p = s + 0x10
    dsz, doff = struct.unpack_from("<II", d, p + 0x18)
    raw = d[p + 8 + doff:p + 8 + doff + dsz]
    w = list(struct.unpack("<%dH" % (len(raw) // 2), raw)); k = w[0]
    for i in range(len(w)):
        w[i] ^= k; k = (k * 0x4E6D + 0x6073) & 0xFFFF
    b = struct.pack("<%dH" % len(w), *w); px = []
    for byte in b: px += [byte & 15, byte >> 4]
    return [[px[y * 160 + x] for x in range(80)] for y in range(80)]

def nclr(d, s):
    o = s + 0x28; out = []
    for i in range(16):
        c = struct.unpack_from("<H", d, o + 2 * i)[0]
        out.append(((c & 31) * 255 // 31, ((c >> 5) & 31) * 255 // 31, ((c >> 10) & 31) * 255 // 31))
    return out

def png(path, rows):
    h = len(rows); w = len(rows[0])
    raw = b"".join(b"\x00" + bytes(v for px in r for v in px) for r in rows)
    def chunk(t, x): return struct.pack(">I", len(x)) + t + x + struct.pack(">I", zlib.crc32(t + x) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("especes", nargs="+", type=int)
    ap.add_argument("--script", default="apply_patch_heartgold.py")
    ap.add_argument("--pal", help="JSON de palettes d'essai (même format que PAL)")
    ap.add_argument("--sortie", default="apercu_shiny.png"); ap.add_argument("--zoom", type=int, default=3)
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__)); m = load_script(os.path.join(here, a.script))
    src = os.path.join(here, m.ROMNAME)
    d = bytearray(open(src, "rb").read()); rom = m.Rom(d); ents = rom.narc("a/0/0/4")
    pal = {int(k): {int(i): tuple(c) for i, c in v.items()} for k, v in json.load(open(a.pal)).items()} if a.pal else m.PAL
    bg = (235, 235, 240); z = a.zoom; lines = []
    for sp in a.especes:
        s, e = ents[sp * 6 + 3]
        if e - s < 0x30: s, e = ents[sp * 6 + 2]
        img = front_pixels(d, s, e)
        n = nclr(d, ents[sp * 6 + 4][0]); sh = nclr(d, ents[sp * 6 + 5][0]); cu = list(sh)
        for i, c in pal.get(sp, {}).items(): cu[i] = tuple((v >> 3) * 255 // 31 for v in c)   # précision BGR555 du jeu
        for y in range(80):
            row = []
            for p in (n, sh, cu):
                row += [bg if img[y][x] == 0 else p[img[y][x]] for x in range(80) for _ in range(z)]
                row += [bg] * (8 * z)
            for _ in range(z): lines.append(row)
    png(os.path.join(here, a.sortie), lines)
    print("OK -> %s  (colonnes : normal | shiny d'origine | shiny perso)" % a.sortie)

if __name__ == "__main__":
    main()

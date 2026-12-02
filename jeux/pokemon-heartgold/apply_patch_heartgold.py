# -*- coding: utf-8 -*-
"""Pokémon Version Or HeartGold (FR) : rencontres aléatoires + shiny réglable + palettes shiny perso + dresseurs + difficulté + vitesse.

Script autonome (bibliothèque standard uniquement, Windows / Python 3.8+). À lancer DANS le dossier de la ROM :
    python apply_patch_heartgold.py
La ROM d'origine n'est JAMAIS modifiée : une nouvelle ROM est écrite à côté (nom : HeartGold_<graine>_...nds).

Chaque lancement sans --seed tire un NOUVEL aléatoire. Avec --seed X, le même X redonne exactement la même ROM.

Options (valeurs par défaut entre crochets) :
  --shiny      [1/32]       1/8192 (jeu d'origine), 1/256, 1/64, 1/32, 1/16, 1/4, tous (100 pour cent)
                            Le taux s'applique partout (starters, légendaires, cadeaux, rencontres) et les blocages
                            anti-shiny du jeu sont retirés (sauf avec 1/8192 : ROM d'origine pour le shiny).
  --palettes   [perso]      perso : palettes shiny personnalisées (3 familles de starters, Lugia, Ho-Oh), au combat ET sur le sprite
                            de suivi (Pokémon qui marche derrière vous) ; normal : d'origine
  --legendaires             légendaires et fabuleux possibles dans les rencontres sauvages et chez les dresseurs
  --dresseurs  [aleatoire]  aleatoire : espèce tirée au hasard (1 à 493, forme 0) pour chaque Pokémon de dresseur ; normal : d'origine
  --difficulte [moyen]      facile (x0.75), moyen (x1), difficile (x1.25) ou un pourcentage (ex. 150) : niveaux des dresseurs
  --vitesse    [1]          1 (normal), 2 ou 4 : marche et course 2x / 4x plus rapides ; v5 : le Pokémon qui vous suit
                            est accéléré lui aussi, et les jambes (animation) suivent la nouvelle vitesse
  --texte      [appui]      appui : un appui sur A/B affiche d'un coup le reste de la boîte de texte ; normal : d'origine
  --seed       [aléatoire]  graine

Ce qui est randomisé : herbe (matin / jour / nuit), surf, pêche (toutes les cannes), Éclate-Roc, vagues (swarms),
radio Hoenn/Sinnoh, arbres (Coup de Boule), Concours de Capture. Starters, Pokémon fixes, cadeaux et roamers gardent leur espèce.
NON randomisé : Parc Safari (données non localisées), Pokémon des concurrents du Concours (cosmétique).
"""
import argparse, os, random, secrets, struct, sys, zlib
from collections import defaultdict

# ----------------------------------------------------------------------------------------------
# Identification de la ROM source (jeu français IPKF) : toute autre ROM est refusée
GAMECODE = b"IPKF"
ROMNAME = "Pokemon - Version Or HeartGold (France).nds"
EXP_LEN = 134217728
CRC = {"arm9": 231420642, "ov80": 3568683529, "ov1": 1017354543,"a/0/3/7": 2609257429, "a/2/5/2": 2191875141,
       "a/0/5/5": 2342246862, "a/0/5/6": 3809200318, "a/0/0/4": 926662291, "a/0/8/1": 3950614172, "data/mushi/mushi_encount.bin": 399119813}
LEG = set([144, 145, 146, 150, 151, 243, 244, 245, 249, 250, 251] + list(range(377, 387)) + list(range(480, 494)))
MAXSP = 493

# Palettes shiny personnalisées : {espèce: {indice de couleur: (r, g, b)}} ; seuls les indices listés sont remplacés
PAL = {152: {2: (255, 175, 242), 3: (245, 108, 216), 4: (235, 40, 190), 5: (178, 20, 145), 6: (120, 0, 100), 10: (195, 255, 255), 11: (92, 235, 248), 12: (27, 193, 225), 13: (0, 130, 185)}, 153: {2: (195, 255, 255), 3: (118, 240, 250), 4: (40, 225, 245), 5: (20, 178, 215), 6: (0, 130, 185), 7: (255, 175, 242), 8: (242, 85, 207), 9: (197, 27, 160), 10: (120, 0, 100)}, 154: {2: (255, 175, 242), 3: (242, 85, 207), 4: (197, 27, 160), 5: (120, 0, 100), 7: (195, 255, 255), 8: (92, 235, 248), 9: (27, 193, 225), 10: (0, 130, 185)}, 155: {2: (46, 46, 54), 3: (30, 30, 38), 4: (16, 16, 22), 5: (6, 6, 10), 6: (58, 58, 66), 7: (46, 46, 54), 8: (32, 32, 40), 9: (20, 20, 26), 10: (200, 250, 255), 11: (150, 80, 240), 12: (225, 40, 170), 13: (150, 10, 40)}, 156: {2: (46, 46, 54), 3: (30, 30, 38), 4: (16, 16, 22), 5: (6, 6, 10), 6: (58, 58, 66), 7: (46, 46, 54), 8: (32, 32, 40), 9: (20, 20, 26), 10: (200, 250, 255), 11: (150, 80, 240), 12: (225, 40, 170), 13: (150, 10, 40)}, 157: {2: (46, 46, 54), 3: (30, 30, 38), 4: (16, 16, 22), 5: (6, 6, 10), 6: (58, 58, 66), 7: (46, 46, 54), 8: (32, 32, 40), 9: (20, 20, 26), 10: (200, 250, 255), 11: (150, 80, 240), 12: (225, 40, 170), 13: (150, 10, 40)}, 158: {2: (255, 220, 158), 3: (245, 173, 89), 4: (223, 127, 40), 5: (190, 82, 10), 7: (150, 160, 240), 8: (97, 100, 203), 9: (56, 56, 161), 10: (28, 28, 112), 13: (255, 250, 232), 14: (210, 185, 145)}, 159: {2: (255, 220, 158), 3: (245, 173, 89), 4: (223, 127, 40), 5: (190, 82, 10), 8: (150, 160, 240), 9: (97, 100, 203), 10: (56, 56, 161), 11: (28, 28, 112), 12: (255, 250, 232), 13: (240, 222, 188), 14: (210, 185, 145)}, 160: {3: (255, 220, 158), 4: (245, 173, 89), 5: (223, 127, 40), 6: (190, 82, 10), 7: (150, 160, 240), 8: (97, 100, 203), 9: (56, 56, 161), 10: (28, 28, 112), 11: (255, 250, 232), 12: (240, 222, 188), 13: (210, 185, 145)}, 249: {2: (90, 100, 150), 3: (65, 73, 117), 4: (40, 47, 83), 5: (15, 20, 50), 7: (200, 255, 255), 8: (133, 210, 223), 9: (67, 165, 192), 10: (0, 120, 160), 13: (255, 220, 120), 14: (202, 160, 70), 15: (150, 100, 20)}, 250: {2: (220, 245, 255), 3: (160, 193, 220), 4: (100, 142, 185), 5: (40, 90, 150), 6: (255, 255, 255), 7: (210, 213, 223), 8: (165, 172, 192), 9: (120, 130, 160), 10: (180, 255, 250), 11: (100, 188, 195), 12: (20, 120, 140)}}
# Sprites de suivi (NARC a/0/8/1, fichiers BTX0) : {n° de fichier : (palette normale, palette shiny d'origine, palette shiny perso)}
# chaque palette = 16 couleurs BGR555 (32 octets) en hexadécimal ; la palette normale n'est jamais modifiée
FOLLOW = {450: ('53771f7c1f7c1f7c1f7c1f7c1f7cb514a7094816ce2a1223783b0000f56abd7f', '987b1f7c1f7c1f7c1f7c1f7c1f7cb514300d97295c3ef7227e470000f56abd7f', '987b1f7c1f7c1f7c1f7c1f7c1f7cb514005ee26eae7f9b583e650000f56abd7f'), 451: ('176f1f7c1f7c1f7c1f7c563d48014b06142b4c11752ef92e7d2f00007b6fbd7f', '7a731f7c1f7c1f7c1f7c563d4d213726dd2e0d115b3edd4e5e5b00007b6fbd7f', '7a731f7c1f7c1f7c1f7c563d1034fc5cbf7a005e2373857bad7f00007b6fbd7f'), 452: ('9452f42ad95e9101ad2178165e1bad28563d9a496915902e582b0000d766bd7f', 'f75ef926d95e9101ad2178165e1b7211dc095f324c11751e7d2f0000d766bd7f', 'f75e3d61d95e9101ad2178165e1b61628a7bcf7f4c119950de6d0000d766bd7f'), 453: ('9452f42ad95e9101ad2178165e1bad28563d9a496915902e582b0000d766bd7f', 'f75ef926d95e9101ad2178165e1b7211dc095f324c11751e7d2f0000d766bd7f', 'f75e3d61d95e9101ad2178165e1b61628a7bcf7f4c119950de6d0000d766bd7f'), 454: ('b25f0729700cb414fa189e0a0b09ba0e5f33c42829398a510c720000f56abd7f', '796b0729700cb414fa189e0a0b09fb165f33ed009205d5055a160000f56abd7f', '796b2108321455249a489379420c5279c61c0004420c8414a5180000f56abd7f'), 455: ('55463e17540cd7185b290909542ada2e5f33e324442dc53d264e0000f56abd7f', 'f2393e17540cd7185b290909542ada2e5f3387042e05d5055a160000fd3ebd7f', 'f239b87f3214562c9b4c420c6310a518c61c42086310a518a5180000fd3ebd7f'), 456: ('55463e17540cd7185b2909096d1d552afa325f33e324873d27560000f56abd7f', 'f2393e17540cd7185b2909096d1d552afa325f334b1cf12cf7510000f56abd7f', 'f239777f540cd7185b29420c420c8414a518c61c21086310a5180000f56abd7f'), 457: ('97571f7c28290909af15752a6e14941cda24e53088450a5ece760000f56abd7f', '785f1f7c28290909af15752ae2448471e27d432de641655e2a5f0000f56abd7f', '785f1f7c2829fa4afa4a3c57e2448471e27d570599091c1ade2e0000f56abd7f'), 458: ('b95f31010909af15972e5c3f6e14b520da240531a845a7620e730000f56abd7f', '785f31010909af15972e1c3fe2448471e27d432de64107578d5f0000f56abd7f', '785ffa4afa4afa4a5d5bbe676338e75029595705b90d5d1ebe2e0000f56abd7f'), 459: ('d93e547b0909f215972e1c3f8c14b520da240231a8450a5ece760000d466bd7f', '7a5f916b0909af15972e1c3fe2448471e27d432de641655e2a5f0000f56abd7f', '7a5f5f4bfa4a1b537d5bbf6b63388440085557059909fb11be2a0000f56abd7f'), 579: ('f84e9356596f3f7ce5613f7cc5383f7c8661b1723f7c3f7c3f7c0000292dbd7f', 'f84e9356596f3f7c7b453f7cab203f7c173d5b5e3f7c3f7c3f7c0000292dbd7f', 'f84ea424483d3f7c0d6b3f7c92093f7ccb66a4283f7c3f7c3f7c0000292dbd7f'), 580: ('f975ec3d6a00f40c5b19ac00b5017d025f33e71c8709302bbb7f0000f56abd7f', '7b7aec3d6a00db15ff0aa5140e4ed45a7b6fe71cf40c5b19fe020000f56abd7f', '7b7aec3d0f524d5e56730f52b462386bbd77e71ce2450d63fe020000f56abd7f')}
PALNAMES = {152: "Germignon/Macronium/Méganium", 155: "Héricendre/Feurisson/Typhlosion", 158: "Kaiminus/Crocrodil/Aligatueur",
            249: "Lugia (Abysse)", 250: "Ho-Oh (Phénix de glace)"}

# Vitesse : modifications d'octets dans l'ARM9 décompressé (adresse, ancien octet, nouvel octet)
SPEED = {2: [(33957232,210,18),(33957233,2,3),(33957234,32,16),(33957248,202,10),(33957249,2,3),(33957250,32,16),(33957272,138,202),(33957274,32,16),(33957292,210,18),(33957293,2,3),(33957294,32,16),(33957312,210,18),(33957313,2,3),(33957314,16,8),(33957332,10,74),(33957334,16,8),(33957348,202,10),(33957349,2,3),(33957350,16,8),(33957372,210,18),(33957373,2,3),(33957374,16,8),(33957394,18,82),(33957396,8,4),(33957416,74,138),(33957418,8,4),(33957436,10,74),(33957438,8,4),(33957454,18,82),(33957456,8,4),(33957730,146,210),(33957732,4,2),(33957752,138,202),(33957754,4,2),(33957772,74,138),(33957774,4,2),(33957794,146,210),(33957796,4,2)], 4: [(33957232,210,82),(33957233,2,3),(33957234,32,8),(33957248,202,74),(33957249,2,3),(33957250,32,8),(33957272,138,10),(33957273,2,3),(33957274,32,8),(33957292,210,82),(33957293,2,3),(33957294,32,8),(33957312,210,82),(33957313,2,3),(33957314,16,4),(33957332,10,138),(33957334,16,4),(33957348,202,74),(33957349,2,3),(33957350,16,4),(33957372,210,82),(33957373,2,3),(33957374,16,4),(33957394,18,146),(33957396,8,2),(33957416,74,202),(33957418,8,2),(33957436,10,138),(33957438,8,2),(33957454,18,146),(33957456,8,2),(33957730,146,210),(33957732,4,2),(33957752,138,202),(33957754,4,2),(33957772,74,138),(33957774,4,2),(33957794,146,210),(33957796,4,2)]}
# v5 : de SPEED on ne garde que les actions 4-7 (marche lente) et 88-91 (course) ; les actions 8-15 sont réécrites (LEGS)
LEGS_LO, LEGS_HI = 0x20625B8, 0x206265C
# Actions 8-15 : (adresse de la fonction de départ, taille réservée) ; directions 0,1,2,3 puis 0,1,2,3
LEGS_FN = [(0x20625B8, 20), (0x20625CC, 20), (0x20625E0, 20), (0x20625F4, 20),
           (0x2062608, 24), (0x2062620, 20), (0x2062634, 20), (0x2062648, 20)]
LEGS_OLD = ("08b5022200920021d2021023fff782ff012008bd08b50221009101210a031023fff778ff012008bd08b50221ca0210230091fff76fff012008bd"
            "000008b5022200920321d2021023fff764ff012008bd08b5032102220091002112030823fff759ff012008bd000008b50321009101214a0308"
            "23fff74eff012008bd08b50321009102210a030823fff744ff012008bd08b502220321120308230091fff73aff012008bd")
# vitesse -> ((images, code d'animation) des actions 8-11, (images, code) des actions 12-15)
LEGS = {2: ((8, 3), (4, 4)), 4: ((4, 4), (2, 5))}
WALK_CORE = 0x20624CC

# Overlay 1 (terrain) : vitesse d'animation de la course (code 9) 0x1000 -> 0x2000 : lsls r1,r1,#12 -> #13
RUN_ANIM = [(0x21F8308, "0903", "4903"), (0x21F7CFC, "0903", "4903")]
# Overlay 1 : vitesse d'animation du Pokémon qui suit = 0x1000 << (code - 3) pour les codes 3 à 5 (au lieu de 0x1000 fixe)
FOLLOW_CODE = (0x21F8E3E,
    "0198002818d1002f16d10121009809032bf659f83006009a000e291c00f0c1f8002807d0022003990003081a03900120607501e000206075002f04d00121009809032bf640f8",
    "0198002801d0002f1dd0281c66f671fa0338022800d9002001210903814000982bf651f8002f0ed13006009a000e291c00f0b7f86075002805d0039902200003081a0390ffe7")
# Pokémon qui suit : numéros d'actions de marche choisis par le jeu.
# (bloc, adresse, taille de chaque valeur, anciennes valeurs, nouvelles valeurs, sorte)
#   sorte "acc" : la nouvelle action doit durer max(2, ancienne durée / facteur) images (accélérée)
#   sorte "dur" : la nouvelle action doit garder la durée d'origine (les actions de ce numéro ont été accélérées)
_IMM = [0x2065DA4, 0x2065DA8, 0x2065DAC, 0x2065DB0, 0x2065DE2, 0x2065DE6, 0x2065DEA, 0x2065DEE]   # movs r0,#0x10..0x13
FOLLOW_SPEED = {
    2: [("arm9", a, 1, [0x10 + i % 4], [0x14 + i % 4], "acc") for i, a in enumerate(_IMM)] + [
        ("ov1", 0x2209760, 4, [16, 17, 18, 19], [20, 21, 22, 23], "acc"),
        ("arm9", 0x20FE3D8, 4, [12, 13, 14, 15], [8, 9, 10, 11], "dur"),
        ("arm9", 0x20FE418, 4, [16, 17, 18, 19], [12, 13, 14, 15], "dur")],
    4: [("arm9", a, 1, [0x10 + i % 4], [0x0C + i % 4], "acc") for i, a in enumerate(_IMM)] + [
        ("ov1", 0x2209760, 4, [16, 17, 18, 19], [12, 13, 14, 15], "acc"),
        ("ov1", 0x2209730, 4, [20, 21, 22, 23], [12, 13, 14, 15], "dur"),
        ("arm9", 0x20FE3D8, 4, [12, 13, 14, 15], [4, 5, 6, 7], "dur"),
        ("arm9", 0x20FE418, 4, [16, 17, 18, 19], [8, 9, 10, 11], "dur"),
        ("arm9", 0x20FE428, 4, [20, 21, 22, 23], [12, 13, 14, 15], "dur")]}
OV1_ANIM_TABLES = (0x2208B2C, 0x2208B54)      # tables code d'animation -> fonction (overlay 1)
ANIM_SET = 0x2023F04                          # fonction qui fixe la vitesse d'animation (r1)

# Texte rapide (--texte appui), ARM9 : (adresse, anciens octets, nouveaux octets)
#  - 0x20021A0 : l'ancienne fonction « A/B maintenu » (un seul appelant, 0x20022CE) est remplacée par FastLoop ;
#  - 0x20022CC : cet appelant lit directement le bit 4 de printer+0x20 (mode rapide) ;
#  - 0x2020312 : RunTextPrinter appelle FastLoop au lieu de 0x2020358.
TEXT = [(0x20021A0,
         "08b51b494a6c032111420ad00078c006c00f06d017490120ca788243ca70012008bd14498878c006c00f1ed01248c08c002801d1002008bdca78"
         "9007c00f0ed00e4823f087f8002807d00a490120ca78824301200243ca7008bd002008bd0120824301200243ca7008bd002008bdc0462c111d02"
         "a41811026c111d02a8181102",
         "f0b5041c051c20350326287a00280bd11a488078c00707d000f032f8002803d0287810210843287001273f03013f1fd02878c00607d5297a0029"
         "04d1216809880131090c14d1607a211c00f055fe0228ecd001280bd006402978c90606d5297a0629e3d0002903d10028dfd03040f0bd297810"
         "22914329700320f7e7a4181102"),
        (0x20022CC, "301cfff767ff", "3078c006c00f"),
        (0x2020312, "00f021f8", "e1f745ff")]
FASTLOOP_LO, FASTLOOP_HI = 0x20021A0, 0x2002220

# ----------------------------------------------------------------------------------------------
# Compression BLZ : recompression locale à la taille EXACTE d'origine

def blz_decompress(data):
    data = bytes(data); n = len(data)
    inc = struct.unpack_from("<I", data, n - 4)[0]
    if inc == 0: return data
    hdr = data[n - 5]; enc = struct.unpack_from("<I", data, n - 8)[0] & 0xFFFFFF
    dec = n - enc; pak = enc - hdr; tail = enc + inc
    src = data[dec:dec + pak][::-1]; out = bytearray(); p = 0; mask = 0; flags = 0
    while len(out) < tail and p < len(src):
        mask >>= 1
        if not mask: flags = src[p]; p += 1; mask = 0x80
        if not (flags & mask): out.append(src[p]); p += 1
        else:
            pos = (src[p] << 8) | src[p + 1]; p += 2
            ln = (pos >> 12) + 3; ds = (pos & 0xFFF) + 3
            if len(out) + ln > tail: ln = tail - len(out)
            for _ in range(ln): out.append(out[-ds])
    return data[:dec] + bytes(out[::-1])

def inplace_ok(data):
    n = len(data); inc = struct.unpack_from("<I", data, n - 4)[0]; hdr = data[n - 5]
    enc = struct.unpack_from("<I", data, n - 8)[0] & 0xFFFFFF
    dec = n - enc; pak = enc - hdr; tl = enc + inc
    src = data[dec:dec + pak][::-1]; p = 0; P = 0; mask = 0; flags = 0; worst = -10**9
    while P < tl and p < len(src):
        mask >>= 1
        if not mask: flags = src[p]; p += 1; mask = 0x80
        if not (flags & mask): p += 1; P += 1
        else:
            v = (src[p] << 8) | src[p + 1]; p += 2; l = (v >> 12) + 3; P += min(l, tl - P)
        worst = max(worst, P - p)
    return worst, inc + hdr

def _parse(data):
    n = len(data); inc = struct.unpack_from("<I", data, n - 4)[0]; hdr = data[n - 5]
    enc = struct.unpack_from("<I", data, n - 8)[0] & 0xFFFFFF
    dec = n - enc; pak = enc - hdr; tail = enc + inc
    src = data[dec:dec + pak][::-1]; toks = []; p = 0; mask = 0; flags = 0; j = 0
    while j < tail and p < len(src):
        mask >>= 1
        if not mask: flags = src[p]; p += 1; mask = 0x80
        if not (flags & mask): toks.append([0, src[p], 0]); p += 1; j += 1
        else:
            pos = (src[p] << 8) | src[p + 1]; ln = (pos >> 12) + 3; ds = (pos & 0xFFF) + 3
            ln = min(ln, tail - j); toks.append([1, ln, ds]); p += 2; j += ln
    assert j == tail and p == pak
    return dict(n=n, dec=dec, pak=pak, hdr=hdr, tail=tail, toks=toks)

def _decode(toks, tail):
    out = bytearray()
    for t in toks:
        if t[0] == 0: out.append(t[1])
        else:
            d = t[2]
            for _ in range(t[1]): out.append(out[-d])
    assert len(out) == tail
    return out

def _serialize(toks):
    out = bytearray(); i = 0; n = len(toks)
    while i < n:
        f = 0; body = bytearray()
        for k, t in enumerate(toks[i:i + 8]):
            if t[0] == 1:
                f |= 0x80 >> k; v = ((t[1] - 3) << 12) | (t[2] - 3); body += bytes((v >> 8, v & 255))
            else: body.append(t[1])
        out.append(f); out += body; i += 8
    return bytes(out)

def _slen(nl, nm): return nl + 2 * nm + (nl + nm + 7) // 8

def _surgery(toks, new):
    out = []; j = 0
    for t in toks:
        if t[0] == 0: out.append([0, new[j], 0]); j += 1
        else:
            ln, ds = t[1], t[2]; k = 0
            while k < ln:
                r = k
                while r < ln and j + r - ds >= 0 and new[j + r] == new[j + r - ds]: r += 1
                if r - k >= 3: out.append([1, r - k, ds]); k = r
                elif r > k:
                    for q in range(k, r): out.append([0, new[j + q], 0])
                    k = r
                else: out.append([0, new[j + k], 0]); k += 1
            j += ln
    return out

def _reparse(new, lo, hi, maxcand=48):
    n = hi - lo; pos = defaultdict(list); L = len(new)
    for p in range(max(0, lo - 4098), lo):
        if p + 2 < L: pos[(new[p], new[p + 1], new[p + 2])].append(p)
    bl = [0] * n; bd = [0] * n
    for i in range(n):
        j = lo + i
        if j + 2 < hi:
            lst = pos.get((new[j], new[j + 1], new[j + 2]))
            if lst:
                cnt = 0; mx = min(18, hi - j); best = 0; bdist = 0
                for q in reversed(lst):
                    d = j - q
                    if d > 4098: break
                    if d >= 3:
                        l = 3
                        while l < mx and new[q + l] == new[j + l]: l += 1
                        if l > best: best = l; bdist = d
                        if best == mx: break
                    cnt += 1
                    if cnt >= maxcand: break
                bl[i] = best; bd[i] = bdist
        if j + 2 < L: pos[(new[j], new[j + 1], new[j + 2])].append(j)
    cost = [0] * (n + 1); ch = [1] * (n + 1)
    for i in range(n - 1, -1, -1):
        c = cost[i + 1] + 9; k = 1
        for l in range(3, bl[i] + 1):
            cc = cost[i + l] + 17
            if cc < c: c = cc; k = l
        cost[i] = c; ch[i] = k
    toks = []; i = 0
    while i < n:
        k = ch[i]
        if k == 1: toks.append([0, new[lo + i], 0]); i += 1
        else: toks.append([1, k, bd[i]]); i += k
    return toks

def _counts(toks):
    nm = sum(1 for t in toks if t[0]); return len(toks) - nm, nm

def _burn(toks, new, target):
    """grow the serialized length to exactly target by splitting matches early in decode order"""
    nl, nm = _counts(toks)
    while True:
        cur = _slen(nl, nm)
        if cur == target: return toks
        if cur > target: raise RuntimeError("burn: stream already too long")
        best = None; bestsz = cur; j = 0; scanned = 0
        for i, t in enumerate(toks):
            if t[0] == 0: j += 1; continue
            ln = t[1]; scanned += 1
            if scanned > 600: break
            cand = []
            if ln >= 6: cand.append(("split", (nl, nm + 1)))
            if ln >= 4: cand.append(("tailp", (nl + 1, nm)))
            cand.append(("lits", (nl + ln, nm - 1)))
            for kind, (a, b) in cand:
                sz = _slen(a, b)
                if sz <= target and sz > bestsz: best = (i, j, kind); bestsz = sz
            j += ln
            if bestsz == target: break
        if best is None: raise RuntimeError("burn: no operation available")
        i, j, kind = best; ln, ds = toks[i][1], toks[i][2]
        if kind == "split":
            a = max(3, ln // 2); toks[i:i + 1] = [[1, a, ds], [1, ln - a, ds]]
        elif kind == "tailp":
            toks[i:i + 1] = [[1, ln - 1, ds], [0, new[j + ln - 1], 0]]
        else:
            toks[i:i + 1] = [[0, new[j + q], 0] for q in range(ln)]
        nl, nm = _counts(toks)

def blz_patch(comp, edits):
    """comp: BLZ-compressed bytes; edits: {offset_in_decompressed_image: new_byte}.
    Returns new compressed bytes, EXACTLY the same length, whose decompression equals the original
    decompressed image with the edits applied (verified by the caller with blz_decompress/inplace_ok)."""
    P = _parse(comp); dec, tail = P["dec"], P["tail"]
    orig = _decode(P["toks"], tail); new = bytearray(orig)
    for f, v in edits.items():
        if f < dec: raise ValueError("edit in the raw (uncompressed) prefix")
        new[tail - 1 - (f - dec)] = v
    toks = _surgery(P["toks"], new)
    target = P["pak"]
    nl, nm = _counts(toks)
    if _slen(nl, nm) > target:
        # compensate by an optimal re-parse of the end of the decode order (lowest addresses)
        bounds = []; j = 0
        for t in toks: bounds.append(j); j += 1 if t[0] == 0 else t[1]
        want = 20000
        while True:
            lo_target = max(0, tail - want)
            ti = next((k for k, b in enumerate(bounds) if b >= lo_target), len(toks))
            lo = bounds[ti] if ti < len(bounds) else tail
            cand = toks[:ti] + _reparse(new, lo, tail)
            nl, nm = _counts(cand)
            if _slen(nl, nm) <= target or lo == 0:
                toks = cand; break
            want *= 2
        nl, nm = _counts(toks)
        if _slen(nl, nm) > target: raise RuntimeError("cannot fit patched stream")
    toks = _burn(toks, new, target)
    assert bytes(_decode(toks, tail)) == bytes(new)
    stream = _serialize(toks); assert len(stream) == target
    out = comp[:dec] + stream[::-1] + comp[dec + target:]
    assert len(out) == len(comp)
    return out


# ----------------------------------------------------------------------------------------------
def u16(b, o): return struct.unpack_from("<H", b, o)[0]
def u32(b, o): return struct.unpack_from("<I", b, o)[0]

class Rom:
    def __init__(self, data):
        self.d = data
        self.arm9_off, self.arm9_size = u32(data, 0x20), u32(data, 0x2C)
        fnt, fat = u32(data, 0x40), u32(data, 0x48)
        self.fat = fat; self.files = {}
        def rec(dirid, prefix):
            ent = fnt + (dirid & 0xFFF) * 8; sub, fid = u32(data, ent), u16(data, ent + 4); p = fnt + sub
            while True:
                t = data[p]; p += 1
                if t == 0: break
                ln = t & 0x7F; name = bytes(data[p:p + ln]).decode("latin1"); p += ln
                if t & 0x80:
                    sid = u16(data, p); p += 2; rec(sid, prefix + name + "/")
                else:
                    self.files[prefix + name] = (u32(data, fat + fid * 8), u32(data, fat + fid * 8 + 4)); fid += 1
        rec(0xF000, "")
        self.y9, self.y9n = u32(data, 0x50), u32(data, 0x54)
    def overlay(self, i):
        for k in range(self.y9n // 32):
            o = self.y9 + k * 32
            if u32(self.d, o) == i:
                fid = u32(self.d, o + 24); return u32(self.d, self.fat + fid * 8), u32(self.d, self.fat + fid * 8 + 4), u32(self.d, o + 4)
        raise KeyError(i)
    def narc(self, path):
        s, e = self.files[path]; d = self.d
        assert d[s:s + 4] == b"NARC"
        p = s + u16(d, s + 0x0C); assert d[p:p + 4] == b"BTAF"
        size, n = u32(d, p + 4), u32(d, p + 8)
        ents = [(u32(d, p + 12 + i * 8), u32(d, p + 16 + i * 8)) for i in range(n)]
        q = p + size; assert d[q:q + 4] == b"BTNF"; q += u32(d, q + 4); assert d[q:q + 4] == b"GMIF"
        base = q + 8
        return [(base + a, base + b) for a, b in ents]

def crc(d, s, e): return zlib.crc32(bytes(d[s:e])) & 0xFFFFFFFF

# ----------------------------------------------------------------------------------------------
# Rencontres sauvages
def remap(rng, vals, pool):
    """vals : liste d'espèces d'origine (0 ignoré, légendaires d'origine gardés) -> dict ancien -> nouveau"""
    sp = []
    for v in vals:
        if 1 <= v <= MAXSP and v not in LEG and v not in sp: sp.append(v)
    new = rng.sample(pool, len(sp)) if sp else []
    return dict(zip(sp, new))

def randomize_encounters(rom, rng, pool):
    d = rom.d; n = 0
    for (s, e) in rom.narc("a/0/3/7"):
        assert e - s == 196
        groups = [
            [(s + 20 + 2 * i) for i in range(12)] + [(s + 44 + 2 * i) for i in range(12)] + [(s + 68 + 2 * i) for i in range(12)],  # herbe matin/jour/nuit (mapping commun)
            [(s + 92 + 2 * i) for i in range(4)],                      # radio Hoenn / Sinnoh
            [(s + 102 + 4 * i) for i in range(5)],                     # surf
            [(s + 122 + 4 * i) for i in range(2)],                     # Éclate-Roc
            [(s + 130 + 4 * i) for i in range(5)],                     # vieille canne
            [(s + 150 + 4 * i) for i in range(5)],                     # bonne canne
            [(s + 170 + 4 * i) for i in range(5)],                     # super canne
            [(s + 188 + 2 * i) for i in range(4)],                     # vagues (herbe, surf, bonne canne, super canne)
        ]
        for g in groups:
            vals = [u16(d, p) & 0x7FF for p in g]
            m = remap(rng, vals, pool)
            for p in g:
                v = u16(d, p) & 0x7FF
                if v in m: struct.pack_into("<H", d, p, m[v]); n += 1
    return n

def randomize_headbutt(rom, rng, pool):
    d = rom.d; n = 0
    for (s, e) in rom.narc("a/2/5/2"):
        if e - s <= 4: continue
        v = u32(d, s); cnt = (v & 0xFFFF) + (v >> 16); assert e - s == 4 + 72 + 24 * cnt, (s, e, v)
        ps = [s + 4 + 4 * k for k in range(18)]
        m = remap(rng, [u16(d, p) for p in ps], pool)
        for p in ps:
            v = u16(d, p)
            if v in m: struct.pack_into("<H", d, p, m[v]); n += 1
    return n

def randomize_contest(rom, rng, pool):
    s, e = rom.files["data/mushi/mushi_encount.bin"]; d = rom.d; n = 0
    assert e - s == 320
    for t in range(4):                      # 4 tables de 10 espèces (8 octets chacune)
        ps = [s + t * 80 + 8 * k for k in range(10)]
        m = remap(rng, [u16(d, p) for p in ps], pool)
        for p in ps:
            v = u16(d, p)
            if v in m: struct.pack_into("<H", d, p, m[v]); n += 1
    return n

# ----------------------------------------------------------------------------------------------
# Dresseurs
SZ = {0: 8, 1: 16, 2: 10, 3: 18}
def trainer_mons(rom):
    td = rom.narc("a/0/5/5"); tp = rom.narc("a/0/5/6"); d = rom.d
    assert len(td) == len(tp)
    for (ds, de), (ps, pe) in zip(td, tp):
        t = d[ds:de]; nump = t[3]
        if not nump: continue
        sz = SZ[t[0]]
        assert pe - ps == ((sz * nump + 3) & ~3), "structure de dresseur inattendue"   # remplissage a 4 octets
        for k in range(nump): yield ps + k * sz

def randomize_trainers(rom, rng, pool):
    n = 0
    for p in trainer_mons(rom):
        struct.pack_into("<H", rom.d, p + 4, rng.choice(pool)); n += 1      # espèce, forme 0
    return n

def scale_trainers(rom, mult):
    n = 0
    for p in trainer_mons(rom):
        lv = u16(rom.d, p + 2)
        if 1 <= lv <= 100:
            new = max(1, min(100, int(round(lv * mult))))
            if new != lv: struct.pack_into("<H", rom.d, p + 2, new); n += 1
    return n

# ----------------------------------------------------------------------------------------------
def bgr555(c): return (c[0] >> 3) | ((c[1] >> 3) << 5) | ((c[2] >> 3) << 10)

def apply_palettes(rom):
    ents = rom.narc("a/0/0/4"); d = rom.d; n = 0
    for sp, cols in PAL.items():
        s, e = ents[sp * 6 + 5]                # palette shiny de l'espèce (k = 5)
        assert e - s == 72 and d[s:s + 4] == b"RLCN"
        for i, c in cols.items():
            assert 2 <= i <= 15
            struct.pack_into("<H", d, s + 0x28 + 2 * i, bgr555(c)); n += 1
    return n

def apply_followers(rom):
    """Palette shiny des sprites de suivi (2 palettes de 16 couleurs en fin de bloc TEX0 : [0] normale, [1] shiny)."""
    ents = rom.narc("a/0/8/1"); d = rom.d; n = 0
    for i, (pn, ps, pnew) in FOLLOW.items():
        s, e = ents[i]
        assert d[s:s + 4] == b"BTX0" and d[s + 0x14:s + 0x18] == b"TEX0" and e - s in (4544, 16832)
        t = s + 0x14
        assert (u32(d, t + 0x30) << 3) == 64                       # exactement 2 palettes de 32 octets
        po = s + 0x14 + u32(d, t + 0x38)
        assert po + 64 == e, "palette de suivi pas en fin de fichier"
        assert bytes(d[po:po + 32]) == bytes.fromhex(pn) and bytes(d[po + 32:po + 64]) == bytes.fromhex(ps), "palette de suivi inattendue"
        d[po + 32:po + 64] = bytes.fromhex(pnew)
        n += sum(1 for k in range(16) if pnew[4 * k:4 * k + 4] != ps[4 * k:4 * k + 4])
    return n

# ----------------------------------------------------------------------------------------------
# Shiny : (overlay, adresse, nouveaux octets, anciens octets attendus)
def shiny_edits(rate):
    k = {"1/256": 8, "1/64": 10, "1/32": 11, "1/16": 12, "1/4": 14, "tous": 16}[rate]
    h = 0x0800 | (k << 6)                      # lsrs r0, r0, #k  : shiny si (xor des 4 moitiés de 16 bits) >> k == 0
    return [("arm9", 0x2070080, bytes([h & 255, h >> 8]), bytes([0x08, 0x28])),   # cmps r0,#8   -> lsrs r0,r0,#k
            ("arm9", 0x2070082, bytes([0x01, 0xD1]), bytes([0x01, 0xD2])),        # bcs          -> bne
            ("arm9", 0x206DF3E, bytes([0xC0, 0x46]), bytes([0xE6, 0xD3])),        # reroll si shiny (copie en ligne) -> nop
            ("arm9", 0x204B8E2, bytes([0xC0, 0x46]), bytes([0xE8, 0xD0])),        # reroll si shiny -> nop
            ("arm9", 0x204C05A, bytes([0x0B, 0xE0]), bytes([0x0B, 0xD0])),        # reroll si shiny -> branche toujours
            ("arm9", 0x206D15C, bytes([0x0A, 0xE0]), bytes([0x38, 0x1C])),        # reroll si shiny -> sortie directe
            ("ov80", 0x222A040, bytes([0xC0, 0x46]), bytes([0xEA, 0xD0])),        # reroll si shiny -> nop
            ("ov80", 0x223680A, bytes([0xC0, 0x46]), bytes([0xE8, 0xD0]))]        # reroll si shiny -> nop

def run_shiny(mem, base, entry, r0, r1):
    """mini interpréteur Thumb de la fonction 'est shiny' (autotest sur la ROM patchée)"""
    r = [0] * 16; r[0] = r0 & 0xFFFFFFFF; r[1] = r1 & 0xFFFFFFFF; pc = entry; Z = C = 0
    for _ in range(100):
        h = u16(mem, pc - base); npc = pc + 2
        if (h & 0xF800) == 0x4800: r[(h >> 8) & 7] = u32(mem, ((pc + 4) & ~3) + (h & 255) * 4 - base)
        elif (h & 0xF800) == 0x0000:
            rd, rm, i = h & 7, (h >> 3) & 7, (h >> 6) & 31; r[rd] = (r[rm] << i) & 0xFFFFFFFF; Z = int(r[rd] == 0)
        elif (h & 0xF800) == 0x0800:
            rd, rm, i = h & 7, (h >> 3) & 7, (h >> 6) & 31; i = i or 32
            r[rd] = (r[rm] >> i) if i < 32 else 0; Z = int(r[rd] == 0)
        elif (h & 0xF800) == 0x2000: r[(h >> 8) & 7] = h & 255
        elif (h & 0xF800) == 0x2800: a = r[(h >> 8) & 7]; b = h & 255; Z = int(a == b); C = int(a >= b)
        elif (h & 0xFFC0) == 0x4000: r[h & 7] &= r[(h >> 3) & 7]
        elif (h & 0xFFC0) == 0x4040: r[h & 7] ^= r[(h >> 3) & 7]
        elif (h & 0xF000) == 0xD000:
            cond = (h >> 8) & 15; off = h & 255; off -= 256 if off > 127 else 0
            if {0: Z, 1: not Z, 2: C, 3: not C}[cond]: npc = pc + 4 + off * 2
        elif (h & 0xF800) == 0xE000:
            off = h & 0x7FF; off -= 0x800 if off > 0x3FF else 0; npc = pc + 4 + off * 2
        elif h == 0x4770: return r[0] & 0xFF
        else: raise RuntimeError("instruction %04x" % h)
        pc = npc
    raise RuntimeError("boucle")

def selftest_shiny(arm9dec, rate, seed):
    k = {"1/8192": 3, "1/256": 8, "1/64": 10, "1/32": 11, "1/16": 12, "1/4": 14, "tous": 16}[rate]
    rr = random.Random(seed); bad = 0; hits = 0; N = 4000
    for i in range(N):
        a = rr.getrandbits(32); b = rr.getrandbits(32)
        if i & 1: b = (b & 0xFFFF0000) | ((a & 0xFFFF) ^ (a >> 16) ^ (b >> 16) ^ rr.getrandbits(max(1, min(16, k + 1))))
        x = (a & 0xFFFF) ^ (a >> 16) ^ (b >> 16) ^ (b & 0xFFFF)
        g = run_shiny(arm9dec, 0x2000000, 0x2070068, a, b); hits += g
        if g != int(x < (1 << k)): bad += 1
    return bad

# ----------------------------------------------------------------------------------------------
# Vérification statique des actions de déplacement (table 0x20FD2BC -> triplets -> fonction de départ)
def eval_start(a9, addr):
    r = [None] * 8; sp0 = None; pc = addr & ~1
    h = lambda x: u16(a9, x - 0x2000000)
    for _ in range(40):
        x = h(pc)
        if (x & 0xF800) == 0x2000: r[(x >> 8) & 7] = x & 255
        elif (x & 0xF800) == 0x0000:
            rd, rm, i = x & 7, (x >> 3) & 7, (x >> 6) & 31
            r[rd] = None if r[rm] is None else (r[rm] << i) & 0xFFFFFFFF
        elif (x & 0xFFC0) == 0x1C00: r[x & 7] = r[(x >> 3) & 7]
        elif (x & 0xF800) == 0x9000: sp0 = r[(x >> 8) & 7] if (x & 255) == 0 else sp0
        elif (x & 0xFF00) == 0xB500: pass
        elif (x & 0xFF00) == 0xBD00: return None
        elif (x & 0xF800) == 0xF000:
            h2 = h(pc + 2); o = x & 0x7FF; o -= 0x800 if o > 0x3FF else 0
            t = pc + 4 + (o << 12) + ((h2 & 0x7FF) << 1)
            return (t, r[1], r[2], r[3], sp0)
        else: return None
        pc += 2
    return None

def movement_table(a9):
    w = lambda x: u32(a9, x - 0x2000000)
    out = {}
    for i in range(113):
        e = eval_start(a9, w(w(0x20FD2BC + 4 * i)))
        if e and e[0] == 0x20624CC: out[i] = e         # (cible, direction, pas par image, images, type d'animation)
    return out

def thumb_bl(at, target):
    off = target - (at + 4); assert -0x400000 <= off < 0x400000 and off % 2 == 0
    return struct.pack("<HH", 0xF000 | ((off >> 12) & 0x7FF), 0xF800 | ((off >> 1) & 0x7FF))

def walk_fn(addr, size, dirn, code, frames):
    """push {r3,lr}; movs r3,#code; str r3,[sp]; movs r1,#dir; movs r3,#images; lsls r2,r3,#k; bl marche; movs r0,#1; pop {r3,pc}"""
    k = 16 - 2 * (frames.bit_length() - 1)
    assert frames & (frames - 1) == 0 and (frames << k) * frames == 65536
    b = struct.pack("<6H", 0xB508, 0x2300 | code, 0x9300, 0x2100 | dirn, 0x2300 | frames, (k << 6) | (3 << 3) | 2)
    b += thumb_bl(addr + 12, WALK_CORE) + struct.pack("<HH", 0x2001, 0xBD08)
    assert len(b) == 20 and size >= 20
    return b + bytes(size - 20)

def legs_bytes(vit):
    out = b""; (f1, c1), (f2, c2) = LEGS[vit]
    for i, (a, sz) in enumerate(LEGS_FN):
        assert a == LEGS_LO + len(out)
        out += walk_fn(a, sz, i % 4, c1 if i < 4 else c2, f1 if i < 4 else f2)
    assert LEGS_LO + len(out) == LEGS_HI
    return out

def add_bytes(tgt, addr, old, new):
    """tgt[adresse] = (nouvel octet, ancien octet attendu) ; refuse deux modifications contradictoires"""
    assert len(old) == len(new)
    for i, (o, n) in enumerate(zip(old, new)):
        assert addr + i not in tgt or tgt[addr + i] == (n, o), "conflit à %x" % (addr + i)
        tgt[addr + i] = (n, o)

def anim_speeds(blob, base, fn):
    """mini-évaluation Thumb d'une fonction : valeurs constantes de r1 passées à la fonction qui fixe la vitesse d'animation"""
    r = {}; pc = fn & ~1; out = []
    for step in range(120):
        h = u16(blob, pc - base)
        if (h & 0xF800) == 0x2000: r[(h >> 8) & 7] = h & 0xFF
        elif (h & 0xF800) == 0x0000:
            rd, rm, i = h & 7, (h >> 3) & 7, (h >> 6) & 31
            r[rd] = (r[rm] << i) if r.get(rm) is not None else None
        elif (h & 0xFFC0) == 0x1C00: r[h & 7] = r.get((h >> 3) & 7)
        elif (h & 0xF800) == 0xF000:
            h2 = u16(blob, pc + 2 - base); o = h & 0x7FF; o -= 0x800 if o > 0x3FF else 0
            if pc + 4 + (o << 12) + ((h2 & 0x7FF) << 1) == ANIM_SET: out.append(r.get(1))
            for k in (0, 1, 2, 3): r[k] = None
            pc += 4; continue
        elif (h & 0xFF00) == 0xBD00 and step > 3: break
        else:                                       # toute autre écriture de registre rend sa valeur inconnue
            if (h & 0xF000) == 0x1000 or (h & 0xF800) == 0x0800 or (h & 0xFC00) == 0x4000 or (h & 0xF000) == 0x5000 \
                    or (h & 0xF800) in (0x6800, 0x7800, 0x8800):
                r[h & 7] = None
            elif (h & 0xF800) in (0x3000, 0x3800, 0x4800, 0x9800) or (h & 0xF000) == 0xA000:
                r[(h >> 8) & 7] = None
            elif (h & 0xFF00) in (0x4400, 0x4600):
                r[(h & 7) | ((h >> 4) & 8)] = None
        pc += 2
    return out

ANIM_CODES = (1, 2, 3, 4, 5, 9)               # codes d'animation des marches (1-5) et de la course (9)

def anim_table(blob, base, table):
    """code d'animation -> vitesse (une seule valeur constante attendue) ; None si la fonction n'en fixe pas"""
    res = {}
    for c in ANIM_CODES:
        v = anim_speeds(blob, base, u32(blob, table + 4 * c - base))
        assert len(v) <= 1 and None not in v, "vitesse d'animation non constante (code %d)" % c
        res[c] = v[0] if v else None
    return res

def check_speed(a9_old, a9_new, ov1_old, ov1_new, b1, factor):
    """preuve statique :
       - chaque case parcourue = pas x images = 65536 (une tuile) avant ET après, direction inchangée ;
       - images divisées par le facteur (minimum 2) ;
       - jambes : images x vitesse d'animation(code) identique à l'original pour la marche (8-15) et la course (88-91)."""
    t0, t1 = movement_table(a9_old), movement_table(a9_new)
    assert set(t0) == set(t1) and len(t0) == 28, len(t0)
    s0 = anim_table(ov1_old, b1, OV1_ANIM_TABLES[0]); s1 = anim_table(ov1_new, b1, OV1_ANIM_TABLES[0])
    assert s1[9] == 2 * s0[9] and all(s0[c] == s1[c] for c in ANIM_CODES[:-1]), "table d'animation : seul le code 9 (course) doit changer"
    u0 = anim_table(ov1_old, b1, OV1_ANIM_TABLES[1]); u1 = anim_table(ov1_new, b1, OV1_ANIM_TABLES[1])
    assert u1[9] == 2 * u0[9] and all(u0[c] == u1[c] for c in ANIM_CODES[:-1]), "2e table d'animation : seul le code 9 doit changer"
    changed = []; legs = []
    for i in sorted(t0):
        _, dr0, st0, fr0, k0 = t0[i]; _, dr1, st1, fr1, k1 = t1[i]
        assert st0 * fr0 == 65536 and st1 * fr1 == 65536, "pas non aligné sur la tuile (action %d)" % i
        assert dr0 == dr1, "direction modifiée (action %d)" % i
        assert k0 == k1 or 8 <= i <= 15, "code d'animation modifié (action %d)" % i
        if fr0 != fr1:
            assert fr1 == max(2, fr0 // factor), (i, fr0, fr1); changed.append((i, fr0, fr1))
        if 8 <= i <= 15 or 88 <= i <= 91:
            assert s0[k0] and s1[k1] and fr1 * s1[k1] == fr0 * s0[k0], "jambes non synchronisées (action %d)" % i
            legs.append(i)
    return changed, legs

def check_follow(a9_old, a9_new, ov1_old, ov1_new, b1, factor):
    """les numéros d'actions du Pokémon qui suit pointent vers une action de même direction et de la bonne durée"""
    t0, t1 = movement_table(a9_old), movement_table(a9_new); n = 0
    for blob, a, sz, old, new, kind in FOLLOW_SPEED[factor]:
        mem0, mem1, base = (a9_old, a9_new, 0x2000000) if blob == "arm9" else (ov1_old, ov1_new, b1)
        rd = (lambda m, x: m[x - base]) if sz == 1 else (lambda m, x: u32(m, x - base))
        for j, (o, nw) in enumerate(zip(old, new)):
            assert rd(mem0, a + sz * j) == o and rd(mem1, a + sz * j) == nw, "table de suivi inattendue à %x" % a
            if sz == 1: assert mem0[a - base + 1] == 0x20 and mem1[a - base + 1] == 0x20   # movs r0,#imm
            assert o in t0 and nw in t1 and t0[o][1] == t1[nw][1], "direction différente (%x)" % a
            want = max(2, t0[o][3] // factor) if kind == "acc" else t0[o][3]
            assert t1[nw][3] == want, "durée inattendue (%x : action %d -> %d)" % (a, o, nw)
            n += 1
    return n

def thumb_bl_callers(a9, lo, hi):
    """appels BL (Thumb) de l'ARM9 vers [lo, hi)"""
    res = []; n = len(a9) - 3
    for o in range(0, n, 2):
        if (a9[o + 1] & 0xF8) == 0xF0 and (a9[o + 3] & 0xF8) == 0xF8:
            h1 = a9[o] | a9[o + 1] << 8; h2 = a9[o + 2] | a9[o + 3] << 8; off = h1 & 0x7FF
            if off & 0x400: off -= 0x800
            t = 0x2000000 + o + 4 + (off << 12) + ((h2 & 0x7FF) << 1)
            if lo <= t < hi: res.append((0x2000000 + o, t))
    return res

def check_text(a9_old, a9_new):
    """l'ancienne fonction remplacée par FastLoop n'avait qu'un appelant (neutralisé) ; seul RunTextPrinter appelle FastLoop"""
    assert thumb_bl_callers(a9_old, FASTLOOP_LO, FASTLOOP_HI) == [(0x20022CE, 0x20021A0)], "appelants inattendus (origine)"
    assert thumb_bl_callers(a9_new, FASTLOOP_LO, FASTLOOP_HI) == [(0x2020312, 0x20021A0)], "appelants inattendus (patch)"
    lit = FASTLOOP_HI - 4
    assert u32(a9_new, lit - 0x2000000) == 0x21118A4
    return True

# ----------------------------------------------------------------------------------------------
def patch_blob(rom, name, edits_by_addr, base):
    """recompresse l'ARM9 ou un overlay à la taille exacte d'origine avec les octets modifiés ; renvoie (début, fin) dans la ROM"""
    if name == "arm9": s, e = rom.arm9_off, rom.arm9_off + rom.arm9_size
    else: s, e, _ = rom.overlay(int(name[2:]))
    comp = bytes(rom.d[s:e]); dec0 = blz_decompress(comp)
    exp = bytearray(dec0)
    for a, new in edits_by_addr.items():
        exp[a - base] = new
    # v5 : le début de l'ARM9 n'est pas compressé (préfixe brut) : ses octets sont écrits tels quels, à la même place
    n = len(comp); raw = n - (struct.unpack_from("<I", comp, n - 8)[0] & 0xFFFFFF)
    pre = bytearray(comp); packed = {}
    for a, v in edits_by_addr.items():
        if a - base < raw: pre[a - base] = v
        else: packed[a - base] = v
    pre = bytes(pre)
    out = blz_patch(pre, packed) if packed else pre
    assert len(out) == len(comp) and len(out) % 4 == 0
    assert out[-8:] == comp[-8:], "pied de page BLZ modifié"
    assert out[:raw] == pre[:raw], "préfixe brut modifié"
    dec1 = blz_decompress(out)
    assert dec1 == bytes(exp), "décompression différente de l'attendu"
    w, l = inplace_ok(out); w0, l0 = inplace_ok(comp)
    assert w <= l, "décompression en place impossible"
    rom.d[s:e] = out
    return dec0, dec1

def main():
    ap = argparse.ArgumentParser(add_help=True, description="Patch Pokémon Or HeartGold (FR)")
    ap.add_argument("--seed", help="graine (par défaut : tirée au hasard à chaque lancement)")
    ap.add_argument("--shiny", default="1/32", help="1/8192, 1/256, 1/64, 1/32, 1/16, 1/4 ou tous [1/32]")
    ap.add_argument("--palettes", default="perso", help="perso (défaut) ou normal")
    ap.add_argument("--legendaires", action="store_true", help="légendaires/fabuleux possibles (rencontres et dresseurs)")
    ap.add_argument("--dresseurs", default="aleatoire", help="aleatoire (défaut) ou normal")
    ap.add_argument("--difficulte", default="moyen", help="facile, moyen, difficile ou un pourcentage (ex. 150)")
    ap.add_argument("--vitesse", default="1", help="1, 2 ou 4")
    ap.add_argument("--texte", default="appui", help="appui (défaut : A/B affiche le reste de la boîte d'un coup) ou normal")
    args = ap.parse_args()

    rate = args.shiny.strip().lower().replace("sur", "/")
    if rate in ("100", "100%", "tout", "toutes"): rate = "tous"
    if rate not in ("1/8192", "1/256", "1/64", "1/32", "1/16", "1/4", "tous"):
        print("Taux inconnu. Choix : 1/8192, 1/256, 1/64, 1/32, 1/16, 1/4, tous"); sys.exit(1)
    pal = args.palettes.strip().lower()
    if pal not in ("perso", "normal"): print("--palettes : perso ou normal"); sys.exit(1)
    dres = args.dresseurs.strip().lower()
    if dres not in ("aleatoire", "normal"): print("--dresseurs : aleatoire ou normal"); sys.exit(1)
    diff = args.difficulte.strip().lower(); MULT = {"facile": 0.75, "moyen": 1.0, "difficile": 1.25}
    if diff in MULT: mult = MULT[diff]
    else:
        try:
            mult = float(diff.rstrip("%")) / 100.0; assert 0.1 <= mult <= 3.0
        except Exception:
            print("Difficulté inconnue. Choix : facile, moyen, difficile (ou un pourcentage entre 10 et 300)"); sys.exit(1)
    vit = args.vitesse.strip().lower().lstrip("x")
    if vit not in ("1", "2", "4"): print("--vitesse : 1, 2 ou 4"); sys.exit(1)
    texte = args.texte.strip().lower()
    if texte not in ("normal", "appui"): print("--texte : appui ou normal"); sys.exit(1)

    here = os.path.dirname(os.path.abspath(__file__)); src = os.path.join(here, ROMNAME)
    if not os.path.isfile(src):
        cands = [os.path.join(here, f) for f in os.listdir(here) if f.lower().endswith(".nds")]
        for c in cands:
            with open(c, "rb") as f:
                if f.read(0x10)[0x0C:0x10] == GAMECODE: src = c; break
        else: print("ROM HeartGold (France) introuvable dans ce dossier."); sys.exit(1)
    with open(src, "rb") as f: data = bytearray(f.read())
    if len(data) != EXP_LEN or bytes(data[0x0C:0x10]) != GAMECODE or bytes(data[0:10]) != b"POKEMON HG":
        print("Ce n'est pas Pokémon Or HeartGold (version française, code IPKF). Abandon."); sys.exit(1)
    rom = Rom(data)
    for name in ("a/0/3/7", "a/2/5/2", "a/0/5/5", "a/0/5/6", "a/0/0/4", "data/mushi/mushi_encount.bin"):
        s, e = rom.files[name]
        if crc(data, s, e) != CRC[name]: print("La ROM source ne correspond pas à l'originale attendue (%s). Abandon." % name); sys.exit(1)
    if crc(data, rom.arm9_off, rom.arm9_off + rom.arm9_size) != CRC["arm9"]: print("ARM9 inattendu. Abandon."); sys.exit(1)
    o80 = rom.overlay(80)
    if crc(data, o80[0], o80[1]) != CRC["ov80"]: print("Overlay 80 inattendu. Abandon."); sys.exit(1)
    o1 = rom.overlay(1)
    if crc(data, o1[0], o1[1]) != CRC["ov1"]: print("Overlay 1 inattendu. Abandon."); sys.exit(1)
    hdr0 = bytes(data[:0x200])

    seed = args.seed or secrets.token_hex(3)
    pool = [s for s in range(1, MAXSP + 1) if args.legendaires or s not in LEG]
    n_enc = randomize_encounters(rom, random.Random(seed + "|rencontres"), pool)
    n_hb = randomize_headbutt(rom, random.Random(seed + "|arbres"), pool)
    n_bc = randomize_contest(rom, random.Random(seed + "|concours"), pool)
    n_tr = randomize_trainers(rom, random.Random(seed + "|dresseurs"), pool) if dres == "aleatoire" else 0
    n_lv = scale_trainers(rom, mult) if mult != 1.0 else 0
    n_pal = apply_palettes(rom) if pal == "perso" else 0
    n_fol = apply_followers(rom) if pal == "perso" else 0

    # --- ARM9 / overlay 80 : octets modifiés dans l'image décompressée, recompression à la taille exacte
    ed9 = {}; ed80 = {}; ed1 = {}
    if rate != "1/8192":
        for nm, a, new, old in shiny_edits(rate):
            add_bytes(ed9 if nm == "arm9" else ed80, a, old, new)
    a9_old = blz_decompress(bytes(data[rom.arm9_off:rom.arm9_off + rom.arm9_size]))
    b1 = o1[2]; ov1_old = blz_decompress(bytes(data[o1[0]:o1[1]]))
    if texte == "appui":
        for a, old, new in TEXT: add_bytes(ed9, a, bytes.fromhex(old), bytes.fromhex(new))
    if vit != "1":
        v = int(vit)
        for a, o, n in SPEED[v]:                                   # v4 : marche lente (4-7) et course (88-91) seulement
            if not (LEGS_LO <= a < LEGS_HI): add_bytes(ed9, a, bytes([o]), bytes([n]))
        add_bytes(ed9, LEGS_LO, bytes.fromhex(LEGS_OLD), legs_bytes(v))   # marche (8-15) : images + jambes
        for blob, a, sz, old, new, kind in FOLLOW_SPEED[v]:
            ob = b"".join(x.to_bytes(sz, "little") for x in old); nb = b"".join(x.to_bytes(sz, "little") for x in new)
            add_bytes(ed9 if blob == "arm9" else ed1, a, ob, nb)
        for a, old, new in RUN_ANIM: add_bytes(ed1, a, bytes.fromhex(old), bytes.fromhex(new))
        add_bytes(ed1, FOLLOW_CODE[0], bytes.fromhex(FOLLOW_CODE[1]), bytes.fromhex(FOLLOW_CODE[2]))
    dec9 = a9_old
    if ed9:
        for a, (n, o) in ed9.items(): assert a9_old[a - 0x2000000] == o, "octet ARM9 inattendu à %x" % a
        d0, dec9 = patch_blob(rom, "arm9", {a: n for a, (n, o) in ed9.items()}, 0x2000000)
        assert [i for i in range(len(d0)) if d0[i] != dec9[i]] == sorted(a - 0x2000000 for a, (n, o) in ed9.items() if n != o), "octets modifiés inattendus"
    if ed80:
        b80 = o80[2]; c80 = blz_decompress(bytes(data[o80[0]:o80[1]]))
        for a, (n, o) in ed80.items(): assert c80[a - b80] == o, "octet ov80 inattendu à %x" % a
        patch_blob(rom, "ov80", {a: n for a, (n, o) in ed80.items()}, b80)
    ov1_new = ov1_old
    if ed1:
        for a, (n, o) in ed1.items(): assert ov1_old[a - b1] == o, "octet ov1 inattendu à %x" % a
        d0, ov1_new = patch_blob(rom, "ov1", {a: n for a, (n, o) in ed1.items()}, b1)
        assert [i for i in range(len(d0)) if d0[i] != ov1_new[i]] == sorted(a - b1 for a, (n, o) in ed1.items() if n != o), "octets ov1 modifiés inattendus"
    speed_log = []; legs_log = []; n_follow = 0
    if vit != "1":
        speed_log, legs_log = check_speed(a9_old, dec9, ov1_old, ov1_new, b1, int(vit))
        n_follow = check_follow(a9_old, dec9, ov1_old, ov1_new, b1, int(vit))
    if texte == "appui":
        check_text(a9_old, dec9)
    shiny_bad = None
    if rate != "1/8192":
        shiny_bad = selftest_shiny(dec9, rate, seed)
        assert shiny_bad == 0, "autotest shiny échoué"
    assert bytes(data[:0x200]) == hdr0, "en-tête modifié"

    label = rate.replace("/", "sur")
    name = "HeartGold_%s_shiny-%s%s%s%s%s%s%s.nds" % (seed, label, "_legendaires" if args.legendaires else "",
        "_dresseurs-alea" if dres == "aleatoire" else "", "" if mult == 1.0 else "_diff" + diff.rstrip("%"),
        "" if vit == "1" else "_vitesse-x" + vit, "_palettes-normal" if pal == "normal" else "", "_texte-appui" if texte == "appui" else "")
    out = os.path.join(here, name)
    with open(out, "wb") as f: f.write(data)
    print("OK -> " + out)
    print("Graine : %s  (relance avec --seed %s pour retrouver exactement cette ROM)" % (seed, seed))
    print("Shiny : %s (%s) | palettes : %s (%d couleurs au combat, %d sur les sprites de suivi) | légendaires : %s" % (rate, "ROM d'origine pour le shiny" if rate == "1/8192" else "blocages anti-shiny retirés, autotest ok", pal, n_pal, n_fol, "oui" if args.legendaires else "non"))
    print("Rencontres modifiées : %d cases | arbres : %d | Concours : %d" % (n_enc, n_hb, n_bc))
    print("Dresseurs : %s (%d Pokémon randomisés) | difficulté : %s (x%.2f, %d niveaux modifiés)" % (dres, n_tr, diff, mult, n_lv))
    print("Vitesse : x%s%s" % (vit, "" if vit == "1" else " (%d actions de marche modifiées, pas x images = 1 tuile vérifié)" % len(speed_log)))
    if vit != "1":
        print("  Marche, marche lente et course (B) accélérées ; vélo inchangé.")
        print("  Jambes synchronisées (images x vitesse d'animation = origine) pour %d actions (marche et course) ; marche lente : jambes inchangées." % len(legs_log))
        print("  Pokémon qui suit : %d numéros d'actions redirigés (direction et durée vérifiées) + animation adaptée (overlay 1)." % n_follow)
    print("Texte : %s" % ("appui (A/B affiche le reste de la boîte d'un coup ; appelants vérifiés)" if texte == "appui" else "normal (d'origine)"))

if __name__ == "__main__":
    main()

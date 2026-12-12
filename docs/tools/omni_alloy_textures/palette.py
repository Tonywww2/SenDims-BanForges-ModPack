"""Native item palettes, ordered from the outer contour to a small glint.
Metals share reflection colours. Organic and magical surfaces retain their own shadows.
"""
from core import hx

# A shared base metal can appear at several points of one processing route.
SWATCHES = {
    "graphite dense char ink soulb": "222028 34323b 514e58 70717b 9a9ea4 c6cdc9",
    "deep": "153039 245063 287089 398f9d 61a7ae acdbd3",
    "blue gasket": "253655 324566 465e91 608ac0 91b9df d0e7f4",
    "iron ironm ironb ironi knife steelw": "383538 5e5a5d 77757b a1a2a6 d2d4d3 fffef7",
    "steel ciron lead mesh": "303241 474c5c 646d7a 838e98 b0bbc1 e2e8e8",
    "basalt gravel": "38303c 55505c 706e77 89868c a4a0a5 c0bfc1",
    "nsteel": "343747 4f5567 6e778c 939fae b5c2c9 e6ede6",
    "boron slate": "2c2a38 414253 595e75 777f99 9a9fb1 d3d5de",
    "nether": "271c1f 423135 544149 745760 977982 c7a399",
    "soot coal bitumen": "282127 3d3032 55403a 725443 936950 be9469",
    "slag": "37242a 523431 76483c 955c47 b87b56 e4af7b",
    "brass brassg": "4d2d21 855126 a76c28 d09335 f0bd58 ffdf8a",
    "gold amb goldb horse orderd": "752802 9c4b06 dc9613 f7c426 fdf55f fffcd2",
    "copper": "6d3421 95432a b75536 dd724a fc9982 fcc2ac",
    "calloy": "682c2e 8d3b3b b35144 d76954 f99076 ffc59c",
    "glass": "2e597d 4c79aa 6fa1cf 93c3e9 c2e3f4 eff9ff",
    "cryo ncry hyd": "324868 486484 688ca9 8fbdd3 b7d9e5 e0f3f7",
    "menril": "223959 305887 367dab 5faeca 90d8eb cef5f5",
    "ice frostm": "30567a 4677a4 6a9fcd 95c6e0 c6e8f1 effcff",
    "frost snow salt crys plast dglass": "495d76 698698 94b0bd b9d4dc ddf1ef fcfdf4",
    "pearl slurry core proud": "37344f 5e5475 7d75ac a99cd9 d7cbf3 fff8ef",
    "rose elem petal1 helium": "722453 983064 c54a83 e775a3 ffaaba ffe4dc",
    "amethyst rune ameth fluix star": "482f77 603e97 7956ba 9f79df cfa0f3 fecbe6",
    "poison": "441953 5c276d 783490 9346ac b86ad7 f4bafa",
    "mint brewc spore soul track": "13443f 1d625f 24877d 3cb4a2 78ded0 ccfff2",
    "leaf culture memb": "293e1c 435c26 658331 86ac46 b2d36d e6fba7",
    "paste": "454232 66623a 8e864e b6ad65 d7d98b f4f5be",
    "lime rad isoA xp": "354619 596d1e 799a22 9dc333 cde958 f9ffa6",
    "moss kelp": "26331c 304c20 446722 588734 8bb64f cad66a",
    "slime terra": "1e4324 37682a 519745 70bb55 a2da73 d8f29b",
    "naq biocr ore chem": "133e3b 16604e 228969 3ab888 78dfa6 c4f8ce",
    "fuel": "3a3928 555739 727947 959e5b b8c87c def0b7",
    "paper liner latex": "605044 8e7561 b69976 dabd8e f1dfb4 fff3ce",
    "tofu lrock ceram gemd quartz": "675142 92755d b7a281 d8c8a9 e9dfc5 fff6df",
    "wax": "753b18 a85211 d77818 f39e24 fbd255 fff399",
    "oil resin amber honey enz brew": "672a12 9e4106 c9600a e88b15 fcc343 ffee87",
    "cook wood cork handle ksheath": "55281e 82411e ab5e2c d68940 eead59 ffdc8c",
    "redh ignem glow heat ember": "682028 9b2f19 c9491a f36b1c ffa638 fffe89",
    "redst seal laser": "511529 891221 b62221 db432b fc6941 ffb58e",
}
PALETTES = {name: tuple(hx(s) for s in steps.split())
            for family, steps in SWATCHES.items() for name in family.split()}

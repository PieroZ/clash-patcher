"""Zrodlo asemblerowe poprawki "Krolowa: nastroj" (QueenMood queen_mood, zakladka "Krolowa").

Uruchomienie asembluje kazda postac ("new" i "poor") kazdego miejsca kodu dla kilku zestawow wartosci,
porownuje wynik z szablonami zapisanymi nizej (EXPECTED - ten sam slownik jest wklejony do
clash_patcher/exe/profiles/dos_pl.py jako _QUEEN_MOOD_SITES) i wypisuje szablony; zmiana kodu bez zmiany
tabeli konczy sie bledem. Z argumentem (sciezka do CLASH.EXE) sprawdza dodatkowo na pliku: oryginalne
bajty (postacie "orig" dla progu potomka 9, progu odejscia 1), brak wpisow relokacji w zmienianych
zakresach i celujacych w nie, brak skoku/wolania w sekcji kodu do tych zakresow.
Tokeny szablonu: {h} prog potomka, {l} prog odejscia, {f} dolna granica odmowy (l albo l + 1),
{p} / {r} / {a} krok nastroju po zaplaconej zachciance / po odmowie / u komputera.
Wymaga: pip install keystone-engine
"""
import importlib.util
import os
import struct
import sys

from keystone import KS_ARCH_X86, KS_MODE_32, Ks

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Plik wersji DOS: offset w pliku = adres w pamieci + 0x39400 (sekcja kodu od 0x49400).
CODE_DELTA = 0x39400
CODE_START, CODE_END = 0x49400, 0x49400 + 0xF241A    # rozmiar obiektu kodu z naglowka LE oryginalu


def mem(off):
    return off - CODE_DELTA


def load(name):
    """Modul z clash_patcher/exe wczytany z pliku (bez importu pakietu, ktory ciagnie caly program)."""
    path = os.path.join(ROOT, "clash_patcher", "exe", name + ".py")
    spec = importlib.util.spec_from_file_location("_mood_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


# Oczekiwany wynik: nazwa miejsca -> (offset w pliku, {postac: szablon}). {x} = jeden bajt.
EXPECTED = {
    "heir":     (0xA491E, {"orig": "83f8{h} 0f85ef000000"}),
    "leave":    (0xA4A2E, {"orig": "83f8{l} 0f8518020000"}),
    "decision": (0xA4CED, {"orig": "85c0 744e", "poor": "85c0 7448"}),
    "pay_a":    (0xA4D17, {"orig": "01d0 0fbe8083280200 83f8{h} 7d18 8b15",
                           "new": "01c2 8a8283280200 04{p} 3c{h} 7e0e eb0a"}),
    "pay_b":    (0xA4D31, {"orig": "8f050000 01d0 fe8083280200",
                           "new": "b0{h} 888283280200 90909090",
                           "poor": "b0{h} 888283280200 85d27402"}),
    "refuse_a": (0xA4D4E, {"orig": "01d0 0fbe8083280200 83f8{f} 7e18 8b15",
                           "new": "01c2 8a8283280200 3c{f} 7e1a 2c{r} eb0a"}),
    "refuse_b": (0xA4D68, {"orig": "8f050000 01d0 fe8883280200",
                           "new": "3c{f} 7d02 b0{f} 888283280200"}),
    "ai_a":     (0xA4DCC, {"orig": "01d0 0fbe8083280200 83f8{h} 7d18 8b15",
                           "new": "01c2 8a8283280200 04{a} 3c{h} 7e0e eb0a"}),
    "ai_b":     (0xA4DE6, {"orig": "8f050000 01d0 fe8083280200",
                           "new": "b0{h} 888283280200 90909090"}),
    "tail":     (0x9BFC4, {"orig": "898534ffffff 8b8534ffffff",
                           "poor": "8b55f0 909090909090909090"}),
}

# Zrodlo: (miejsce, postac) -> instrukcje po kolei (nowy kod; "orig" to bajty oryginalu).
ASM = {
    ("pay_a", "new"): ["add edx, eax", "mov al, byte ptr [edx+0x22883]", "add al, {p}", "cmp al, {h}",
                       f"jle {mem(0xA4D33):#x}", f"jmp {mem(0xA4D31):#x}"],
    ("pay_b", "new"): ["mov al, {h}", "mov byte ptr [edx+0x22883], al"] + ["nop"] * 4,
    ("pay_b", "poor"): ["mov al, {h}", "mov byte ptr [edx+0x22883], al", "test edx, edx",
                        f"je {mem(0xA4D3F):#x}"],
    ("refuse_a", "new"): ["add edx, eax", "mov al, byte ptr [edx+0x22883]", "cmp al, {f}",
                          f"jle {mem(0xA4D74):#x}", "sub al, {r}", f"jmp {mem(0xA4D68):#x}"],
    ("refuse_b", "new"): ["cmp al, {f}", f"jge {mem(0xA4D6E):#x}", "mov al, {f}",
                          "mov byte ptr [edx+0x22883], al"],
    ("ai_a", "new"): ["add edx, eax", "mov al, byte ptr [edx+0x22883]", "add al, {a}", "cmp al, {h}",
                      f"jle {mem(0xA4DE8):#x}", f"jmp {mem(0xA4DE6):#x}"],
    ("ai_b", "new"): ["mov al, {h}", "mov byte ptr [edx+0x22883], al"] + ["nop"] * 4,
    ("decision", "poor"): ["test eax, eax", f"je {mem(0xA4D39):#x}"],
    ("tail", "poor"): ["mov edx, dword ptr [ebp-0x10]"] + ["nop"] * 9,
}

# Oryginalne bajty miejsc (prog potomka 9, prog odejscia 1, granica odmowy 1) - z prawdziwego pliku.
ORIGINAL = {
    "heir": "83f809 0f85ef000000",
    "leave": "83f801 0f8518020000",
    "decision": "85c0 744e",
    "pay_a": "01d0 0fbe8083280200 83f809 7d18 8b15",
    "pay_b": "8f050000 01d0 fe8083280200",
    "refuse_a": "01d0 0fbe8083280200 83f801 7e18 8b15",
    "refuse_b": "8f050000 01d0 fe8883280200",
    "ai_a": "01d0 0fbe8083280200 83f809 7d18 8b15",
    "ai_b": "8f050000 01d0 fe8083280200",
    "tail": "898534ffffff 8b8534ffffff",
}

# Zestawy wartosci do budowania (h, p, r, a, f).
SAMPLES = (dict(h=9, p=1, r=1, a=1, f=1), dict(h=7, p=3, r=2, a=0, f=2), dict(h=2, p=8, r=8, a=8, f=1),
           dict(h=5, p=0, r=0, a=0, f=3))


def asm(lines, at, values):
    """Instrukcje po kolei od offsetu `at` w pliku, kazda pod swoim adresem."""
    out = b""
    for line in lines:
        out += bytes(ks.asm(line.format(**values), mem(at + len(out)))[0])
    return out


def build():
    """Asembluje wszystkie postacie dla kilku zestawow wartosci i porownuje z EXPECTED."""
    bt = load("queen_mood").ByteTemplate
    for name, (off, forms) in EXPECTED.items():
        sizes = {bt(t).size for t in forms.values()}
        assert len(sizes) == 1, f"{name}: postacie maja rozne rozmiary {sizes}"
        for form, tpl in forms.items():
            template = bt(tpl)
            if form == "orig":
                assert template.build(h=9, l=1, f=1) == bytes.fromhex(ORIGINAL[name]), name
                continue
            for values in SAMPLES:
                got = asm(ASM[name, form], off, values)
                want = template.build(**values)
                assert got == want, f"{name}/{form} {values}: {got.hex()} != {want.hex()}"
    return EXPECTED


def check_file(path):
    """Na prawdziwym pliku gry: oryginalne bajty, brak wpisow relokacji i skokow w zmienianych zakresach."""
    LeFixups = load("lefixups").LeFixups
    bt = load("queen_mood").ByteTemplate
    data = open(path, "rb").read()
    fix = LeFixups(data)
    assert fix.error is None, fix.error
    whole, tokens = [], []
    for name, (off, forms) in EXPECTED.items():
        template = bt(forms["orig"])
        got = data[off:off + template.size]
        assert got == bytes.fromhex(ORIGINAL[name]), f"inne bajty pod 0x{off:X} ({name})"
        assert template.match(got) is not None, f"szablon orig nie pasuje pod 0x{off:X} ({name})"
        assert fix.sources_in(data, off, off + template.size) == [], f"wpis relokacji w 0x{off:X} ({name})"
        if name in ("heir", "leave"):       # zmienia sie tylko bajt progu (jedyny token)
            at = off + template.parts.index(template.tokens[0])
            tokens.append((at, at + 1))
        else:
            whole.append((off, off + template.size))
    ranges = whole + tokens
    records = 0
    for page in range(1, fix.pages + 1):              # wpisy relokacji celujace w zakresy
        for rec in fix.records(data, page):
            records += 1
            if rec["obj"] == 1 and rec["target"] is not None:
                t = CODE_START + rec["target"]
                assert not any(lo <= t < hi for lo, hi in ranges), f"wpis 0x{rec['at']:X} celuje w 0x{t:X}"
    # kazdy bajt sekcji kodu czytany jako poczatek skoku/wolania (nadzbior prawdziwych instrukcji)
    for a in range(CODE_START, CODE_END - 1):
        b = data[a]
        if b in (0xE8, 0xE9):
            t = a + 5 + struct.unpack_from("<i", data, a + 1)[0]
        elif b == 0x0F and 0x80 <= data[a + 1] <= 0x8F:
            t = a + 6 + struct.unpack_from("<i", data, a + 2)[0]
        elif b == 0xEB or 0x70 <= b <= 0x7F or 0xE0 <= b <= 0xE3:
            t = a + 2 + struct.unpack_from("<b", data, a + 1)[0]
        else:
            continue
        assert not any(lo <= t < hi for lo, hi in ranges), f"0x{a:X} skacze do 0x{t:X}"
    print(f"{path}: bajty zgodne, brak wpisow relokacji i skokow w {len(ranges)} zakresach "
          f"({records} wpisow relokacji)")


if __name__ == "__main__":
    for name, (off, forms) in build().items():
        for form, tpl in forms.items():
            print(f"{name} 0x{off:X} {form}: {tpl!r}")
    for path in sys.argv[1:]:
        check_file(path)

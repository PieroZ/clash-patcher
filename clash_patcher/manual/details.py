"""Szczegoly techniczne znalezisk: HTML do okienka pod ikona "i"."""
from clash_patcher.exe.gamedata import GIFT_EFFECTS, UNIT_NAMES
from clash_patcher.exe.gifts import GiftAmounts
from clash_patcher.manual.text import (
    SRC_MISSIONS, TEMPLE_MISSION_ROWS, TITLE_TEMPLE_MISSION, TITLE_TIREDNESS_ADD)
from clash_patcher.plural import places_locative


# `details` znaleziska to fragment HTML pokazywany w osobnym oknie po nacisnieciu ikony "i".
# Trafia tu to, co przy zwyklym korzystaniu z programu jest szumem: offsety w pliku, instrukcje
# i to, skad informacja pochodzi. Funkcje gry opisujemy tym, co robia, i offsetem w pliku, bez
# nazw, bo nazwy nic czytelnikowi nie mowia. Opis obok pola ma zostac krotki i mowic przede
# wszystkim, co ustawienie zmienia w grze.
#
# Wartoscia moze byc gotowy tekst albo funkcja f(znalezisko) -> tekst. Druga postac pozwala
# wypisac offsety samego znaleziska zamiast powtarzac je w tekscie, dzieki czemu wersja DOS
# i Windows moga korzystac z tego samego opisu.

_TBL = "<table border='1' cellpadding='4' cellspacing='0' width='100%'>"


def feature_details(ft):
    """Tekst okna szczegolow znaleziska ('' = znalezisko nie ma szczegolow)."""
    d = getattr(ft, "details", "")
    return d(ft) if callable(d) else (d or "")


def details_temple(ft):
    return (
        "<p>Z tej listy gra losuje jednostki daru <b>„nowy oddział”</b> (dar 0), tak samo "
        "w świątyni, w miejscu kultu i w zakopanym skarbie, bo wszystkie trzy trafiają w ten sam "
        "kod tworzący nowy oddział (zaczyna się pod <code>0x94AFF</code>). Powstaje oddział "
        "z 1–5 jednostek, a typ każdej z nich jest losowany osobno, więc typy mogą się w jednym "
        "oddziale powtarzać.</p>"
        "<p><b>Gdzie to jest w pliku</b></p>"
        + _TBL +
        "<tr><th align='left'>Co</th><th align='left'>Offset</th></tr>"
        f"<tr><td>lista: {ft.size} pozycji po 4 bajty, ID jednostki jako <code>int</code></td>"
        f"<td><code>0x{ft.offset:X}</code></td></tr>"
        "<tr><td>liczba losowanych pozycji: operand instrukcji <code>mov edx, N-1</code></td>"
        f"<td><code>0x{ft.count_instr.value_offset:X}</code></td></tr>"
        "</table>"
        "<p>W kodzie leży <b>N-1</b>, bo gra losuje liczbę od 0 do N-1; program pokazuje "
        "i zapisuje zwykłe N. Pozycje powyżej N zostają w pliku nietknięte, więc można je trzymać "
        "jako zapas i włączyć później, podnosząc „Losowane pozycje”.</p>"
        "<p><b>Kiedy ta lista nie działa</b></p>"
        f"<p>W misjach 3 i 7 obu kampanii gra sięga po osobną listę, czyli ustawienie "
        f"„{TITLE_TEMPLE_MISSION}” poniżej. Zmiany zrobione tutaj nie dotyczą tamtych czterech "
        "misji.</p>"
        "<p>Dwie świątynie mają ponadto skład daru wpisany na sztywno. Zawsze jest to taran "
        "i trzech budowniczych, niezależnie od obu list: w 3. misji kampanii chrześcijańskiej na polu "
        "(95, 16) i w 3. misji kampanii pogańskiej na polu (58, 77). Tej listy program nie "
        "udostępnia do zmiany.</p>"
    )


def details_temple_mission(cmp_offsets=()):
    """Buduje opis wariantu misyjnego; `cmp_offsets` = porownania w kodzie, jesli sa znane."""
    def build(ft):
        rows = "".join(
            f"<tr><td align='center'><code>{value}</code></td><td>{camp}</td>"
            f"<td align='center'>{shown}</td><td><code>{mapfile}</code></td><td>{goal}</td></tr>"
            for value, camp, shown, mapfile, goal in TEMPLE_MISSION_ROWS)
        code = ""
        if cmp_offsets:
            where = ", ".join(f"<code>0x{off:X}</code> (z {v})" for off, v in cmp_offsets)
            code = ("<p><b>Jak to wygląda w kodzie</b></p>"
                    f"<p>Cztery kolejne porównania pola <code>0x222F1</code> na początku kodu "
                    f"tworzącego nowy oddział (<code>0x94AFF</code>): {where}. "
                    "Trafienie któregokolwiek z nich "
                    "przestawia losowanie na tę listę; jeśli żadne nie trafi, gra bierze zwykłą "
                    "listę („Świątynia / miejsce kultu” powyżej).</p>")
        return (
            "<p>Gra ma dwie listy jednostek dla daru „nowy oddział” i wybiera między nimi "
            "<b>po numerze misji</b>, a nie po tym, czyja armia weszła do świątyni. Ta lista "
            "obowiązuje więc tak samo gracza, jak i komputer.</p>"
            "<p><b>Pole gry 0x222F1</b></p>"
            "<p>Trzyma numer misji kampanii <b>liczony od zera</b>: 0–9 to kampania "
            "chrześcijańska (mapy <code>k_*</code>), 10–19 pogańska (mapy <code>p_*</code>), "
            "a <code>-1</code> oznacza grę poza kampanią (potyczka albo gra wieloosobowa). "
            "Numer pokazywany graczowi to <code>numer % 10 + 1</code>, dlatego cztery wartości, "
            "na które patrzy gra, to misje 3 i 7 obu kampanii:</p>"
            + _TBL +
            "<tr><th align='left'>0x222F1</th><th align='left'>Kampania</th>"
            "<th align='left'>Misja</th><th align='left'>Mapa</th>"
            "<th align='left'>Cel misji</th></tr>"
            + rows +
            "</table>"
            + code +
            "<p><b>Gdzie to jest w pliku</b></p>"
            + _TBL +
            "<tr><th align='left'>Co</th><th align='left'>Offset</th></tr>"
            f"<tr><td>lista: {ft.size} pozycji po 4 bajty, ID jednostki jako <code>int</code></td>"
            f"<td><code>0x{ft.offset:X}</code></td></tr>"
            "<tr><td>liczba losowanych pozycji: operand instrukcji <code>mov edx, N-1</code></td>"
            f"<td><code>0x{ft.count_instr.value_offset:X}</code></td></tr>"
            "</table>"
            "<p><b>Pułapka przy tabelach darów</b></p>"
            "<p>W tych samych czterech misjach gracz-człowiek dostaje wyłącznie dar „nowy "
            "oddział” albo „brak efektu”: gra losuje w pętli, aż trafi na jeden z nich. Jeśli "
            "w tabeli darów gracza żaden osiągalny wpis nie ma daru 0 ani 15, pętla nigdy się nie "
            "skończy i gra się zawiesi, dlatego program nie pozwala zapisać takiego pliku.</p>"
            f"<p>{SRC_MISSIONS}</p>"
        )
    return build


DETAILS_GIFT_TABLES = (
    "<p><b>Budowa tabeli</b></p>"
    "<p>Każdy wpis to 24 bajty: <code>{i32 numer daru, i32 waga, i32 obrazek, 3 × wskaźnik na "
    "tekst (PL, EN, DE)}</code>, a lista kończy się wpisem z numerem daru <code>-1</code>. "
    "Cztery tabele leżą w pliku jedna za drugą, dlatego liczby wpisów nie da się zmienić bez "
    "przenoszenia tabel. Edytowalne są numer daru, waga i obrazek każdego istniejącego wpisu, "
    "a wpisy można przestawiać. Tekst idzie razem z wpisem wtedy, gdy teksty w tym pliku da "
    "się zapisać, bo zamiana wpisów to w pliku także zamiana ich wskaźników tekstów.</p>"
    "<p><b>Gdzie to jest w pliku</b></p>"
    "<p>Świątynia (gracz): <code>0x16203C</code> (16 wpisów), świątynia (komputer): "
    "<code>0x16233C</code> (14), miejsce kultu (gracz): <code>0x1621D4</code> (14), "
    "miejsce kultu (komputer): <code>0x1624A4</code> (12). Tabelę wybiera kod wejścia do "
    "świątyni (<code>0x95535</code>) po religii właściciela armii i po tym, czy gracz jest "
    "człowiekiem.</p>"
    "<p><b>Jak liczona jest szansa</b></p>"
    "<p>Losowanie (<code>0x9502C</code>) sumuje wagi wszystkich wpisów (S), bierze losową "
    "liczbę <code>r</code> od 0 do S-1 i wybiera pierwszy wpis, dla którego suma wag do niego "
    "włącznie jest ≥ r. <b>Oryginalny błąd:</b> <code>r = 0</code> zawsze trafia w pierwszy wpis, "
    "więc ma on o jedną szansę więcej, niż wynika z wagi, a ostatni o jedną mniej "
    "(<code>r</code> nigdy nie dochodzi do S). Kolumna „Szansa” liczy to dokładnie tym samym "
    "wzorem co gra.</p>"
    "<p><b>Numer daru a tekst</b></p>"
    "<p>Tekst należy do wpisu tabeli, a nie do numeru daru. Po zmianie samego efektu komunikat "
    "w grze zostaje stary. Dlatego ostatnia kolumna pokazuje, co gra naprawdę wypisze.</p>"
)


def details_gift_amounts(ft):
    rows = "".join(
        f"<tr><td align='center'>{a.gift:02d}</td><td>{GIFT_EFFECTS[a.gift][0]}</td>"
        f"<td>{a.label}</td><td align='center'>{a.lo}&nbsp;…&nbsp;{a.hi}</td>"
        f"<td><code>0x{a.instr.value_offset:X}</code></td></tr>"
        for a in sorted(ft.amounts, key=lambda a: (a.gift, a.key)))
    return (
        "<p>Gra nie trzyma tych liczb w żadnej tabeli. Są to <b>operandy instrukcji</b> "
        "w kodzie wykonującym dar (<code>0x950DB</code>: instrukcja wyboru z 16 przypadkami, "
        "po jednym na numer daru) i w kodzie tworzącym nowy oddział (<code>0x94AFF</code>). "
        "Dlatego jedna liczba obowiązuje naraz świątynie, miejsca kultu i zakopane skarby, "
        "a także gracza i komputer.</p>"
        "<p><b>Co dokładnie jest zmieniane</b></p>"
        + _TBL +
        "<tr><th align='left'>Dar</th><th align='left'>Efekt</th><th align='left'>Liczba</th>"
        "<th align='left'>Zakres</th><th align='left'>Offset</th></tr>"
        + rows +
        "</table>"
        "<p><b>Skąd takie zakresy</b></p>"
        "<ul>"
        "<li><b>Złoto</b>: kod pod <code>0x94CCE</code> tworzy oddział ze złotem po 100 sztuk "
        "na jednostkę, a oddział ma najwyżej 10 jednostek, więc powyżej 1000 reszta przepada.</li>"
        "<li><b>Morale</b> mieści się w 0–20, a <b>zdrowie</b> i <b>zmęczenie</b> w 0–100. "
        "Wartości spoza tych zakresów nic by nie dały, bo gra i tak przycina wynik.</li>"
        "<li><b>Nożyki</b> to liczba obrotów pętli dodającej doświadczenie. Trzy nożyki "
        "to jeden poziom, a najwyższy poziom to 3, więc 9 wystarcza na pełne doświadczenie.</li>"
        "</ul>"
        "<p><b>Dodawane czy wpisywane</b></p>"
        "<p>Część liczb gra <i>dodaje</i> do obecnej wartości (morale, zmęczenie daru 2 i 14), "
        "a część <i>wpisuje wprost</i> w pole jednostki (zdrowie i zmęczenie darów 4 i 5). "
        "Podpowiedź przy każdym polu mówi, który to przypadek.</p>"
        f"<p><b>Uwaga na zmęczenie.</b> Kod dodający zmęczenie (<code>0x61C1D</code> dla jednej "
        f"jednostki, <code>0x61CAF</code> dla całego oddziału) dodaje do bajtu ze znakiem "
        f"i dopiero potem przycina wynik do 0–100, więc dodanie więcej niż "
        f"{GiftAmounts.TIREDNESS_SAFE_ADD} przekręca bajt jednostkom, które są już zmęczone, "
        "i zamiast kary daje im zerowe zmęczenie. Ten sam błąd ma oryginalna KSIĘGA PLAG "
        f"z wartością +50. Poprawka „{TITLE_TIREDNESS_ADD}” na zakładce „Poprawki” to naprawia: "
        "po jej włączeniu zmęczenie dochodzi do 100 i się zatrzymuje, więc cały zakres tych "
        "pól działa tak, jak mówi liczba.</p>"
    )


def details_walls(ft):
    if ft.offset is None:
        where = (
            "<p>Adres tabeli w wersji Windows nie był sprawdzony na pliku, dlatego program szuka "
            "jej po bajtach rozpoznawczych, czyli trzech wytrzymałościach murów, które w obu wersjach "
            "gry są takie same (<code>AB 01 00 00 55 01 .. .. 00 01 .. ..</code>). Jeśli znajdzie "
            "więcej niż jedno takie miejsce, ustawienie zostaje wyłączone.</p>")
    else:
        turns = ", ".join(f"<code>0x{ft.turns_offset(ft.offset, l):X}</code>"
                          for l in sorted(ft.TECH_NEEDED))
        costs = ", ".join(f"<code>0x{ft.cost_offset(ft.offset, l):X}</code>"
                          for l in sorted(ft.TECH_NEEDED))
        where = (
            f"<p>Tabela zaczyna się w pliku pod <code>0x{ft.offset:X}</code>. Program zmienia "
            f"tylko cztery bajty: czas pod {turns} i koszt pod {costs}.</p>")
    return (
        "<p><b>Budowa tabeli</b></p>"
        "<p>Trzy wpisy po 4 bajty, po jednym na poziom muru: "
        "<code>{u16 wytrzymałość x256, u8 tury rozbudowy, u8 koszt rozbudowy}</code>. "
        "Wytrzymałość, czyli mnożnik obrażeń zadawanych murom w bitwie (427, 341, 256), "
        "nie jest zmieniana; służy programowi za znacznik rozpoznawczy tabeli.</p>"
        + where +
        "<p><b>Które bajty gra w ogóle czyta</b></p>"
        "<p>Przy rozbudowie z poziomu L kod rozbudowy murów (<code>0x70DD4</code>) czyta wpis "
        "L+1, a poziom muru jest zawsze mniejszy niż 2, więc gra czyta tylko tury i koszt "
        "wpisów 1 i 2. Tury i koszt wpisu 0 nie są czytane nigdy, bo nie da się „rozbudować do "
        "poziomu 0”. Poza tym jednym miejscem żadne inne nie rusza tych bajtów.</p>"
        "<p><b>Zakresy</b></p>"
        "<p>Koszt to bajt bez znaku, porównywany ze skarbcem zamku również bez znaku, więc całe "
        f"{ft.MIN_COST}–{ft.MAX_COST} działa poprawnie. Kod początku tury (<code>0x6F919</code>) "
        "zmniejsza licznik tur (bajt <code>+0x1AD</code> budynku) o 1 i podnosi "
        f"poziom muru, gdy dojdzie do zera. Dlatego minimum to {ft.MIN_TURNS} tura, a nie 0: "
        "przy zerze gra pobrałaby złoto, licznik nigdy by nie wystartował i mur nigdy by się nie "
        "podniósł.</p>"
        "<p><b>Bez zmiany tekstów</b></p>"
        "<p>Menu „Rozbuduj mury”, inaczej niż menu budowy, nie pokazuje ceny, więc nigdzie "
        "w grze nie zostaje stara liczba i nie trzeba poprawiać żadnego tekstu.</p>"
    )


def details_tiredness_gain(ft):
    rows = "".join(
        f"<tr><td>{label}</td><td><code>0x{ins.value_offset:X}</code></td></tr>"
        for ins, label in ft.sites)
    return (
        "<p><b>Co jest zmieniane</b></p>"
        "<p>Zmęczenie dodaje całemu oddziałowi funkcja od <code>0x61CAF</code>. "
        "W czterech miejscach przed jej wywołaniem stoi <code>mov edx, 10</code> "
        "(<code>BA 0A 00 00 00</code>); program zmienia tylko ten operand, we wszystkich miejscach "
        "na tę samą liczbę 0–10:</p>"
        + _TBL +
        "<tr><th align='left'>Miejsce</th><th align='left'>Offset operandu</th></tr>"
        + rows +
        "</table>"
        "<p><b>Dlaczego krok 0,1</b></p>"
        "<p>Gra liczy zmęczenie na liczbach całkowitych. Oryginalne +10 dzieli się przez 10, więc "
        "każdy krok mnożnika co 0,1 daje dokładną liczbę (0,3 → +3), bez zaokrąglania.</p>"
        "<p><b>Jak w oryginale</b></p>"
        "<p>Za turę skończoną z mniej niż 4 punktami akcji męczą się tylko jednostki gracza "
        "(komputera nie). Armia z dowódcą nigdy się nie męczy. Obie rzeczy działają tak samo jak "
        "w oryginale, program ich nie rusza. Zmęczenie +50 z daru KSIĘGA PLAG nie jest tu "
        "uwzględnione.</p>"
        "<p>Tylko wersja DOS.</p>"
    )


def details_foot_recovery(ft):
    names = ", ".join(UNIT_NAMES[t] for t in ft.unit_types)
    return (
        "<p><b>Które jednostki są piesze</b></p>"
        "<p>Gra nie ma takiej klasy. Program uznaje za piesze typy, których dźwięk ruchu w tabeli "
        "typów gry to kroki (<code>krok</code>, <code>krokh</code>, <code>krokb</code>): "
        f"{names}. Jazda, machiny, Czerw, Słoń, Skorpion i latające nie należą do nich.</p>"
        "<p><b>Gdzie to jest w pliku</b></p>"
        + _TBL +
        "<tr><th align='left'>Co</th><th align='left'>Offset</th></tr>"
        "<tr><td>kod sprawdzający, czy jednostka odpoczywała (70 bajtów)</td>"
        f"<td><code>0x{ft.code_offset:X}</code></td></tr>"
        "<tr><td>wywołanie w kodzie odpoczynku załogi (przekierowane)</td>"
        f"<td><code>0x{ft.call_offset:X}</code></td></tr>"
        "</table>"
        "<p><b>Jak to działa</b></p>"
        "<p>Na mapie kod początku tury oddziałów (<code>0x607F3</code>) woła funkcję dodającą "
        "zmęczenie (<code>0x61CAF</code>) z liczbą −20, ale tylko dla jednostek, które odpoczywały. "
        f"Sprawdza to kod pod <code>0x{ft.code_offset:X}</code>, używany tylko w tym wywołaniu. "
        "Nowy kod dla jednostki pieszej sam odejmuje wybraną liczbę i odpowiada „nie”, więc gra "
        "pomija własne −20; dla pozostałych odpowiada jak dawniej.</p>"
        "<p>W zamku i twierdzy kod odpoczynku załogi (<code>0x6FAFE</code>) woła funkcję dodającą "
        "zmęczenie jednej jednostce (<code>0x61C1D</code>) z liczbą −50. To "
        "wywołanie jest przekierowane do krótkiej procedury w tych samych 70 bajtach, która "
        "dla jednostek pieszych podmienia −50 i skacze do oryginalnej funkcji.</p>"
        "<p><b>Szablon kodu</b> (<code>NN</code> = 2 × krok, <code>ZZ</code> = −5 × krok jako "
        "bajt ze znakiem):</p>"
        "<pre>"
        "060764  test byte [eax+0x0D], 2     ; ruszała się w ostatniej turze?\n"
        "060768  jne  0x6077B                ; tak: bez odpoczynku\n"
        "06076A  call 0x60793                ; jednostka piesza? (CF = 1: tak)\n"
        "06076F  jae  0x6077E                ; nie: gra odejmuje 20 jak w oryginale\n"
        "060771  sub  byte [eax+0x0A], NN    ; piesza: własna liczba\n"
        "060775  jns  0x6077B\n"
        "060777  mov  byte [eax+0x0A], 0     ; poniżej zera -&gt; 0\n"
        "06077B  xor  eax, eax\n"
        "06077D  ret\n"
        "06077E  mov  eax, 1\n"
        "060783  ret\n"
        "060784  call 0x60793                ; wejście dla zamków i twierdz\n"
        "060789  jae  0x6078E\n"
        "06078B  push ZZ                     ; piesza: ZZ zamiast −50\n"
        "06078D  pop  edx\n"
        "06078E  jmp  0x61C1D                ; oryginalna funkcja dodająca zmęczenie\n"
        "060793  push ecx\n"
        "060794  push edx\n"
        "060795  movzx ecx, word [eax]       ; typ jednostki\n"
        "060798  cmp  ecx, 0x1F              ; złoto, chłopi, dowódcy: nie piesze\n"
        "06079B  jae  0x607A5\n"
        "06079D  mov  edx, 0x03B38E1F        ; bit n = typ n chodzi pieszo\n"
        "0607A2  bt   edx, ecx\n"
        "0607A5  pop  edx\n"
        "0607A6  pop  ecx\n"
        "0607A7  ret"
        "</pre>"
        "<p>Przy mnożniku 1,0 program wpisuje z powrotem oryginalne bajty. Dary, które zdejmują "
        "zmęczenie, są pojedynczymi zdarzeniami i zostają bez zmian.</p>"
        "<p><b>Uwaga przy 0,0</b></p>"
        "<p>Jednostka piesza ze zmęczeniem 100 nie ma punktów akcji, a w armii gracza bez "
        "dowódcy co turę traci też morale. Pomóc jej może tylko dar świątyni.</p>"
        "<p>Źródło poprawki: <code>tools/build_footrest_patch.py</code>. Tylko wersja DOS.</p>"
    )


def details_cost_min(ft):
    n = len(ft.minimums)
    mins = ", ".join(f"<code>0x{i.value_offset:X}</code>" for i in ft.minimums)
    min_label = ("wymagane minimum: operand warunku <code>cmp</code>" if n == 1 else
                 f"wymagane minimum: {n} × operand warunku <code>cmp</code>")
    many = ("" if n == 1 else
            f"<p>Warunek jest sprawdzany w {n} {places_locative(n)} kodu (gra pyta o to samo w kilku "
            "miejscach); program zapisuje we wszystkich tę samą liczbę.</p>")
    if ft.clamped:
        clamp = ("<p>W tej wersji gry odjęcie jest <b>przycinane</b>, bo gra sama pilnuje, żeby "
                 "jednostka nie zeszła poniżej zera punktów akcji, więc minimum mniejsze od "
                 "kosztu jest tu bezpieczne.</p>")
    else:
        clamp = ("<p>Gra <b>nie pilnuje tu zera</b>: jeśli ustawisz minimum mniejsze od kosztu, "
                 "jednostka z małą liczbą punktów akcji zejdzie poniżej zera, bajt się przekręci "
                 "i zamiast kary dostanie ok. 250 PA. Dlatego program ostrzega przy takim "
                 "ustawieniu.</p>")
    extra = ""
    if ft.key == "ap_join":
        extra = ("<p><b>Skutek uboczny</b></p>"
                 "<p>Tej samej funkcji gra używa przy budowaniu armii na starcie scenariusza, "
                 "dlatego koszt łączenia odejmuje punkty akcji także jednostkom startowym.</p>")
    return (
        "<p><b>Dwie różne liczby</b></p>"
        "<p><b>Koszt</b> to liczba odejmowana od punktów akcji każdej jednostki. "
        "<b>Wymagane minimum</b> to warunek sprawdzany, zanim gra w ogóle pozwoli na operację. "
        "W oryginale obie wynoszą 4, ale są to osobne liczby w osobnych miejscach kodu "
        "i można je ustawić różnie.</p>"
        "<p><b>Gdzie to jest w pliku</b></p>"
        + _TBL +
        "<tr><th align='left'>Co</th><th align='left'>Offset</th></tr>"
        "<tr><td>koszt: operand instrukcji, z której gra bierze tę liczbę</td>"
        f"<td><code>0x{ft.cost.value_offset:X}</code></td></tr>"
        f"<tr><td>{min_label}</td><td>{mins}</td></tr>"
        "</table>"
        + many +
        "<p><b>Co się dzieje przy zbyt małym minimum</b></p>"
        + clamp + extra +
        f"<p>Dopuszczalny zakres obu liczb: {ft.lo}–{ft.hi}.</p>"
    )


def details_codepatch(how=""):
    """Buduje opis poprawki kodu; `how` = o tym, jak poprawka jest zrobiona.

    `how` moze byc zwyklym tekstem jednego akapitu albo gotowym HTML-em (gdy zaczyna sie od
    znacznika) - wtedy wchodzi bez zmian, zeby zmiescic takze listingi bajtow w <pre>."""
    how_html = how if how.lstrip().startswith("<") else f"<p>{how}</p>"

    def build(ft):
        rows = "".join(
            f"<tr><td><code>0x{off:X}</code></td><td align='center'>{len(new)} B</td>"
            f"<td>{'wolne miejsce (w oryginale same zera)' if not any(orig) else 'bajty oryginalnego pliku'}</td>"
            "</tr>"
            for off, orig, new in ft.sites)
        return (
            "<p><b>Zmieniane miejsca w pliku</b></p>"
            + _TBL +
            "<tr><th align='left'>Offset</th><th align='left'>Długość</th>"
            "<th align='left'>Co tam jest w oryginale</th></tr>"
            + rows +
            "</table>"
            "<p>Przełącznik wpisuje nowe bajty albo przywraca oryginalne, zawsze wszystkie miejsca "
            "naraz. Przy wczytaniu pliku program sprawdza, czy każde z nich jest w tym samym "
            "stanie; jeśli nie, poprawka zostaje wyłączona, żeby nie nadpisać cudzych zmian.</p>"
            + (f"<p><b>Jak to jest zrobione</b></p>{how_html}" if how else "")
        )
    return build

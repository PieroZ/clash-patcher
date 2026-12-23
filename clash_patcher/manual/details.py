"""Szczegoly techniczne znalezisk: HTML do okienka pod ikona "i"."""
from clash_patcher.exe.gamedata import GIFT_EFFECTS, UNIT_NAMES
from clash_patcher.exe.gifts import GiftAmounts
from clash_patcher.manual.text import (
    QUEEN_FLIGHT_OUTCOMES, SRC_MISSIONS, TEMPLE_MISSION_ROWS, TITLE_TEMPLE_MISSION,
    TITLE_TIREDNESS_ADD)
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


def details_queen_strength(ft):
    ctx = ", ".join(f"<code>0x{off:X}</code>" for off, _ in ft.context)
    return (
        "<p><b>Gdzie to jest w pliku</b></p>"
        "<p>Królową prowadzi kod wołany na początku każdej tury gracza (<b>plik 0xA47A4</b>; "
        "w 7. misji kampanii chrześcijańskiej gra pomija go w całości). Gracz, który nie ma "
        "jeszcze królowej, dostaje propozycję dopiero wtedy, gdy jego siła królestwa przejdzie to "
        "porównanie:</p>"
        "<pre>"
        "0xA481C  A1 F4 45 07 00         mov  eax, [0x745F4]   ; numer gracza  &lt;- wpis relokacji\n"
        "0xA4821  E8 8F F6 FE FF         call 0x93EB5          ; siła królestwa\n"
        "0xA4826  3D E8 03 00 00         cmp  eax, 1000\n"
        "0xA482B  0F 8C D0 00 00 00      jl   0xA4901          ; mniej: w tej turze bez posła"
        "</pre>"
        f"<p>Program zmienia tylko operand porównania: 4 bajty pod "
        f"<code>0x{ft.instr.value_offset:X}</code>, liczbę ze znakiem (w oryginale "
        f"{ft.ORIGINAL}). Zakres w programie to {ft.MIN}–{ft.MAX}; przy 0 poseł przychodzi już "
        "w pierwszej turze gry. Przy wczytaniu pliku program sprawdza też bajty instrukcji wokół "
        f"({ctx}); jeśli wyglądają inaczej niż w oryginale, ustawienie zostaje wyłączone.</p>"
        "<p><b>Siła królestwa</b></p>"
        "<p>Liczy ją funkcja pod <code>0x93EB5</code>: suma wartości wszystkich zamków i twierdz "
        "gracza (funkcja pod <code>0x93DA3</code>: złoto w skarbcu + chłopi + 200 za szpital, "
        "400 za szkołę, 230 za kuźnię, 200 za koszary, 190 za warsztat + ceny wykupionych "
        "licencji), a do tego złoto i chłopi wiezieni w armiach gracza. Tej samej liczby gra "
        "używa także w innych miejscach, np. w regułach komputera; program zmienia wyłącznie "
        "próg posła.</p>"
        "<p><b>Komputer</b></p>"
        "<p>Komputer dostaje tę samą propozycję i zawsze ją przyjmuje, więc próg działa także na "
        "niego: przy niższym wcześniej ma królową, a z nią mniej więcej co 26 tur darmowego "
        "dowódcę.</p>"
        "<p>Opis siły królestwa pochodzi z rozpracowanego kodu gry obok tego projektu, listing "
        "odczytano wprost z pliku. Tylko wersja DOS.</p>"
    )


_QUEEN_RETRY_ORIG = (
    "0xA47D3  50 E8 39 4D FC FF 83 C4 04     push eax / call 0x69512 / add esp, 4   ; dziennik (wyłączony)\n"
    "0xA47DC  A1 EC 45 07 00                 mov  eax, [0x745EC]           ; &lt;- wpis relokacji\n"
    "0xA47E1  69 15 F4 45 07 00 8F 05 00 00  imul edx, [0x745F4], 0x58F    ; &lt;- wpis relokacji\n"
    "0xA47EB  01 D0                          add  eax, edx                 ; rekord gracza\n"
    "0xA47ED  0F BE 80 83 28 02 00           movsx eax, byte [eax+0x22883] ; stan\n"
    "0xA47F4  83 F8 FF                       cmp  eax, -1\n"
    "0xA47F7  0F 84 2B 06 00 00              je   0xA4E28                  ; „nigdy”: koniec\n"
    "0xA47FD  8B 15 EC 45 07 00              mov  edx, [0x745EC]           ; &lt;- wpis relokacji\n"
    "0xA4803  69 05 F4 45 07 00 8F 05 00 00  imul eax, [0x745F4], 0x58F    ; &lt;- wpis relokacji\n"
    "0xA480D  01 D0                          add  eax, edx                 ; rekord gracza drugi raz\n"
    "0xA480F  80 B8 83 28 02 00 00           cmp  byte [eax+0x22883], 0\n"
    "0xA4816  0F 85 EA 00 00 00              jne  0xA4906                  ; żonaty: nastrój, potomek, zachcianki\n"
    "0xA481C  ...                            siła królestwa, portret, filmik, okno propozycji\n"
    "0xA48E8  8B 15 EC 45 07 00              mov  edx, [0x745EC]           ; odmowa  &lt;- wpis relokacji\n"
    "0xA48EE  69 05 F4 45 07 00 8F 05 00 00  imul eax, [0x745F4], 0x58F    ; &lt;- wpis relokacji\n"
    "0xA48F8  01 D0                          add  eax, edx\n"
    "0xA48FA  C6 80 83 28 02 00 FF           mov  byte [eax+0x22883], 0xFF ; stan := -1\n"
    "0xA4901  E9 22 05 00 00                 jmp  0xA4E28                  ; koniec"
)

_QUEEN_RETRY_NEW = (
    "0xA47D3  EB 07                          jmp  0xA47DC                  ; dziennik pominięty\n"
    "0xA47D5  E9 2C 01 00 00                 jmp  0xA4906                  ; dla stanu 1..9 (cel loop niżej)\n"
    "0xA47DA  90 90\n"
    "0xA47DC  A1 EC 45 07 00                 mov  eax, [0x745EC]           ; bez zmian\n"
    "0xA47E1  69 15 F4 45 07 00 8F 05 00 00  imul edx, [0x745F4], 0x58F    ; bez zmian\n"
    "0xA47EB  01 C2                          add  edx, eax                 ; edx = rekord gracza, eax = świat\n"
    "0xA47ED  0F BE 8A 83 28 02 00           movsx ecx, byte [edx+0x22883] ; ecx = stan\n"
    "0xA47F4  41                             inc  ecx\n"
    "0xA47F5  0F 84 2D 06 00 00              je   0xA4E28                  ; stan -1: koniec, jak w oryginale\n"
    "0xA47FB  E2 D8                          loop 0xA47D5                  ; ecx = stan; różny od 0: 0xA4906\n"
    "0xA47FD  EB 0A                          jmp  0xA4809                  ; omija dwa dwordy wpisów relokacji\n"
    "0xA4809  8B 88 F6 22 02 00              mov  ecx, [eax+0x222F6]       ; cx = numer tury\n"
    "0xA480F  66 3B 8A 85 28 02 00           cmp  cx, [edx+0x22885]        ; tura następnej propozycji\n"
    "0xA4816  0F 82 E5 00 00 00              jb   0xA4901                  ; jeszcze nie pora: koniec\n"
    "0xA481C  ...                            dalej bez zmian\n"
    "0xA48E8  8B 1D EC 45 07 00              mov  ebx, [0x745EC]           ; odmowa: ebx = świat\n"
    "0xA48EE  EB 04                          jmp  0xA48F4                  ; omija dword wpisu relokacji\n"
    "0xA48F4  B8 NN NN NN NN                 mov  eax, N\n"
    "0xA48F9  EB C9                          jmp  0xA48C4                  ; końcówka zgody, bez „stan := 5”\n"
    "0xA48FB  90 (×6)\n"
    "0xA4901  E9 22 05 00 00                 jmp  0xA4E28                  ; bez zmian"
)

_QUEEN_RETRY_TAIL = (
    "0xA48C4  66 8B 9B F6 22 02 00           mov  bx, [ebx+0x222F6]        ; numer tury\n"
    "0xA48CB  01 C3                          add  ebx, eax                 ; + N (po zgodzie: + losowe 5–8)\n"
    "0xA48CD  ...                            eax = rekord gracza\n"
    "0xA48DF  66 89 98 85 28 02 00           mov  [eax+0x22885], bx        ; tura następnej propozycji\n"
    "0xA48E6  EB 19                          jmp  0xA4901"
)


def details_queen_retry(ft):
    rows = "".join(
        f"<tr><td><code>0x{off:X}</code></td><td align='center'>{len(orig)} B</td></tr>"
        for off, orig, _ in ft.sites)
    total = sum(len(orig) for _, orig, _ in ft.sites)
    soff, sorig, snew = ft.single
    one = next(soff + i for i, (a, b) in enumerate(zip(sorig, snew)) if a != b)
    return (
        "<p><b>Stan królowej</b></p>"
        "<p>Kod królowej (<b>plik 0xA47A4</b>) jest wołany na początku każdej tury gracza. Stan "
        "królowej leży w rekordzie gracza pod <code>+0x58B</code> (w kodzie "
        "<code>[rekord+0x22883]</code>): <code>0</code> = jeszcze nieżonaty, <code>-1</code> = "
        "nigdy (odmowa albo ucieczka), <code>1</code>–<code>9</code> = nastrój. Pod "
        "<code>+0x58D</code> (<code>[rekord+0x22885]</code>) jest 16-bitowy numer tury "
        "następnego zdarzenia. Oryginał używa go tylko u żonatego gracza (zachcianki co 5–8 "
        "tur); u nieżonatego jest w nim 0, bo nowa gra zeruje cały świat gry (kod pod "
        "<code>0x9F864</code>).</p>"
        "<p><b>Oryginał</b></p>"
        "<pre>" + _QUEEN_RETRY_ORIG + "</pre>"
        "<p><b>Po zmianie</b></p>"
        "<pre>" + _QUEEN_RETRY_NEW + "</pre>"
        "<p>Odmowa nie zapisuje już stanu <code>-1</code>, tylko zostawia <code>0</code> i wpisuje "
        "numer tury następnej propozycji: bieżąca tura + N. Robi to ta sama końcówka "
        "(<code>0xA48C4</code>), która po zgodzie wpisuje turę pierwszej zachcianki:</p>"
        "<pre>" + _QUEEN_RETRY_TAIL + "</pre>"
        "<p>Na początku tury nieżonatego gracza gra porównuje numer tury z tym polem (bez znaku, "
        "tak samo jak przy zachciankach) i dopóki ta tura nie nadejdzie, nie liczy siły "
        "królestwa ani nie losuje portretu. Kto nigdy nie odmówił, ma w tym polu 0, więc pierwsza "
        "propozycja przychodzi dokładnie tak jak w oryginale.</p>"
        "<p><b>Skąd miejsce na nowy kod</b></p>"
        "<p>Prawie każda instrukcja tej funkcji ma wpis relokacji, więc nic nie da się przesunąć. "
        "Miejsce dają trzy rzeczy: wołanie dziennika na początku funkcji (<code>0xA47D3</code>; "
        "dziennik jest w wydanej grze wyłączony na stałe, a samo wołanie zdejmuje ze stosu to, "
        "co odłożyło), drugie wyliczenie adresu rekordu gracza (<code>0xA47FD</code>–"
        "<code>0xA480E</code>), zbędne, bo adres zostaje w rejestrze, i krótszy test stanu "
        "(<code>inc ecx</code> / <code>loop</code>). Wszystkie dwordy wpisów relokacji zostają co "
        "do bajtu na swoich miejscach: nowy kod używa ich jako operandów tak jak oryginał albo "
        "omija je skokami, więc tablica relokacji się nie zmienia.</p>"
        "<p><b>Zmieniane miejsca w pliku</b></p>"
        + _TBL +
        "<tr><th align='left'>Offset</th><th align='left'>Długość</th></tr>"
        + rows +
        "</table>"
        f"<p>Razem {total} bajtów; liczba tur N leży pod <code>0x{ft.turns_offset:X}</code> "
        f"(dword, program zapisuje {ft.MIN_TURNS}–{ft.MAX_TURNS}). Przy <b>N = 1</b> program "
        "zamiast nowego kodu zmienia jeden bajt: <code>FF</code> → <code>00</code> pod "
        f"<code>0x{one:X}</code>, czyli argument instrukcji spod <code>0x{soff:X}</code>. To "
        "dawny przełącznik z zakładki „Poprawki”: odmowa zostawia stan 0, a poseł wraca "
        "w każdej następnej turze – tak samo jak przy nowym kodzie z N = 1. Dlatego plik "
        "zmieniony tamtym przełącznikiem program pokazuje jako włączone ustawienie z odstępem "
        "1 tury. Wyłączenie przywraca oryginalne bajty wszystkich miejsc.</p>"
        "<p>W środek zmienianych zakresów nic nie skacze (sprawdzone na całej sekcji kodu i na "
        "wszystkich 32 485 wpisach relokacji). Nowy kod zmienia tylko <code>ecx</code> i (przy "
        "odmowie) <code>ebx</code>, które funkcja odtwarza przy wyjściu. Ten sam zapis „stan := "
        "-1” gra robi jeszcze w dwóch miejscach, których zmiana nie rusza: <code>0xA4A57</code> "
        "(odchodzi obrażona królowa) i <code>0x71344</code> (gracz stracił ostatni budynek).</p>"
        "<p>Źródło asemblerowe: <code>tools/build_queen_patch.py</code>. Tylko wersja DOS.</p>"
    )


_QUEEN_NOT_TESTED = (
    "<p>Zmianę sprawdzono na kopii pliku (bajty, rozkład instrukcji, relokacje) i w emulacji "
    "kodu; <b>nie</b> sprawdzono jej w działającej grze.</p>"
)


def details_queen_whim_costs(ft):
    first, last = ft.entry_offset(0), ft.entry_offset(ft.COUNT - 1)
    return (
        "<p><b>Gdzie to jest w pliku</b></p>"
        f"<p>Tablica zachcianek leży w danych gry od <code>0x{first:X}</code>: {ft.COUNT} wpisów po "
        f"{ft.STRIDE} bajtów (ostatni pod <code>0x{last:X}</code>). Wpis zaczyna się 16-bitową ceną "
        "w złocie, dalej są trzy wskaźniki tekstu (polski, angielski, trzeci język). Program "
        f"zmienia wyłącznie te {ft.COUNT} liczb; teksty edytuje się osobno.</p>"
        "<p>Gra losuje numer zachcianki 0–24 (<code>Random(0, 24)</code>), bierze cenę z tablicy "
        "i pokazuje okno z tekstem; przycisk „Tak” jest wyłączony, gdy cena przekracza złoto "
        "gracza (suma po zamkach).</p>"
        "<p><b>Oryginalne ceny</b></p>"
        "<p>30, 50, 200, 70, 25, 100, 100, 100, 100, 100, 20, 300, 70, 70, 70, 70, 35, 70, 500, "
        "50, 40, 150, 50, 50, 20.</p>"
        "<p><b>Zakres</b></p>"
        f"<p>Program zapisuje ceny {ft.MIN}–{ft.MAX}. Cena 0 jest zabroniona: gracz bez złota "
        "mógłby ją „zapłacić”, a kod wydawania złota dzieli przez liczbę zamków, które mają "
        "złoto (<code>idiv</code> pod <code>0x941E5</code>), więc przy braku złota gra dzieliłaby "
        "przez zero.</p>"
        "<p>Komputer zachcianek nie spełnia, więc ceny dotyczą tylko gracza.</p>"
        + _QUEEN_NOT_TESTED +
        "<p>Tylko wersja DOS.</p>"
    )


_QUEEN_INTERVAL_SITES = {
    "queen_interval_whim": (
        "kolejna zachcianka gracza: po każdej zachciance, spełnionej albo odrzuconej",
        "0xA4D74", "po zachciance gracza",
        "<p>Zakres min. 2: przy 1 odmowa, która obniża nastrój do progu odejścia, mogłaby "
        "wyznaczyć następną zachciankę na turę odejścia, a okno prośby wyskoczyłoby tuż po "
        "odejściu królowej (zapłata zmieniłaby wtedy stan z −1 na 0, czyli „znów ślub”).</p>"),
    "queen_interval_wedding": (
        "pierwsza zachcianka po zgodzie na ślub; ten sam kod wykonuje się też dla komputera",
        "0xA48AF", "po ślubie (gracz i komputer)",
        "<p>To miejsce jest wspólne: gracz i komputer przechodzą tędy po zgodzie na ślub, więc "
        "zmiana dotyczy obu. U komputera wyznacza ona pierwszy wzrost nastroju.</p>"),
    "queen_interval_ai": (
        "odstęp między wzrostami nastroju królowej komputera",
        "0xA4DF2", "licznik nastroju komputera",
        "<p>Komputer nie spełnia zachcianek: jego nastrój rośnie sam o krok z ustawienia "
        "„Nastrój królowej: zmiany, progi i brak złota”, po czym gra losuje odstęp do następnego "
        "wzrostu.</p>"),
}


def details_queen_interval(ft):
    what, start, short, extra = _QUEEN_INTERVAL_SITES[ft.key]
    return (
        "<p><b>Co to jest</b></p>"
        f"<p>Losowanie <code>Random(min, max)</code>: {what}. W kodzie wygląda to tak "
        f"(od <code>{start}</code>, {short}):</p>"
        "<pre>"
        "BA 08 00 00 00        mov  edx, 8      ; max\n"
        "B8 05 00 00 00        mov  eax, 5      ; min\n"
        "E8 xx xx xx xx        call 0x65BF6     ; Random(min, max)"
        "</pre>"
        "<p>Program zmienia dwa operandy: dword max pod "
        f"<code>0x{ft.max_instr.value_offset:X}</code> i dword min pod "
        f"<code>0x{ft.min_instr.value_offset:X}</code> (w oryginale 8 i 5). Przy wczytaniu "
        "sprawdza też bajty wokół (wołanie losowania); jeśli wyglądają inaczej, ustawienie "
        "zostaje wyłączone.</p>"
        "<p><b>Zakres</b></p>"
        f"<p>Dolna granica {ft.lo}–{ft.hi}, górna od dolnej do {ft.hi}. Losowanie liczy "
        "<code>min + (stan mod (max + 1 − min))</code>, więc granica górna mniejsza od dolnej "
        "dałaby dzielenie przez zero; program tego nie dopuszcza.</p>"
        + extra +
        "<p>Trzy losowania 5–8 w tym kodzie (po ślubie, po zachciance gracza, licznik komputera) "
        "są osobnymi instrukcjami, dlatego każde ma własne ustawienie.</p>"
        + _QUEEN_NOT_TESTED +
        "<p>Tylko wersja DOS.</p>"
    )


_QUEEN_VALUE_TEXT = {
    "queen_mood_wedding": (
        "nastrój po zgodzie na ślub",
        "0xA48A8  C6 80 83 28 02 00 05   mov  byte [eax+0x22883], 5   ; nastrój po ślubie",
        "<p>Ta instrukcja wykonuje się dla gracza i dla komputera, więc zmiana dotyczy obu.</p>"),
    "queen_mood_heir": (
        "nastrój po narodzinach potomka",
        "0xA498B  C6 80 83 28 02 00 05   mov  byte [eax+0x22883], 5   ; nastrój po narodzinach",
        "<p>Ta instrukcja wykonuje się dla gracza i dla komputera, więc zmiana dotyczy obu.</p>"),
    "queen_plague": (
        "długość zarazy po zatruciu studni",
        "0xA4B51  80 A0 9D C8 07 00 F8   and  byte [eax+0x7C89D], 0xF8\n"
        "0xA4B58  80 88 9D C8 07 00 05   or   byte [eax+0x7C89D], 5    ; długość zarazy",
        "<p>Długość zarazy to trzy najmłodsze bity bajtu budynku (pod <code>+0x7C89D</code> "
        "świata gry): <code>and 0xF8</code> je zeruje, a <code>or N</code> wpisuje liczbę tur. "
        "Trzy bity mieszczą 0–7; program zapisuje 1–7 (0 wyłączałoby zarazę, a 5 jest "
        "oryginałem). Zmiana dotyczy tylko zemsty „zatruwa studnię”.</p>"),
}


def details_queen_value(ft):
    what, listing, extra = _QUEEN_VALUE_TEXT[ft.key]
    ctx = ", ".join(f"<code>0x{off:X}</code>" for off, _ in ft.context)
    if ft.key == "queen_plague":
        limit = ""
    else:
        limit = ("<p>Nastrój leży w 1–9, bo okno dworu bierze opis nastroju z tablicy dziesięciu "
                 "pozycji (plik <code>0x165240</code>) bez sprawdzania zakresu. Wartość powinna "
                 "mieścić się między progiem odejścia (wyłącznie) a progiem potomka "
                 "(włącznie): zbyt niska oznaczałaby natychmiastowe odejście, zbyt wysoka "
                 "natychmiastowego potomka. Program sprawdza to w oknie, a plik pozwala na "
                 "każdą wartość z zakresu. Zapisane gry zachowują stary nastrój.</p>")
    return (
        "<p><b>Gdzie to jest w pliku</b></p>"
        f"<p>Jeden bajt (operand instrukcji) pod <code>0x{ft.instr.value_offset:X}</code> "
        f"({what}). Oryginał: {ft.original}, zakres w programie: {ft.lo}–{ft.hi}.</p>"
        "<pre>" + listing + "</pre>"
        + extra + limit +
        f"<p>Przy wczytaniu program sprawdza też bajty wokół ({ctx}); jeśli wyglądają "
        "inaczej, ustawienie zostaje wyłączone.</p>"
        + _QUEEN_NOT_TESTED +
        "<p>Tylko wersja DOS.</p>"
    )


def details_queen_heir_sex(ft):
    return (
        "<p><b>Gdzie to jest w pliku</b></p>"
        "<p>Gdy nastrój osiągnie próg potomka, gra losuje płeć:</p>"
        "<pre>"
        "0xA4935  BA 64 00 00 00      mov  edx, 100\n"
        "0xA493A  31 C0               xor  eax, eax\n"
        "0xA493C  E8 B5 12 FC FF      call 0x65BF6      ; Random(0, 100): 101 wyników\n"
        "0xA4941  83 F8 32            cmp  eax, 50\n"
        "0xA4944  76 06               jbe  0xA494C      ; 0..50: córka (typ 0x22)\n"
        "0xA4946  C6 45 F8 21         mov  byte [ebp-8], 0x21   ; inaczej syn (0x21)"
        "</pre>"
        "<p>Córką jest więc 51 z 101 wyników (około 50,5 %). Program ustawia liczbę D wyników, "
        "które dają córkę (0–101). Dla D = 51 zostają oryginalne bajty. Dla innego D zapisuje "
        f"<code>cmp eax, D</code> (operand pod <code>0x{ft.value_offset:X}</code>) i zmienia "
        f"<code>jbe</code> (<code>76</code>) na <code>jb</code> (<code>72</code>) pod "
        f"<code>0x{ft.opcode_offset:X}</code>: córka, gdy wylosowano mniej niż D. "
        "Losowanie zostaje nietknięte.</p>"
        "<p>D = 0 daje zawsze syna, D = 101 zawsze córkę. Syn i córka są tak samo darmowym "
        "dowódcą. Kod wykonuje się też dla komputera, więc zmiana dotyczy obu.</p>"
        + _QUEEN_NOT_TESTED +
        "<p>Tylko wersja DOS.</p>"
    )


def details_queen_flight(ft):
    rows = "".join(
        f"<tr><td>{k + 1}</td><td><code>0x{ft.slot_offset(k):X}</code></td>"
        f"<td>{QUEEN_FLIGHT_OUTCOMES[ft.ORIGINAL[k]]}</td>"
        f"<td><code>0x{ft.case_offset(ft.ORIGINAL[k]):X}</code></td></tr>"
        for k in range(ft.SLOTS))
    return (
        "<p><b>Jak królowa się mści</b></p>"
        "<p>Gdy nastrój spadnie do progu odejścia, gra wpisuje stan „odeszła” (−1), losuje "
        "<code>Random(0, 3)</code> i skacze tablicą skoków:</p>"
        "<pre>"
        "0xA4A5E  BA 03 00 00 00 / 31 C0   Random(0, 3) -> [ebp-0x30]\n"
        "0xA4C24  83 7D D0 03 / 77 E7 / 8B 45 D0 / C1 E0 02\n"
        "         2E FF A0 14 B8 05 00      jmp  [cs:eax*4 + tablica]"
        "</pre>"
        "<p>Tablica ma cztery dwordy (każdy z własnym wpisem relokacji, 32-bitowy cel w obiekcie "
        "kodu):</p>"
        + _TBL +
        "<tr><th align='left'>Wylosowane</th><th align='left'>Wpis tablicy</th>"
        "<th align='left'>Oryginalna zemsta</th><th align='left'>Kod zemsty</th></tr>"
        + rows +
        "</table>"
        "<p>Program podmienia dword każdego wpisu na adres kodu wybranej zemsty i poprawia cel "
        "jego wpisu relokacji, więc każdą z czterech równie prawdopodobnych wartości można "
        "przypisać dowolnej zemście. Zemsty: " + ", ".join(
            f"{i}: {QUEEN_FLIGHT_OUTCOMES[i]}" for i in range(4)) + ". Cztery razy „Tylko odchodzi” "
        "oznacza, że królowa nigdy nie mści się na zamkach. Losowanie i kod zemst nie są "
        "zmieniane.</p>"
        "<p>Program sprawdza przy wczytaniu, że każdy wpis tablicy jest jednym z czterech znanych "
        "adresów i że ma dokładnie jeden wpis relokacji z odpowiednim celem.</p>"
        + _QUEEN_NOT_TESTED +
        "<p>Tylko wersja DOS.</p>"
    )


def details_queen_mood(ft):
    rows = "".join(
        f"<tr><td>{name}</td><td><code>0x{off:X}</code></td>"
        f"<td align='center'>{next(iter(forms.values())).size} B</td></tr>"
        for name, (off, forms) in ft.sites.items())
    return (
        "<p><b>Nastrój w kodzie</b></p>"
        "<p>Nastrój królowej to bajt w rekordzie gracza (<code>[rekord+0x22883]</code>), "
        "u żonatej królowej 1–9. Kod wołany co turę (<b>plik 0xA47A4</b>) zmienia go w trzech "
        "miejscach: po zapłaconej zachciance, po odmowie i u komputera, a dwa progi "
        "(potomek, odejście) są porównaniami <code>cmp eax, N</code>:</p>"
        "<pre>"
        "0xA491E  83 F8 09 / 0F 85 EF 00 00 00   cmp eax, 9   / jne ...   ; próg potomka H\n"
        "0xA4A2E  83 F8 01 / 0F 85 18 02 00 00   cmp eax, 1   / jne ...   ; próg odejścia L\n"
        "\n"
        "po zapłacie (0xA4D17..0xA4D3C), nastrój + 1, jeśli mniejszy od 9:\n"
        "  add eax, edx / movsx eax, byte [eax+0x22883] / cmp eax, 9 / jge ...\n"
        "  ...  add eax, edx / inc byte [eax+0x22883]\n"
        "po odmowie (0xA4D3F..0xA4D73), nastrój − 1, jeśli większy od 1:\n"
        "  add eax, edx / movsx eax, byte [eax+0x22883] / cmp eax, 1 / jle ...\n"
        "  ...  add eax, edx / dec byte [eax+0x22883]\n"
        "komputer (0xA4DCC..0xA4DF1): jak po zapłacie, nastrój + 1, jeśli mniejszy od 9"
        "</pre>"
        "<p>Dwa progi i trzy zmiany nastroju dzielą te same bajty (próg potomka H jest w "
        "sprawdzeniu potomka, w ograniczeniu po zapłacie i w ograniczeniu komputera; próg "
        "odejścia i dolna granica odmowy w kodzie odmowy), dlatego to jedno ustawienie.</p>"
        "<p><b>Nowy kod</b></p>"
        "<p>Zamiast <code>inc</code>/<code>dec</code> kod liczy <code>nastrój ± krok</code> "
        "i przycina wynik. <code>H</code> to próg potomka, <code>F</code> dolna granica "
        "odmowy (próg odejścia albo o 1 więcej przy „nigdy nie odchodzi”), <code>p</code>, "
        "<code>r</code>, <code>a</code> to kroki po zapłacie, odmowie i u komputera:</p>"
        "<pre>"
        "zapłata   add edx, eax / mov al, [edx+0x22883] / add al, p / cmp al, H / jle ok\n"
        "          jmp ustaw_H      ; ... mov al, H / mov [edx+0x22883], al\n"
        "odmowa    add edx, eax / mov al, [edx+0x22883] / cmp al, F / jle bez_zmian\n"
        "          sub al, r / jmp ...  ; ... cmp al, F / jge ok / mov al, F / mov [edx+0x22883], al\n"
        "komputer  jak zapłata, z krokiem a"
        "</pre>"
        "<p>Nastrój nigdy więc nie przekroczy H ani nie spadnie poniżej F (gdy nie był niższy). "
        "Przy kroku 1 i oryginalnych progach program zostawia oryginalne bajty.</p>"
        "<p><b>Brak kary, gdy nie stać gracza</b></p>"
        "<p>Okno zachcianki (<b>plik 0x9BC7E</b>) pamięta, że przycisk „Tak” jest wyłączony "
        "(zbyt mało złota), w <code>[ebp-0x10]</code>. Na końcu funkcji są 12 zbędnych bajtów "
        "(zapis i odczyt <code>eax</code>, <code>0x9BFC4</code>); program zamienia je na "
        "<code>mov edx, [ebp-0x10]</code> i dopełnia <code>nop</code>-ami, więc okno zwraca "
        "wynik w <code>eax</code> i flagę w <code>edx</code>. Skok „odmowa” (<code>0xA4CED</code>) "
        "trafia wtedy w kod, który przy <code>edx</code> różnym od zera nie zmienia nastroju "
        "(<code>test edx, edx / je</code> w kodzie zapłaty <code>0xA4D39</code>). Dobrowolna "
        "odmowa nadal kosztuje.</p>"
        "<p><b>Dwordy relokacji</b></p>"
        "<p>W środku zmienianych zakresów leżą dwordy wpisów relokacji (źródła pod "
        "<code>0xA4D27</code>, <code>0xA4D2D</code>, <code>0xA4D5E</code>, <code>0xA4D64</code>, "
        "<code>0xA4DDC</code>, <code>0xA4DE2</code>). Zostają co do bajtu na miejscu: nowy kod "
        "omija je skokami, więc tablica relokacji się nie zmienia.</p>"
        "<p><b>Zmieniane miejsca w pliku</b></p>"
        + _TBL +
        "<tr><th align='left'>Miejsce</th><th align='left'>Offset</th>"
        "<th align='left'>Długość</th></tr>"
        + rows +
        "</table>"
        "<p><b>Zakresy i dlaczego</b></p>"
        "<ul>"
        "<li>Kroki zmian: 0–8.</li>"
        "<li>Próg potomka 2–9, próg odejścia od 1 do progu potomka − 1. Maksimum powyżej 9 "
        "<b>nie jest oferowane</b>: okno dworu wybiera opis nastroju z tablicy dziesięciu "
        "pozycji (<code>0x165240</code>) bez sprawdzania zakresu i wyższy nastrój "
        "odczytałby wskaźniki spoza tablicy.</li>"
        "<li>Zapłata i krok komputera przycinają nastrój do H (≤ 9), odmowa nie schodzi poniżej "
        "F (≥ 1), więc nastrój zawsze mieści się w 1–9.</li>"
        "<li>Odstęp przed zachcianką min. 2 (osobne ustawienie); losowanie wymaga min ≤ max.</li>"
        "</ul>"
        "<p>Zapisane gry: nastrój wyższy od obniżonego progu potomka, odmowa zapisana jako −1 "
        "i start misji 9 kampanii chrześcijańskiej (nastrój 5 wpisany w kodzie misji) nie są "
        "zmieniane.</p>"
        "<p>Zachowanie nowego i starego kodu porównano w emulacji dla wszystkich nastrojów "
        "−1..9, progów 2..9, kroków 0..8 i dolnych granic 1..8; kod sprawdzono też "
        "dezasemblerem, a skoki i wpisy relokacji skanem całej sekcji kodu. <b>Nie</b> "
        "sprawdzono go w działającej grze.</p>"
        "<p>Źródło asemblerowe: <code>tools/build_queen_mood_patch.py</code>. Tylko wersja "
        "DOS.</p>"
    )


def details_queen_texts(ft):
    segs = "".join(
        f"<tr><td><code>0x{a:X}</code>–<code>0x{b:X}</code></td><td align='right'>{b - a} B</td></tr>"
        for a, b in ft.segments)
    return (
        "<p><b>Wskaźniki i miejsce</b></p>"
        "<p>Każdy tekst królowej jest trójką wskaźników {polski, angielski, trzeci język} "
        "(trzeci nigdy nie jest pokazywany i program go nie edytuje). Każdy wskaźnik ma "
        "dokładnie jeden wpis relokacji. Napisy królowej leżą w "
        f"{len(ft.segments)} obszarach pliku, poprzedzielanych napisami dziennika, na które "
        "powołuje się kod i które zostają na miejscu:</p>"
        + _TBL +
        "<tr><th align='left'>Obszar (offset w pliku)</th><th align='left'>Rozmiar</th></tr>"
        + segs +
        "</table>"
        f"<p>Razem {ft.pool_size} B, w oryginale wypełnione co do bajta. Teksty zachcianek "
        "i narodzin są w ostatnim obszarze.</p>"
        "<p><b>Układ</b></p>"
        "<p>Układ A: teksty po kolei w kolejności wpisów, każdy za poprzednim, bez dzielenia; "
        "gdy się nie mieści, kolejny obszar. Dla oryginalnych tekstów odtwarza on plik co do "
        "bajta. Gdy nie wystarcza, układ B: takie same teksty dzielą jedno miejsce, a każdy "
        "trafia do pierwszego obszaru, w którym się mieści. Jeśli i to nie wystarcza, zapis "
        "jest odrzucany.</p>"
        "<p><b>Ograniczenie 16-bitowe</b></p>"
        "<p>Część wpisów relokacji (propozycja małżeństwa, nastrój, odejście, zachcianki 1–19 i polski tekst "
        "zachcianki 20) ma 16-bitowy cel, więc ich tekst musi zaczynać się poniżej offsetu "
        "danych <code>0x10000</code>, czyli w pliku przed <code>0x14C400</code>. Oba układy to "
        "uwzględniają.</p>"
        "<p><b>Znaki i długość</b></p>"
        "<p>Kodowanie Mazovia, jak w grze. Każdy tekst gra rysuje przez <code>vsprintf</code> "
        "do 256-bajtowego bufora w danych (<code>0x7471C</code> obiektu danych, dalej leży "
        "następny używany napis), więc po sformatowaniu może mieć najwyżej <b>255 bajtów</b>. "
        "Znak <code>%</code> jest zabroniony, z jednym wyjątkiem: komunikaty odejścia 2–4 gra "
        "formatuje z nazwą zamku i może w nich stać najwyżej jedno <code>%s</code> "
        "(nazwa zamku ma do 10 znaków).</p>"
        "<p><b>Szerokości okien</b></p>"
        "<p>Propozycja małżeństwa i zachcianka 350 px (maks. 4 wiersze), okno dworu 320 px "
        "(5), odejście 350 px (5), wiadomość o narodzinach 499 px (4). Dłuższy tekst program "
        "tylko ostrzega, że może wyjść poza okno.</p>"
        + _QUEEN_NOT_TESTED +
        "<p>Tylko wersja DOS.</p>"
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

# Konfigurator pliku .exe gry Clash

```
python -m clash_patcher "C:\Games\Clash\Clash\LONGSOFT\CLASH\CLASH.EXE"
```

Obsługiwane wersje (rozpoznawane po rozmiarze pliku):

| Wersja | Plik | Rozmiar |
|---|---|---|
| DOS, polska (GOG) | `LONGSOFT\CLASH\CLASH.EXE` | 1 481 338 B |
| Windows | `clash95.exe` | 1 232 384 B |

Przed pierwszym zapisem program robi kopię `NAZWA.EXE.bak` (przycisk „Przywróć oryginał” ją odtwarza).
Przy otwarciu każde znalezisko jest sprawdzane. Jeśli bajty pod adresem nie wyglądają jak w grze
(np. inna wersja pliku), to ustawienie jest wyłączane zamiast psuć plik.

## Co można ustawić

| Zakładka | Ustawienie | DOS (offset w pliku) | Windows |
|---|---|---|---|
| Świątynia i port | Lista świątyni (5 × 4 B) + liczba losowanych pozycji | 0x161FFC, 0x94C42 | 0x113F10, 0x3F17E |
| | Świątynia w misjach 3 i 7 obu kampanii (7 × 4 B) | 0x162010, 0x94C14 | 0x113F24, 0x3F14A |
| | Dary: świątynia (gracz) (16 wpisów × 24 B) | 0x16203C | — |
| | Dary: świątynia (komputer) (14 wpisów) | 0x16233C | — |
| | Dary: miejsce kultu (gracz) (14 wpisów) | 0x1621D4 | — |
| | Dary: miejsce kultu (komputer) (12 wpisów) | 0x1624A4 | — |
| | Opisy darów: wspólny obszar tekstów czterech tabel (14 732 B) + wskaźniki wpisów i ich relokacje | 0x142C7A–0x146606 | — |
| | Siła darów: 17 liczb w kodzie (niżej) | 0x94B1F … 0x95499 | — |
| | Port (12 × 4 B) | 0x163E0C, 0x9952B | 0x115DA8, 0x42B0A |
| Kuźnia, warsztat, poziomy | Jednostki wymagające kuźni (bajty, koniec FF) | 0x161F7C | 0x113E80 |
| | Jednostki wymagające warsztatu | 0x161F88 | 0x113E90 |
| | Minimalny poziom: rekord typu jednostki + 0x4C / + 0x4B | 0x15E7D4 + ID×0x58 | 0x110768 + ID×0x58 |
| Mury | Czas rozbudowy muru do 2. i 3. poziomu (bajty +2 wpisów 1 i 2 tabeli murów) | 0x15FDDE, 0x15FDE2 | szukane po bajtach |
| | Koszt rozbudowy muru do 2. i 3. poziomu (bajty +3 tych samych wpisów) | 0x15FDDF, 0x15FDE3 | szukane po bajtach |
| Punkty akcji | Koszt dzielenia (+ 2 warunki minimum + kolor krzyżyka na ikonce jednostki) | 0x74DAD, 0x74A48, 0x74A9F, 0x751F3 | 0x225F2, 0x2239A, 0x223D2, 0x22AC9 |
| | Koszt łączenia (+ warunek minimum) | 0x7485E, 0x74851 | 0x22142, 0x22126 |
| Walka | Okopanie: oryginalnie obrona × 1,25, po zmianie obrona + N (kod `add …, N` + skok) | 0x5FE74, 0x5FF29 | 0x105DC |
| Zmęczenie | Męczenie się jednostek: 4 × `mov edx, 10` przed wywołaniem funkcji 0x61CAF (operand 0–10) | 0x608C7, 0x6B40C, 0x6B422, 0x6BE23 | — |
| | Regeneracja zmęczenia jednostek pieszych (70 B kodu + wywołanie w kodzie odpoczynku załogi) | 0x60764, 0x6FB61 | — |
| Królowa | Minimalna siła królestwa, przy której przychodzi poseł (operand `cmp eax, 1000`) | 0xA4827 | — |
| | Poseł wraca po odmowie co N tur (N = 1: 1 bajt; N ≥ 2: 7 wstawek, 64 B kodu; N pod 0xA48F5) | 0xA47D3, 0xA47EB, 0xA47FD, 0xA4809, 0xA48E9, 0xA48EE, 0xA48F4 (N = 1: 0xA4900) | — |
| | Koszt 25 zachcianek (25 × u16 na początku 14-bajtowych wpisów, 1–9999) | 0x165414 + 14×i | — |
| | Odstęp do następnej zachcianki gracza: `Random(min, max)`, dwa dwordy `mov edx, 8` / `mov eax, 5` (min ≥ 2) | 0xA4D7B (max), 0xA4D80 (min) | — |
| | Odstęp do pierwszej zachcianki po ślubie (gracz i komputer; min ≥ 1) | 0xA48B6 (max), 0xA48BB (min) | — |
| | Odstęp wzrostu nastroju królowej komputera (min ≥ 1) | 0xA4DF9 (max), 0xA4DFE (min) | — |
| | Nastrój królowej: kroki, progi potomka i odejścia, brak kary przy braku złota (10 miejsc kodu, niżej) | 0xA491E, 0xA4A2E, 0xA4CED, 0xA4D17, 0xA4D31, 0xA4D4E, 0xA4D68, 0xA4DCC, 0xA4DE6, 0x9BFC4 | — |
| | Nastrój po ślubie (gracz i komputer; 1–9) | 0xA48AE | — |
| | Nastrój po narodzinach potomka (gracz i komputer; 1–9) | 0xA4991 | — |
| | Szansa na córkę: `cmp eax, D` + `jbe`/`jb` po `Random(0, 100)` (0–101) | 0xA4943, 0xA4944 | — |
| | Zemsta odchodzącej królowej: 4-wpisowa tablica skoków + 4 wpisy relokacji | 0xA4C14–0xA4C23 (cele: 0x1A68D, 0x1A696, 0x1A69F, 0x1A2AD) | — |
| | Długość zarazy po zatruciu studni (3 bity, 1–7) | 0xA4B5E | — |
| | Teksty królowej: 42 trójki wskaźników {PL, EN, trzeci} w 7 obszarach (9 830 B) + wpisy relokacji | tablice 0x164274, 0x165240, 0x1653E4, 0x165414, 0x165574, 0x165580; obszary 0x149047 … 0x14CBF5 | — |
| Poprawki | Naziemne nie dołączają do latających nad niedostępnym terenem (nowy kod + 2–3 wstawki) | 0x2D54, 0x74847, 0x74A92, kod 0x13B820 | 0x22076, 0x2211B, 0x223C9, kod 0xE8C20 |
| | Zmęczenie zatrzymuje się na 100, a nie przekręca na zero (2 × 46 B kodu) | 0x61C7A, 0x61D5A | — |
| | Gniew Boży nie zawiesza walki (98 B kodu) | 0x7B0CA | — |
| | Rycerstwo i Ciężka jazda: zamienione ikonki i postacie (6 wstawek + 18 B kodu) | 0x62E48, 0x62EB5, 0x62F29, 0x62F9E, 0x63013, 0x6308E, kod 0xA63FA | — |
| Kody | 11 kodów (XOR 0x32, stała maks. długość) | od 0x14CCE3 | od 0xFDA3A |

ID jednostek jak na http://clash.y0.pl/adresy-jednostek/ (00 Pospolite ruszenie … 1D Ważka, 1E Smok).

## Układ kodu

| Katalog / plik | Co w nim jest |
|---|---|
| `clash_patcher/exe/` | plik gry: co gdzie w nim leży i jak to odczytać i zapisać. Bez Qt i bez HTML-a |
| `clash_patcher/exe/fields.py` | proste rodzaje znalezisk: wartość w instrukcji, lista ID, tabela |
| `clash_patcher/exe/gifts.py`, `walls.py`, `cheats.py`, `codepatch.py` | rodzaje znalezisk, które mają własną logikę |
| `clash_patcher/exe/tiredness.py` | `TirednessGain` i `FootRecovery`: mnożniki zmęczenia (zakładka „Zmęczenie”) |
| `clash_patcher/exe/queen.py` | `QueenStrength` i `QueenRetry` (próg siły królestwa, powrót posła po odmowie) oraz proste ustawienia królowej: `QueenValue`, `QueenInterval`, `QueenWhimCosts`, `QueenHeirSex`, `QueenFlight` (zakładka „Królowa”) |
| `clash_patcher/exe/queen_mood.py` | `QueenMood`: nastrój królowej (kroki, progi, brak kary) jako zmiana kodu z szablonów bajtów |
| `clash_patcher/exe/queen_texts.py`, `queenwindow.py` | `QueenTexts`: teksty królowej w kilku obszarach pliku (układ, wskaźniki, relokacje) i zasady tekstów (szerokość okien, `%s`, 255 B) |
| `clash_patcher/ui/queen/` | ramki zakładki „Królowa”: liczby (`boxes.py`), tabela zachcianek i teksty (`texts.py`) |
| `clash_patcher/exe/profiles/dos_pl.py`, `win95.py` | **adresy**: jeden słownik na wersję gry |
| `clash_patcher/exe/exefile.py` | `ExeFile`: wczytany plik + rozpoznany profil |
| `clash_patcher/manual/text.py` | krótkie opisy: co dane ustawienie zmienia w grze |
| `clash_patcher/manual/details.py` | szczegóły techniczne (HTML) do okienek ⓘ |
| `clash_patcher/ui/tabs/` | zakładki, po jednej na moduł (`base.py` = wspólna baza `Tab`) |
| `clash_patcher/ui/gifts/` | edytor darów: tabele, teksty, siła darów |
| `clash_patcher/ui/main_window.py` | okno główne: pasek narzędzi, wczytywanie i zapis pliku |

Warstwa wyższa korzysta z niższej, nigdy odwrotnie: `ui/` → `manual/` → `exe/`.

## Jak dodać nowe znalezisko

Wszystkie adresy są w `clash_patcher/exe/profiles/` — po jednym pliku na wersję gry, w każdym
jeden słownik (`DOS_PL`, `WIN95`) z listą `features`. Wystarczy dopisać wpis jednego z gotowych
rodzajów:

- `UnitDwordList(klucz, tytuł, offset, liczba_pozycji, Instr(adres_instrukcji, "BA"))`: lista ID po 4 bajty z losowaniem,
- `UnitByteSet(klucz, tytuł, offset, pojemność_w_bajtach)`: lista ID po 1 bajcie zakończona FF,
- `LinkedValue(klucz, tytuł, [Instr(...), ...], min, max)`: jedna liczba wpisana w kilka instrukcji,
- `WallTable(klucz, tytuł, offset | None)`: tabela murów; `None` = program sam jej szuka
  po bajtach rozpoznawczych (zakładka „Mury”),
- `GiftTable(klucz, tytuł, offset, przesunięcie_tekstów, czy_gracz)`: tabela losowania darów
  świątyni (zakładka „Świątynia i port”),
- `GiftTexts(klucz, tytuł, [GiftTable, …], (początek, koniec), przesunięcie_tekstów)`: teksty
  tych tabel jako jeden wspólny obszar bajtów; przy zapisie układa je od nowa i poprawia wskaźniki
  razem z wpisami relokacji (klasa pomocnicza `LeFixups`),
- `GiftAmounts(klucz, tytuł, [GiftAmount(...), …])`: zbiór liczb wpisanych w kod, pokazywany
  jako jedna lista; `GiftAmount` dostaje `Instr` (1 bajt) albo `Instr32` (4 bajty ze znakiem),
- `TechTable`, `CheatTable`: jak w istniejących wpisach,
- `CodePatch(klucz, tytuł, [(offset, oryginał_hex | None, nowe_hex), ...], description=…)`: poprawka kodu
  włączana jednym przełącznikiem (zakładka „Poprawki”); `None` = w oryginale same zera (wolne miejsce na nowy kod),
- `TirednessGain(klucz, tytuł, [(offset, opis), ...])`: mnożnik 0,0–1,0 zapisany jako 0–10 w operandach `mov edx, 10` (zakładka „Zmęczenie”),
- `FootRecovery(klucz, tytuł, kod, wywołanie, typy_jednostek)`: mnożnik 0,0–1,0 regeneracji jednostek pieszych: szablon kodu z `NN` i `ZZ` plus podmienione wywołanie,
- `QueenStrength(klucz, tytuł, Instr32(...), [(offset, bajty_hex), ...])`: próg siły królestwa (operand `cmp eax, N`) z kontrolą bajtów wokół; `QueenRetry(klucz, tytuł, [(offset, oryginał_hex, szablon_hex z NNNNNNNN), ...], (offset, oryginał_hex, nowe_hex))`: powrót posła po odmowie co N tur, przy N = 1 jeden bajt (zakładka „Królowa”),
- `QueenValue(klucz, tytuł, Instr | Instr32, [(offset, hex), ...], oryginał, min, max)`: jedna liczba królowej w instrukcji z kontrolą bajtów wokół (nastrój po ślubie i po narodzinach, długość zarazy); `QueenInterval(klucz, tytuł, Instr32(min), Instr32(max), [(offset, hex), ...], min_dolnej)`: losowanie `Random(min, max)` w kodzie; `QueenWhimCosts(klucz, tytuł, offset)`: 25 cen zachcianek; `QueenHeirSex(klucz, tytuł, offset, [(offset, hex), ...])`: `cmp eax, D` + `jbe`/`jb`; `QueenFlight(klucz, tytuł, offset_tablicy, (4 cele))`: tablica skoków zemsty z własnymi wpisami relokacji,
- `QueenMood(klucz, tytuł, {miejsce: (offset, {postać: szablon_hex z {x}})})`: nastrój królowej; szablony mają bajty nazwane `{h}`, `{l}`, `{f}`, `{p}`, `{r}`, `{a}`, a program rozpoznaje postać oryginalną i nową,
- `QueenTexts(klucz, tytuł, [(grupa, tytuł, [offsety trójek]), ...], [(początek, koniec), ...], przesunięcie_tekstów)`: teksty królowej w kilku obszarach; przy zapisie układa je od nowa i poprawia wskaźniki razem z wpisami relokacji,
- `EntrenchBonus`: podmiana fragmentu kodu: oryginalne bajty + szablon nowego kodu (`NN` = wartość); program rozpoznaje oba stany i umie wrócić do oryginału.

`Instr(adres, "prefiks")` oznacza instrukcję zaczynającą się pod `adres`, której pierwsze bajty muszą
być równe `prefiks`; wartość leży zaraz za nim (np. `BA 04 00 00 00` → prefiks `BA`, wartość `04`).
Nowy rodzaj danych to nowa klasa z metodami `check`, `read`, `write` (w `clash_patcher/exe/`,
we własnym module, jeśli ma więcej niż kilkadziesiąt linii) i zakładka w `clash_patcher/ui/tabs/`:
nowy moduł z klasą dziedziczącą po `Tab`, z napisem w jej `TITLE`, i jeden wpis w `TABS`
(`clash_patcher/ui/tabs/__init__.py`).

### Opisy: wszystko w oknie pod ikoną ⓘ

**Przy polach nie ma już szarych akapitów.** Cały opis, i ten „co to zmienia w grze”, i ten
techniczny, jest w osobnym oknie, które otwiera ikona **ⓘ**. Przy ustawieniach zostają tylko
dwie rzeczy: komunikaty „Niedostępne: …” (bo tłumaczą, czemu pole jest wyłączone) i liczniki
czytane z pliku na bieżąco (zajęte bajty tekstów, wytrzymałość murów).

Znalezisko ma na to dwa pola:

- **`note=`**: jedno lub dwa zdania, czym to ustawienie jest. Trafia na początek okna.
- **`details=`**: fragment HTML z resztą: offsety w pliku, instrukcje, tabele, skąd informacja
  pochodzi.

`details` może być gotowym tekstem albo **funkcją `f(znalezisko) → tekst`**. Druga postać pozwala
wypisać offsety samego znaleziska zamiast powtarzać je w tekście. Dzięki temu wersja DOS
i Windows korzystają z tego samego opisu, a tabela z offsetami nie rozjedzie się po zmianie
adresu. Tak zrobione są wszystkie istniejące opisy (`details_temple`, `details_cost_min`,
`details_codepatch(...)` itd. w `clash_patcher/manual/details.py`).

Pomocniki w `clash_patcher/ui/info_window.py`:

| Pomocnik | Do czego |
|---|---|
| `pin_feature_info(ramka, znalezisko)` | ikona ⓘ tuż za tytułem ramki, treść = `note` + `details` |
| `pin_info(ramka, tytuł, html)` | jw., ale dla tekstu niezwiązanego z jednym znaleziskiem |
| `info_row(tytuł, html, label="Opis")` | wiersz z ikoną przy prawej krawędzi, dla opisu **całej zakładki**, gdzie nie ma ramki |
| `paras("…", "…")` | zwykły tekst → akapity HTML (sam escapuje) |

Ikona jest **przyklejona tuż za tytułem ramki**, a nie przy jej prawej krawędzi: zakładki leżą
w przewijanym panelu i ramka bywa szersza niż widoczny obszar, więc ikona przy prawej krawędzi
uciekłaby poza ekran. Robi to `_InfoCorner` (filtr zdarzeń) na podstawie `SC_GroupBoxLabel`,
czyli prawdziwego prostokąta tytułu w danym stylu systemu.

Ikona pokazuje się tylko wtedy, gdy jest co pokazać, więc dopisanie opisu do kolejnego
ustawienia to jeden argument więcej w `PROFILES`.

## Poprawka „naziemne nie dołączają do latających”

W oryginale łączenie oddziałów (kod pod 0x746EB w pliku wersji DOS) i przenoszenie części
jednostek do sąsiedniego oddziału (DOS 0x3B4CE / Win 0x422DC0) sprawdza tylko PA i limit 10 jednostek –
nie sprawdza terenu. Poprawka dokłada procedurę, która liczy koszt wejścia dołączanych jednostek na pole
docelowego oddziału dokładnie tak jak zwykły ruch (profil ruchu oddziału: DOS 0x29E22 / Win 0x413920,
droga albo klasa terenu kafelka). Koszt 0 = teren niedostępny → akcja odrzucona (wstawka zwraca −1 zamiast
minimum PA, więc warunek „PA ≥ N” zawsze zawodzi, niezależnie od ustawionego minimum).
Łączenie podczas rozstawiania armii na starcie scenariusza (parametr `ebx ≠ 0`) jest pomijane.

W wersji DOS kod czyta adresy zmiennych gry z operandów istniejących instrukcji (0x2AC03, 0x2AC31, 0x2AC45),
bo DOS/4GW relokuje dane, a nowy kod nie ma własnych wpisów relokacji. Źródło asemblerowe:
`tools/build_nofly_patch.py` (wymaga `pip install keystone-engine`).

## Poprawka „zmęczenie zatrzymuje się na 100, a nie przekręca na zero”

Zmęczenie leży w rekordzie jednostki pod `+0x0A` jako bajt ze znakiem i wszędzie w grze mieści się
w 0–100. Dodają je dwie funkcje o identycznym fragmencie kodu:

| Funkcja | Kod | Plik (DOS) | Fragment | Wskaźnik jednostki |
|---|---|---|---|---|
| dla jednej jednostki | 0x2881D | 0x61C1D | 0x61C7A, 46 B | `[ebp-0x0C]` |
| dla całego oddziału | 0x288AF | 0x61CAF | 0x61D5A, 46 B | `[ebp-0x14]` |

Oryginał dodaje **w bajcie**, a przycina dopiero wynik:

```
mov   al, [ebp-8]           ; liczba do dodania
mov   edx, [ebp-SLOT]
add   [edx+0x0A], al        ; <- tu przekręca się bajt
...                         ; przycięcie "poniżej zera -> 0", potem "powyżej 100 -> 100"
```

Suma większa niż 127 wychodzi w bajcie ze znakiem na minus, więc pierwsze przycięcie zamienia ją
na **0**: zmęczona jednostka zamiast kary dostaje pełny wypoczynek. Przy zmęczeniu najwyżej 100
psuje się to od dodania 28, a KSIĘGA PLAG (dar 14) dodaje +50, więc trafia w to każdy oddział
o zmęczeniu ≥ 78.

Poprawka wstawia w ten sam fragment kod, który wczytuje zmęczenie przez `movsx`, dodaje liczbę
w 32 bitach i przycina sumę, zanim zapisze bajt. Nowy kod ma 31 B, czyli mniej niż oryginalne 46 B,
więc wchodzi w to samo miejsce, a resztę zajmują `nop`-y. Oba skoki pomijające zmianę zmęczenia
celują tuż za koniec fragmentu, do jego środka nie skacze nic poza nim samym, a relokacji tam nie ma
(cały fragment adresuje przez `ebp`), więc żadnych adresów nie trzeba poprawiać. Nowy kod używa
tylko `eax` i `edx`, dokładnie jak oryginalny. Źródło asemblerowe (w komentarzu) i bajty obu
miejsc są w `clash_patcher/exe/profiles/dos_pl.py` przy `_TIREDNESS_SITES`: oba fragmenty różni tylko bajt
operandu ze slotem ramki, więc program składa je z jednego wzorca.

Sprawdzone emulatorem na wszystkich parach (zmęczenie 0–100) × (liczba −100…100): poprawka daje
zawsze `clamp(zmęczenie + liczba, 0, 100)` i różni się od oryginału **tylko** tam, gdzie bajt się
przekręcał (oryginał 0, poprawka 100).

Dlatego gdy poprawka jest włączona, zakładka „Świątynia i port” przestaje ostrzegać przy
`tired2` / `tired14` większych niż `GiftAmounts.TIREDNESS_SAFE_ADD` (27). Robi to
`MainWindow._link_tiredness_fix`: `GiftAmountsBox.tiredness_fixed` czyta stan przełącznika,
a `FixesTab.listeners` odświeża ostrzeżenie po każdym jego przestawieniu.

Wersji Windows poprawka nie obejmuje – adresy tych dwóch funkcji w `clash95.exe` nie były
sprawdzone na pliku (tak samo jak cała „siła darów”).

## Poprawka „Gniew Boży nie zawiesza walki”

Strona walki taktycznej, która przez dwie tury z rzędu nic nie zrobi (nie ruszy się, nie zaatakuje
i nie wystrzeli), dostaje **Gniew Boży**: jego funkcja (**plik 0x7AD50**, kod 0x41950) pokazuje
komunikat i błyskawicę, a potem każdemu z 22 slotów oddziałów walki należących do karanej strony
odejmuje losowo od 20 do 30 żołnierzy i oddział, któremu zostanie mniej niż jeden, oddaje funkcji
animacji śmierci (**plik 0x83EF3**, kod 0x4AAF3).

Ta funkcja dla jednostki **naziemnej** ustawia przezroczystość na 255 i kręci się w pętli
(od 0x83F6D), dopóki nie spadnie ona do zera:

```
while (przezroczystość != 0) {
    call 0x80CC5      // animacje bezczynności, dźwięk
    call 0x81149      // przerysowanie kafelka jednostki i kafelków sąsiednich
}
```

Przezroczystość zmienia jednak **tylko** kod rysujący jednostkę (0x7E77A), a kod przerysowania
kafelka (0x7FC3B) wychodzi od razu, gdy kafelek leży poza widokiem (`bitwa+0x328`, `bitwa+0x32C`,
widok ma 7 × 7 kafelków). Dla jednostki poza widokiem nic więc tej liczby nie rusza i **pętla nie
kończy się nigdy** – gra stoi, aż gracz ją zabije. Jednostki latające mają w tej samej funkcji
drugą pętlę, liczoną zegarem, i tego błędu nie mają.

Trafia w to przede wszystkim walka z komputerem: to komputer stoi czasem bezczynnie całą turę,
a jego oddziały rzadko są wtedy wszystkie w widoku.

Pozostałe miejsca wołające animację śmierci (animacja ataku 0x8314C, a przez nią atak wręcz i strzał)
robią najpierw to samo:

```
if (jednostka poza widokiem) {     // sprawdza to 0x7ABCA
    call 0x82B1E                   // widok := jednostka - 3, z przycięciem
    call 0x7FD80                   // przerysowanie całego widoku
}
```

Gniew Boży jest jedynym miejscem, które tego nie robi, i poprawka dokłada mu dokładnie te trzy
wiersze. Mieszczą się w pliku bez przenoszenia czegokolwiek, bo zaraz za wołaniem animacji śmierci
oryginał powtarza dwa zapisy, które ta funkcja i tak już zrobiła na swoim końcu
(0x8432B–0x84384): `typ := -1` w rekordzie oddziału i zwolnienie kafelka pola bitwy. Te **98
bajtów pod 0x7B0CA** poprawka zapisuje od nowa.

Cztery wpisy relokacji z tego zakresu (0x7B0D3, 0x7B0E7, 0x7B101, 0x7B109; typ 7, obiekt danych,
cel 0x7BF48 = stan bitwy) zostają co do bajtu na swoich miejscach: pierwszy jest operandem
instrukcji `add ebx, [bitwa]`, a trzy pozostałe nowy kod omija dwoma skokami. Tablica relokacji
się więc nie zmienia i nic w pliku się nie przesuwa – dopisanie własnego wpisu wymagałoby
przebudowania jej całej, tak jak przy tekstach darów. W środek zmienianego zakresu nic nie skacze:
oba skoki z początku pętli (0x7B08D i 0x7B0C8) celują w `jmp` pod 0x7B12C, czyli w pierwszy bajt
za zakresem, którego poprawka nie rusza, a w całym pliku nie ma ani jednego innego skoku w ten
zakres ani wpisu relokacji, który by w niego celował (sprawdzone na wszystkich 32 485 wpisach).

Nowy kod używa tylko `eax`, `edx` i `ebx`, a wołane funkcje gry odkładają `ebx` na stos. Źródło
asemblerowe: `tools/build_godanger_patch.py` (wymaga `pip install keystone-engine`); z podaną
ścieżką do `CLASH.EXE` sprawdza też oryginalne bajty i cztery wpisy relokacji w prawdziwym pliku.

Wersji Windows poprawka nie obejmuje – adresy tych funkcji w `clash95.exe` nie były sprawdzone
na pliku.

## Królowa: siła królestwa, powrót posła, zachcianki, nastrój, odejście i teksty (tylko DOS)

Zakładka „Królowa” zaczyna się od dwóch ustawień (siła królestwa i powrót posła, niżej), a dalej
ma ramki z zachciankami, nastrojem, królową komputera, odejściem królowej i tekstami (opisane
po nich). To zmiany zachowania gry, nie poprawki błędów. Królową
prowadzi osobna funkcja (**plik 0xA47A4**, kod 0x6B3A4), wołana na początku każdej tury gracza;
w 7. misji kampanii chrześcijańskiej (misja 6 pola `0x222F1`) gra pomija ją w całości. Stan
królowej leży w rekordzie gracza pod `+0x58B`, w kodzie `[eax+0x22883]`: `0` = jeszcze nieżonaty,
`-1` = nigdy (odmowa albo ucieczka), `1..9` = nastrój. Numer tury następnego zdarzenia leży pod
`+0x58D`, w kodzie `[eax+0x22885]` (16 bitów; u żonatego gracza to zachcianki co 5–8 tur). Przy
stanie `0` i dostatecznej sile królestwa gra losuje portret, odtwarza `p_posla` i pokazuje okno
z propozycją (**plik 0x9C4BB**). Komputer zawsze się zgadza, więc do odmowy nie dochodzi nigdy.
Odmowa gracza zapisuje `-1` i poseł nie wraca już do końca gry. Nowa gra zeruje cały świat gry
(kod pod 0x9F864), więc u nieżonatego gracza pole `+0x58D` ma wartość 0.

### Minimalna siła królestwa

```
0xA481C  A1 F4 45 07 00         mov  eax, [0x745F4]   ; numer gracza  <- wpis relokacji
0xA4821  E8 8F F6 FE FF         call 0x93EB5          ; siła królestwa
0xA4826  3D E8 03 00 00         cmp  eax, 1000
0xA482B  0F 8C D0 00 00 00      jl   0xA4901          ; mniej: w tej turze bez posła
```

Program zapisuje dword pod **plik 0xA4827** (liczba ze znakiem, bo skok to `jl`; zakres 0–99 999,
w oryginale 1000; przy 0 poseł przychodzi już w pierwszej turze gry). Przy wczytaniu sprawdza
bajty instrukcji pod 0xA481C, 0xA4821 i 0xA482B; jeśli wyglądają inaczej, ustawienie jest
wyłączone. To jedyne miejsce z tym progiem. Siłę królestwa liczy funkcja pod 0x93EB5: suma po
wszystkich zamkach i twierdzach gracza (funkcja pod 0x93DA3: złoto + chłopi + 200 za szpital, 400
za szkołę, 230 za kuźnię, 200 za koszary, 190 za warsztat + ceny licencji) plus złoto i chłopi
wiezieni w armiach. Próg obowiązuje też komputer: przy niższym wcześniej ma królową i potomków.

### Powrót posła po odmowie

Oryginał:

```
0xA47D3  50 E8 39 4D FC FF 83 C4 04     push eax / call 0x69512 / add esp, 4   ; dziennik (wyłączony)
0xA47DC  A1 EC 45 07 00                 mov  eax, [0x745EC]           ; <- wpis relokacji
0xA47E1  69 15 F4 45 07 00 8F 05 00 00  imul edx, [0x745F4], 0x58F    ; <- wpis relokacji
0xA47EB  01 D0                          add  eax, edx                 ; rekord gracza
0xA47ED  0F BE 80 83 28 02 00           movsx eax, byte [eax+0x22883] ; stan
0xA47F4  83 F8 FF                       cmp  eax, -1
0xA47F7  0F 84 2B 06 00 00              je   0xA4E28                  ; „nigdy”: koniec
0xA47FD  8B 15 EC 45 07 00              mov  edx, [0x745EC]           ; <- wpis relokacji
0xA4803  69 05 F4 45 07 00 8F 05 00 00  imul eax, [0x745F4], 0x58F    ; <- wpis relokacji
0xA480D  01 D0                          add  eax, edx                 ; rekord gracza drugi raz
0xA480F  80 B8 83 28 02 00 00           cmp  byte [eax+0x22883], 0
0xA4816  0F 85 EA 00 00 00              jne  0xA4906                  ; żonaty: nastrój, potomek, zachcianki
0xA481C  ...                            siła królestwa, portret, filmik, okno propozycji
0xA48E8  8B 15 EC 45 07 00              mov  edx, [0x745EC]           ; odmowa  <- wpis relokacji
0xA48EE  69 05 F4 45 07 00 8F 05 00 00  imul eax, [0x745F4], 0x58F    ; <- wpis relokacji
0xA48F8  01 D0                          add  eax, edx
0xA48FA  C6 80 83 28 02 00 FF           mov  byte [eax+0x22883], 0xFF ; stan := -1
0xA4901  E9 22 05 00 00                 jmp  0xA4E28                  ; koniec
```

Po zmianie (N ≥ 2):

```
0xA47D3  EB 07                          jmp  0xA47DC                  ; dziennik pominięty
0xA47D5  E9 2C 01 00 00                 jmp  0xA4906                  ; dla stanu 1..9 (cel loop niżej)
0xA47DA  90 90
0xA47DC  A1 EC 45 07 00                 mov  eax, [0x745EC]           ; bez zmian
0xA47E1  69 15 F4 45 07 00 8F 05 00 00  imul edx, [0x745F4], 0x58F    ; bez zmian
0xA47EB  01 C2                          add  edx, eax                 ; edx = rekord gracza, eax = świat
0xA47ED  0F BE 8A 83 28 02 00           movsx ecx, byte [edx+0x22883] ; ecx = stan
0xA47F4  41                             inc  ecx
0xA47F5  0F 84 2D 06 00 00              je   0xA4E28                  ; stan -1: koniec, jak w oryginale
0xA47FB  E2 D8                          loop 0xA47D5                  ; ecx = stan; różny od 0: 0xA4906
0xA47FD  EB 0A                          jmp  0xA4809                  ; omija dwa dwordy wpisów relokacji
0xA4809  8B 88 F6 22 02 00              mov  ecx, [eax+0x222F6]       ; cx = numer tury
0xA480F  66 3B 8A 85 28 02 00           cmp  cx, [edx+0x22885]        ; tura następnej propozycji
0xA4816  0F 82 E5 00 00 00              jb   0xA4901                  ; jeszcze nie pora: koniec
0xA481C  ...                            dalej bez zmian
0xA48E8  8B 1D EC 45 07 00              mov  ebx, [0x745EC]           ; odmowa: ebx = świat
0xA48EE  EB 04                          jmp  0xA48F4                  ; omija dword wpisu relokacji
0xA48F4  B8 NN NN NN NN                 mov  eax, N
0xA48F9  EB C9                          jmp  0xA48C4                  ; końcówka zgody, bez „stan := 5”
0xA48FB  90 (×6)
0xA4901  E9 22 05 00 00                 jmp  0xA4E28                  ; bez zmian
```

Końcówka, którą używa też zgoda:

```
0xA48C4  66 8B 9B F6 22 02 00           mov  bx, [ebx+0x222F6]        ; numer tury
0xA48CB  01 C3                          add  ebx, eax                 ; + N (po zgodzie: + losowe 5–8)
0xA48CD  ...                            eax = rekord gracza
0xA48DF  66 89 98 85 28 02 00           mov  [eax+0x22885], bx        ; tura następnej propozycji
0xA48E6  EB 19                          jmp  0xA4901
```

Odmowa zostawia więc stan `0` i wpisuje do `+0x58D` numer tury następnej propozycji: bieżąca
tura + N (przez końcówkę zgody pod 0xA48C4, tyle że bez „stan := 5”). Na początku tury gracza
w stanie `0` gra najpierw porównuje numer tury z tym polem (bez znaku, tak samo jak przy
zachciankach) i do czasu, aż ta tura nadejdzie, pomija wszystko dalej: nie liczy siły królestwa
i nie losuje portretu. Kto nigdy nie odmówił, ma w polu 0, więc pierwsza propozycja przychodzi
dokładnie jak w oryginale. Jeśli w turze T + N siła królestwa jest za mała, poseł przychodzi
w pierwszej późniejszej turze, w której wystarczy.

Miejsce na nowy kod: prawie każda instrukcja tej funkcji ma wpis relokacji, więc nic nie da się
przesunąć, a wolne miejsce na końcu sekcji kodu zajmuje poprawka „naziemne nie dołączają do
latających” (razem z polem rozmiaru obiektu LE pod `0x2D54`). Dlatego zmiana siedzi w samej
funkcji i bierze miejsce z wyłączonego wołania dziennika (0xA47D3), zbędnego drugiego wyliczenia
adresu rekordu gracza (0xA47FD–0xA480E) i krótszego testu stanu (`inc ecx` / `loop`). Wszystkie
dwordy wpisów relokacji zostają co do bajtu na swoich miejscach (nowy kod używa ich jako
operandów albo je omija skokami), więc tablica relokacji się nie zmienia. W zmieniane zakresy nic
nie skacze (sprawdzone na całej sekcji kodu i na wszystkich 32 485 wpisach relokacji). Nowy kod
zmienia tylko `ecx` i (przy odmowie) `ebx`, które funkcja odtwarza przy wyjściu. Źródło:
`tools/build_queen_patch.py`. Siedem miejsc (64 B) w profilu, `_QUEEN_RETRY_SITES`:

```
(0xA47D3, "50e8394dfcff83c404", "eb07 e92c010000 9090"),
(0xA47EB, "01d00fbe808328020083f8ff0f842b060000", "01c2 0fbe8a83280200 41 0f842d060000 e2d8"),
(0xA47FD, "8b15", "eb0a"),
(0xA4809, "8f05000001d080b883280200000f85ea000000", "8b88f6220200 663b8a85280200 0f82e5000000"),
(0xA48E9, "15", "1d"),
(0xA48EE, "6905", "eb04"),
(0xA48F4, "8f05000001d0c68083280200ff", "b8NNNNNNNN ebc9 909090909090"),
```

`NNNNNNNN` to N jako dword little endian, pod **plik 0xA48F5** (program zapisuje 1–255).

**N = 1** to jeden bajt zamiast nowego kodu: `FF` → `00` pod **plik 0xA4900** (argument
instrukcji spod 0xA48FA, `mov byte [eax+0x22883], 0`), czyli dawny przełącznik z zakładki
„Poprawki”, który z niej zniknął. Odmowa zostawia wtedy stan `0` i poseł wraca w każdej następnej
turze (nowy kod z N = 1 działa tak samo). Plik zmieniony tamtym przełącznikiem program pokazuje
jako włączone ustawienie z odstępem 1 tury i zapisuje bez zmian. Wyłączenie ustawienia przywraca
oryginalne bajty wszystkich miejsc.

Ten sam zapis „stan := -1” (`C6 80 83 28 02 00 FF`) występuje jeszcze w dwóch miejscach i zmiana
ich celowo nie rusza: **plik 0xA4A57** (królowa z nastrojem 1 odchodzi) oraz **plik 0x71344**
(kod niszczenia budynków, gdy gracz stracił ostatni). Te dwa przypadki nadal kończą sprawę na
zawsze.

Zapisane gry: odmowa zapisana w grze jako `-1` zostaje (zmiana działa od następnej odmowy, czyli
w praktyce od nowej gry). Zapis zrobiony z włączoną zmianą (stan `0`, następna propozycja w turze
T + N) wczytany w nieprzerobionej grze po prostu daje propozycję w każdej turze.

### Co sprawdzono

Narzędzie `tools/build_queen_patch.py` z podaną ścieżką do `CLASH.EXE` sprawdza oryginalne bajty,
brak wpisów relokacji w zmienianych zakresach, brak wpisów celujących w nie i brak skoków do nich
w sekcji kodu. Kod królowej z przerobionego pliku uruchomiono w emulatorze (unicorn) dla: wyłączone,
N = 1, 2, 5, 255 × progi 1000, 500, 0 × 12 sytuacji (180 przypadków: nigdy, za słaby, zgoda,
odmowa, czekanie, pora, komputer, żonaty) – wyniki zgodne z zamierzonymi, rejestry i stos
nienaruszone. **Nie** sprawdzono w działającej grze. Wersji Windows zmiana nie obejmuje – adresy
tych funkcji w `clash95.exe` nie były sprawdzone na pliku.

### Zachcianki: ceny i odstępy

Tablica 25 zachcianek leży w danych gry pod **plik 0x165414**: 25 wpisów po 14 B, w każdym `u16`
cena i trzy wskaźniki tekstu (polski, angielski, trzeci język). Oryginalne ceny: 30, 50, 200, 70,
25, 100, 100, 100, 100, 100, 20, 300, 70, 70, 70, 70, 35, 70, 500, 50, 40, 150, 50, 50, 20. Gra
losuje numer `Random(0, 24)`, pokazuje okno (**plik 0x9BC7E**; wynik 1 = zapłać, 0 = odmowa),
a „Tak” jest wyłączone, gdy cena przekracza złoto gracza. Program zapisuje ceny **1–9999**:
cena 0 pozwoliłaby „zapłacić” graczowi bez złota, a kod wydawania złota dzieli przez liczbę
zamków ze złotem (`idiv` pod 0x941E5), więc przy braku złota gra dzieliłaby przez zero. Komputer
zachcianek nie spełnia.

Trzy odstępy to **trzy osobne losowania** `Random(min, max)` w kodzie królowej (to samo `5–8`
w trzech miejscach, więc każdy ma własne ustawienie, bez zmian kodu, tylko operandy):

```
mov  edx, 8      ; BA 08 00 00 00   max
mov  eax, 5      ; B8 05 00 00 00   min
call 0x65BF6                        ; Random(min, max) = min + (stan mod (max + 1 - min))
```

| Ustawienie | Miejsce | Max / min w pliku | Zakres |
|---|---|---|---|
| następna zachcianka gracza (po każdej zachciance) | 0xA4D74 | 0xA4D7B / 0xA4D80 | min 2–255, max od min do 255 |
| pierwsza zachcianka po ślubie (**też komputer**: pierwszy wzrost nastroju) | 0xA48AF | 0xA48B6 / 0xA48BB | 1–255 |
| nastrój komputera | 0xA4DF2 | 0xA4DF9 / 0xA4DFE | 1–255 |

Max nie może być mniejszy od min (max = min − 1 dałoby dzielenie przez zero w losowaniu, plik
0x65C36–0x65C46). Dolny koniec odstępu zachcianki gracza to co najmniej **2**: przy 1 odmowa,
która obniża nastrój do progu odejścia, mogłaby wyznaczyć następną zachciankę na turę odejścia,
a okno prośby pojawiłoby się tuż po odejściu królowej (zapłata zmieniłaby stan z −1 na 0, czyli
„znów ślub”).

### Nastrój: kroki, progi i brak kary przy braku złota (`QueenMood`)

Nastrój to bajt `[rekord+0x22883]`. Oryginalny kod (plik): próg potomka `cmp eax, 9` pod 0xA491E,
próg odejścia `cmp eax, 1` pod 0xA4A2E; po zapłacie (0xA4D17–0xA4D3C) nastrój + 1, jeśli < 9;
po odmowie (0xA4D3F–0xA4D73) nastrój − 1, jeśli > 1; u komputera (0xA4DCC–0xA4DF1) nastrój + 1,
jeśli < 9 (`inc`/`dec` na bajcie). Próg potomka H występuje w trzech miejscach (sprawdzenie
potomka, ograniczenie po zapłacie, ograniczenie komputera), próg odejścia L i dolna granica
odmowy w kodzie odmowy, dlatego wszystko to jedno ustawienie `QueenMood` o wartości
`{pay, refuse, poor_free, ai_step, heir, leave, never_leave}`; w oryginale `1, 1, wyłączone,
1, 9, 1, wyłączone`. Zmienia się dziesięć miejsc (profil: `_QUEEN_MOOD_SITES`):

| Miejsce | Offset | Co |
|---|---|---|
| `heir` | 0xA491E | `cmp eax, H` |
| `leave` | 0xA4A2E | `cmp eax, L` |
| `decision` | 0xA4CED | `test eax, eax` + skok odmowy (przy braku kary skok w inne miejsce) |
| `pay_a`, `pay_b` | 0xA4D17, 0xA4D31 | zapłata: `mov al, [edx+0x22883]` / `add al, p` / `cmp al, H` / `jle` … `mov al, H` |
| `refuse_a`, `refuse_b` | 0xA4D4E, 0xA4D68 | odmowa: `cmp al, F` / `jle` / `sub al, r` … `cmp al, F` / `jge` / `mov al, F` |
| `ai_a`, `ai_b` | 0xA4DCC, 0xA4DE6 | komputer: jak zapłata z krokiem `a` |
| `tail` | 0x9BFC4 | koniec okna zachcianki: `mov edx, [ebp-0x10]` + 9 × `nop` |

`F` = próg odejścia L, a przy „nigdy nie odchodzi” L + 1 (odmowa nigdy nie obniża nastroju do
progu odejścia). Przy kroku 1 i oryginalnych progach program zostawia oryginalne bajty
formy „orig”. Dwordy sześciu wpisów relokacji (0xA4D27, 0xA4D2D, 0xA4D5E, 0xA4D64, 0xA4DDC,
0xA4DE2) zostają co do bajtu, a nowy kod omija je skokami. Wszystkie dziesięć zakresów
sprawdza `tools/build_queen_mood_patch.py` (asembler keystone, oryginalne bajty, brak wpisów
relokacji i skoków w zmienianych miejscach).

**Brak kary, gdy gracza nie stać.** Okno zachcianki trzyma w `[ebp-0x10]` flagę „Tak
wyłączone” (ustawianą pod 0x9BE8C/0x9BE95). Na końcu funkcji są 12 zbędnych bajtów: zapis
i odczyt `eax` (0x9BFC4); program zamienia je na `mov edx, [ebp-0x10]` i `nop`-y, więc okno
zwraca wynik w `eax` i flagę w `edx`. Skok odmowy z 0xA4CED trafia wtedy do kodu pod 0xA4D39,
który przy `edx` różnym od zera nie zmienia nastroju (`test edx, edx` / `je`). Dobrowolna odmowa
nadal kosztuje. Okno woła tylko jeden kod (0xA4CE8), więc zmiana `edx` niczemu nie szkodzi.

**Zakresy i dlaczego:** kroki zapłaty, odmowy i komputera 0–8; próg potomka 2–9; próg odejścia
od 1 do H − 1. Zapłata i krok komputera przycinają nastrój do H (≤ 9), odmowa nie schodzi
poniżej F (≥ 1), więc nastrój zawsze mieści się w 1–9. Okno dworu (plik 0xA42E6–0xA4324) bierze
opis z tablicy dziesięciu pozycji (0x165240, indeks = nastrój, stan −1 pokazuje jako 0) **bez
sprawdzania zakresu**; wyższy nastrój czytałby wskaźniki z bufora tekstów odejścia.

Nastrój po ślubie (bajt pod **0xA48AE**, instrukcja 0xA48A8) i po narodzinach (**0xA4991**,
instrukcja 0xA498B) to dwie osobne instrukcje `mov byte [eax+0x22883], 5`, 1–9, wspólne dla
gracza i komputera. Program wymaga w oknie, by leżały w L + 1 … H.

### Potomkowie: szansa na córkę

```
0xA4935  BA 64 00 00 00      mov  edx, 100
0xA493A  31 C0               xor  eax, eax
0xA493C  E8 B5 12 FC FF      call 0x65BF6      ; Random(0, 100): 101 wyników
0xA4941  83 F8 32            cmp  eax, 50
0xA4944  76 06               jbe  0xA494C      ; 0..50: córka (typ 0x22), inaczej syn 0x21
```

Córka to 51 z 101 wyników. Program ustawia liczbę D wyników dających córkę (0–101): dla D = 51
oryginalne bajty, dla innych `cmp eax, D` (bajt pod **0xA4943**) i `jb` zamiast `jbe` (bajt
`76` → `72` pod **0xA4944**). Losowania nie zmienia. Wspólne dla gracza i komputera.

### Odejście królowej: zemsta, próg i zaraza

Gdy nastrój spada do progu odejścia, stan := −1 (0xA4A57) i `Random(0, 3)` wybiera zemstę przez
tablicę skoków pod **plik 0xA4C14** (`jmp [cs:eax*4 + tablica]`, 0xA4C24): 0 = tylko odchodzi
(0xA4A72), 1 = złoto jednego zamku := 0 (0xA4AA1), 2 = zaraza (0xA4B1B), 3 = spalenie zamku
(0xA4B99). Cztery dwordy tablicy mają każdy **własny** wpis relokacji (typ 7, 32-bitowy cel
w obiekcie kodu, cele pod 0x1A68D, 0x1A696, 0x1A69F, 0x1A2AD). Program wpisuje do każdej z
czterech równie prawdopodobnych (po 25 %) pozycji adres wybranej zemsty i poprawia cel jej
wpisu relokacji; „cztery razy tylko odchodzi” wyłącza zemstę. `Random(0, 3)` i kod zemst
zostają bez zmian. **Długość zarazy** to trzy najmłodsze bity bajtu budynku:
`and byte [eax+0x7C89D], 0xF8` / `or byte [eax+0x7C89D], 5`; program zapisuje 1–7 operand
`or` (plik **0xA4B5E**). Próg odejścia i opcja „nigdy nie odchodzi” należą do nastroju (wyżej).

### Teksty królowej (`QueenTexts`)

42 trójki wskaźników {polski, angielski, trzeci język}: propozycja małżeństwa (1; trójka pod
0x164274), opisy nastroju w oknie dworu (10; 0x165240, po 12 B), komunikaty odejścia (4; 0x1653E4),
zachcianki (25; w tablicy 0x165414) i zwiastuny syna i córki (2; 0x165574, 0x165580). Każdy
wskaźnik ma dokładnie jeden wpis relokacji. Napisy leżą w **siedmiu obszarach** pliku (łącznie
9 830 B, w oryginale wypełnionych co do bajta) poprzedzielanych napisami dziennika, na które
powołuje się kod i które zostają: 0x149047–0x1491C0 (małżeństwo), 0x14A5D7–0x14ACDC (nastrój),
0x14AD63–0x14AE7F, 0x14AEAD–0x14AFED, 0x14B01B–0x14B191, 0x14B1BF–0x14B2B1 (cztery komunikaty
odejścia) i 0x14B2D1–0x14CBF5 (zachcianki, syn, córka). Układ A (kolejno, bez dzielenia, dalej do
następnego obszaru) odtwarza oryginalny plik bajt w bajt; gdy edytowane teksty się w nim nie
mieszczą, układ B (jednakowe teksty dzielą miejsce, każdy do pierwszego obszaru, w którym
się mieści); gdy i to nie wystarcza, zapis jest odrzucony. Część wpisów relokacji ma
**16-bitowy** cel (propozycja, nastrój, odejście, zachcianki 1–19 i polski tekst zachcianki 20),
więc taki tekst musi zaczynać się w pliku przed 0x14C400 (offset danych 0x10000); oba układy to
pilnują. Każdy tekst gra rysuje przez `vsprintf` do 256-bajtowego bufora, więc po sformatowaniu
ma najwyżej **255 B**; znak `%` jest zabroniony, z wyjątkiem jednego `%s` (nazwa zamku, do
10 znaków) w komunikatach odejścia 2–4. Szerokości okien: propozycja i zachcianka 350 px
(4 wiersze), okno dworu 320 px (5), odejście 350 px (5), narodziny 499 px (4).

### Czego program nie zmienia

- **Nastroju powyżej 9** (a więc i progu potomka powyżej 9): okno dworu czyta opis z tablicy
  dziesięciu pozycji bez sprawdzania zakresu.
- **Ceny zachcianki 0**: gracz bez złota „płaciłby”, a wydawanie złota dzieli przez liczbę
  zamków ze złotem (dzielenie przez zero).
- **Dolnej granicy odstępu zachcianki 1** (wyżej: zachcianka w turze odejścia).
- **Trzeciego języka tekstów**: gra go nie pokazuje; plik zostaje, program edytuje polski i angielski.
- **Misji, w których kod misji ustawia królową na sztywno**: nastrój 5 i następna tura 10
  w przygotowaniu 9. misji kampanii chrześcijańskiej, zamrożenie królowej komputera w misji 14
  i pominięcie królowej w misji 7.
- **Zapisanych gier**: stan już zapisany w grze zostaje taki, jaki był. Nastrój wyższy od
  obniżonego progu potomka H nie wywoła potomka: przy najbliższej zapłacie lub kroku komputera
  zostanie obcięty do H (w nowej grze taki nastrój nie powstaje). Odmowa zapisana jako −1 zostaje.

### Co sprawdzono (pozostałe ustawienia)

Na kopii pliku (`dos_pl`, 1 481 338 B), nie na oryginale:

- **Zachowanie w emulatorze (unicorn):** cała funkcja królowej (plik 0xA47A4) uruchomiona na
  przeniesionym obrazie programu (relokacje zastosowane) z podstawionymi funkcjami pomocniczymi
  (losowanie, okna, złoto, budynki; okno zachcianki zwraca wynik i, przy poprawce braku kary,
  flagę w `edx`). 3017 scenariuszy w 11 wariantach pliku (oryginał, wszystko zmienione, „nigdy nie
  odchodzi”, szansa na córkę 0 i 101, cztery układy zemsty, skrajne wartości, powrót posła
  z N = 1 i N = 5, próg 500 i 0) plus 7143 tur łańcuchowych: nastrój, następna tura, argumenty
  losowań, wołane funkcje, bity zarazy, wyzerowane złoto i zniszczony budynek zgodne z modelem;
  rejestry i stos po wyjściu odtworzone. Dla oryginalnego pliku model to dokładnie opis 5. sekcji
  dokumentu o królowej z rozpracowanego kodu gry. W próbach nastrój nie wyszedł poza 1–9.
- **Dezasembler (capstone):** wszystkie zmienione zakresy czterech przerobionych plików
  odpowiadają listingom z tego opisu.
- **Wszystko włączone:** każde ustawienie profilu (cztery poprawki, dary, mury, zmęczenie, kody,
  wszystkie królowej) na wartości inne niż oryginalne → zapis → ponowne wczytanie: brak problemów,
  wszystkie wartości odczytane. Wpisy relokacji: nadal 32 485, te same źródła; zmieniły się tylko
  cele wskaźników tekstów królowej, czterech wpisów tablicy skoków i wskaźników tekstów darów.
- **Powrót do oryginału:** same ustawienia królowej po przywróceniu wartości oryginalnych dają plik
  identyczny bajt w bajt (także teksty królowej); zapis wszystkich wartości oryginalnych do świeżo
  wczytanego pliku nic nie zmienia. Po przywróceniu wszystkich ustawień naraz (także darów) plik
  jest identyczny poza obszarem tekstów darów (0x142C7A–0x146606), ich wskaźnikami i celami ich
  wpisów relokacji: gdy teksty darów raz zmieniono, edytor darów układa ich pulę od nowa
  (powtarzające się teksty zapisuje raz), więc po cofnięciu zmiany teksty są te same, ale leżą pod
  innymi offsetami niż w oryginale. Gra pokazuje te same teksty; edytor darów działał tak już przed
  zakładką „Królowa”. Powrót posła z N = 1 działa razem z pozostałymi ustawieniami
  królowej (stan zostaje 0, bez sprawdzania następnej tury).
- **Narzędzia:** `tools/build_queen_patch.py` i `tools/build_queen_mood_patch.py` z kopią pliku
  (oryginalne bajty, brak wpisów relokacji w zmienianych zakresach i skoków w nie), a także
  pozostałe `tools/build_*_patch.py`; pętla 58 320 kombinacji odczytu i zapisu nastroju.

**Nie** sprawdzono w działającej grze: emulacja podstawia wołane funkcje, a sam koniec okna
zachcianki sprawdzono osobno (dezasembler i skrypty badawcze), nie w uruchomionej grze. Wersji
Windows zmiany nie obejmują.

## Zmiana „Rycerstwo i Ciężka jazda: zamienione ikonki i postacie”

To zmiana wyglądu, nie zasad (kod w zakładce „Poprawki”, przełącznik wyłączony na oryginalnym pliku).
W oryginale wygląd obu jednostek jest pomylony: na ekranie „Info” (`biginfo.pol\*.gfx`) Rycerstwo
ma skrzydła u ramion, a Ciężka jazda rogaty hełm i lancę, natomiast ikonki, postacie na mapie i w bitwie
są odwrotne. Po zmianie typ 6 (Ciężka jazda, sprite `cavh`) używa grafik typu 7 (Rycerstwo, `ryc`)
i odwrotnie.

Nazwy plików grafik gra składa z numeru typu. Sześć funkcji robi to tak samo:
`xor eax,eax; mov al,[typ]; imul eax,eax,0x58` (adres rekordu typu, 0x58 B na typ), a z rekordu bierze
nazwę sprite'a. Te 8 bajtów zamieniono na `mov al,[typ]; call 0xA63FA`, a nowa procedura zamienia 6 na 7
i 7 na 6, mnoży przez 0x58 i wraca.

| Początek funkcji | Zmieniane miejsce | Plik, który nazywa |
|---|---|---|
| 0x62E10 | 0x62E48 | `units_go\<n><gracz>.s32` (postać na mapie i w bitwie) |
| 0x62E7D | 0x62EB5 | `units_i\<n><gracz>_i.s32` (ikonka) |
| 0x62EF7 | 0x62F29 | `units_i\<n>g_i.s32` (ikonka w miejscach zamku) |
| 0x62F6C | 0x62F9E | `units_i\<n>c_i.s32` (portret w zamku) |
| 0x62FE1 | 0x63013 | `units_i\<n>c_i.pal` (jego paleta) |
| 0x63056 | 0x6308E | `units_at\<n><gracz>_a.s32` (animacja ataku) |

```
(0x62E48, "31c08a45f86bc058", "8a45f8e8aa350400")
(0x62EB5, "31c08a45f86bc058", "8a45f8e83d350400")
(0x62F29, "31c08a45fc6bc058", "8a45fce8c9340400")
(0x62F9E, "31c08a45fc6bc058", "8a45fce854340400")
(0x63013, "31c08a45fc6bc058", "8a45fce8df330400")
(0x6308E, "31c08a45f86bc058", "8a45f8e864330400")
(0xA63FA, "53515256575589e581ecec0300008945fc8b", "0fb6c08d50fa83fa01770383f0016bc058c3")
```

Procedura pod **plik 0xA63FA** (18 B) leży w funkcji, której gra nigdy nie woła:

```
0F B6 C0     movzx eax, al
8D 50 FA     lea   edx, [eax-6]
83 FA 01     cmp   edx, 1
77 03        ja    +3              ; inne typy bez zmian
83 F0 01     xor   eax, 1          ; 6 <-> 7
6B C0 58     imul  eax, eax, 0x58
C3           ret
```

W żadnym ze zmienionych zakresów nie ma wpisu relokacji i nic innego nie skacze do ich środka
(sprawdzone dla wszystkich wpisów tabeli relokacji). Dwie funkcje budujące nazwy dla strzałów i pocisków
zostały bez zmian: żadna z tych jednostek nie strzela i takie pliki nie istnieją.

Czego zmiana **nie** rusza:

- **Ekrany „Info”** (`biginfo.pol\*.gfx`): mają namalowaną nazwę jednostki, więc po zamianie
  pokazywałyby „CIĘŻKA JAZDA” przy Rycerstwie. Dzięki zamianie rysunek na nich zgadza się z ikonką.
- **Głosy i dźwięk uderzenia**: zostają przy nazwie jednostki. Z tego samego powodu zostaje numer
  klatki ataku, na której słychać uderzenie (rekord +0x4F: 2 i 0); dźwięk może się rozjechać z nową
  animacją do ok. 0,2 s.
- Nazwy, statystyki, ceny, produkcja i świątynie. Zapisy gier przechowują numer typu, więc stare
  zapisy od razu pokazują nowy wygląd.

Źródło asemblerowe: `tools/build_cavalry_patch.py` (wymaga `pip install keystone-engine`); z podaną
ścieżką do `CLASH.EXE` sprawdza też oryginalne bajty i brak wpisów relokacji. Wersji Windows zmiana
nie obejmuje – adresy tych funkcji w `clash95.exe` nie były sprawdzone na pliku.

## Zmęczenie: mnożniki „męczenie się” i „regeneracja jednostek pieszych” (tylko DOS)

Zakładka „Zmęczenie” ma dwa mnożniki 0,0–1,0, każdy w kroku 0,1 (suwak i pole liczbowe). Gra trzyma
liczby całkowite, a 10, 20 i 50 dzielą się przez 10, więc każdy krok 0,1 jest dokładny i nic się nie
zaokrągla. Wartość 1,0 zapisuje oryginalne bajty, więc plik jest identyczny co do bajtu.

Zmęczenie leży w rekordzie jednostki pod `+0x0A` (patrz poprawka „zmęczenie zatrzymuje się na 100”).

### Męczenie się jednostek (`TirednessGain`)

Cztery miejsca, w których gra dodaje całemu oddziałowi +10 (funkcja **plik 0x61CAF**): rozkaz
`mov edx, 10` (`BA 0A 00 00 00`) tuż przed wywołaniem. Program zapisuje w jego operandzie (bajt +1
instrukcji) liczbę 0–10.

| Offset instrukcji | Operand | Kiedy |
|---|---|---|
| 0x608C6 | 0x608C7 | tura skończona z mniej niż 4 PA (tylko gracz-człowiek) |
| 0x6B40B | 0x6B40C | walka oddziałów: atakujący |
| 0x6B421 | 0x6B422 | walka oddziałów: broniący się |
| 0x6BE22 | 0x6BE23 | atak na zamek lub twierdzę: atakujący |

Tak jak w oryginale: tylko gracz-człowiek męczy się za turę bez PA, a armia z dowódcą nigdy się nie męczy.
**Nie** jest skalowane +50 daru KSIĘGA PLAG (dar 14): to dar świątyni z własnym polem w zakładce
„Świątynia i port”, a skalowanie go tutaj pokazałoby w tym polu złą liczbę. Gdy ktoś inny zmienił
któryś z operandów na liczbę większą niż 10, `check` zgłasza to i ustawienie jest wyłączone.

### Regeneracja zmęczenia jednostek pieszych (`FootRecovery`)

Obejmuje oba odpoczynki na turę: −20 na mapie (jednostka, która w poprzedniej turze nie ruszyła się
i nie walczyła) i −50 w zamku lub twierdzy. Dary, które zdejmują zmęczenie, to pojedyncze zdarzenia
i zostają bez zmian. 1,0 = oryginał, 0,0 = jednostki piesze same nigdy nie odpoczywają (mogą utknąć na
zmęczeniu 100 bez PA; pomóc może tylko dar świątyni).

**Jednostki piesze.** Gra nie ma takiej klasy; oryginał traktuje wszystkie jednostki bojowe tak samo.
Przyjęta reguła: typy, których dźwiękiem ruchu w tabeli typów gry są kroki (`krok`, `krokh`, `krokb`),
czyli ID 0–4, 9, 10, 11, 15, 16, 17, 20, 21, 23, 24, 25: Pospolite ruszenie, Lekka piechota, Ciężka
piechota, Pikinier, Halabardnik, Łucznik, Kusznik, Muszkieter, Leśnik, Góral, Budowniczy, Cyklop, Troll,
Szkielet, Mag, Duch. Poza regułą: jazda (5–8), machiny (12–14), Czerw, Słoń, Skorpion i latające.
Maska bitów typów: `0x03B38E1F`.

**Odpoczynek na mapie.** Kod początku tury oddziałów (**plik 0x607F3**) woła funkcję dodającą zmęczenie
(**plik 0x61CAF**) z liczbą −20, ale tylko dla jednostek, które odpoczęły. Sprawdza to kod pod
**plikiem 0x60764** (70 B), używany tylko w tym wywołaniu. Nowy kod dla jednostki pieszej sam odejmuje
wybraną liczbę (obcina do 0) i odpowiada „nie”, więc gra pomija własne −20; dla pozostałych odpowiada
jak dawniej.

**Odpoczynek w budynkach.** Kod odpoczynku załogi (**plik 0x6FAFE**) woła pod **plikiem 0x6FB61**
funkcję dodającą zmęczenie jednej jednostce (**plik 0x61C1D**) z liczbą −50. Wywołanie `e8b720ffff`
zmieniono na `e81e0cffff`, czyli na krótką procedurę pod 0x60784 (w tych samych 70 bajtach), która
dla jednostek pieszych podmienia −50 i skacze do oryginalnej funkcji.

Kod pod 0x60764 (`NN` = 2 × kroki, `ZZ` = −5 × kroki jako bajt ze znakiem; 1,0 = 20 i −50):

```
oryginał: 6828000000e880c30c0053515256575589e581ec0c0000008945fc8b45fcf6400d027509c745f801000000
          eb07c745f8000000008b45f88945f48b45f489ec5d5f5e5a595bc3
szablon:  f6400d02 7511 e824000000 730d 80680aNN 7904 c6400a00 31c0 c3 b801000000 c3 e80a000000
          7303 6aZZ 5a e98a140000 51 52 0fb708 83f91f 7308 ba1f8eb303 0fa3ca 5a 59 c3 9090
```

```
060764  test byte [eax+0x0D], 2     ; ruszała się w ostatniej turze?
060768  jne  0x6077B                ; tak: bez odpoczynku
06076A  call 0x60793                ; jednostka piesza? (CF = 1: tak)
06076F  jae  0x6077E                ; nie: gra odejmuje 20 jak w oryginale
060771  sub  byte [eax+0x0A], NN    ; piesza: własna liczba
060775  jns  0x6077B
060777  mov  byte [eax+0x0A], 0     ; poniżej zera -> 0
06077B  xor  eax, eax
06077D  ret
06077E  mov  eax, 1
060783  ret
060784  call 0x60793                ; wejście dla zamków i twierdz
060789  jae  0x6078E
06078B  push ZZ                     ; piesza: ZZ zamiast −50
06078D  pop  edx
06078E  jmp  0x61C1D                ; oryginalna funkcja dodająca zmęczenie
060793  push ecx
060794  push edx
060795  movzx ecx, word [eax]       ; typ jednostki
060798  cmp  ecx, 0x1F              ; złoto, chłopi, dowódcy: nie piesze
06079B  jae  0x607A5
06079D  mov  edx, 0x03B38E1F        ; bit n = typ n chodzi pieszo
0607A2  bt   edx, ecx
0607A5  pop  edx
0607A6  pop  ecx
0607A7  ret
```

W zmienionych zakresach nie ma wpisów relokacji, nic innego do nich nie skacze i nie nakładają się na
żadną inną poprawkę. Źródło asemblerowe: `tools/build_footrest_patch.py` (wymaga `pip install keystone-engine`).

### Co sprawdzono

Własny kod gry (funkcje dodające i zdejmujące zmęczenie oraz budujące nazwy grafik) uruchomiono
w emulatorze z zapisanego, poprawionego pliku: dla zamiany, każdego kroku męczenia i każdego kroku
regeneracji (54 kombinacje, z innymi poprawkami włączonymi i wyłączonymi), a potem odczytano
ustawienia z powrotem i przywrócono plik. Zmian **nie** sprawdzono w uruchomionej grze: warto raz
obejrzeć obie jednostki na mapie, w bitwie i w zamku.

Wersji Windows zmiany nie obejmują – adresy tych funkcji w `clash95.exe` nie były sprawdzone na pliku.

## Dary świątyń i miejsc kultu: jak to działa w grze (tylko DOS)

Armia, która wejdzie na pole świątyni (religia chrześcijańska) albo miejsca kultu (pogańska),
dostaje **jeden wylosowany dar**. Wejście do świątyni obcej religii zawsze kończy się zniszczeniem
armii, a odwiedzona świątynia daje tylko komunikat. Cała obsługa to trzy rzeczy:

| Co | Funkcja | Rola |
|---|---|---|
| Wybór tabeli | kod wejścia do świątyni, 0x95535 | po religii (`gracz+0x27`) i po tym, czy gracz jest człowiekiem (`+0x1B`) |
| Losowanie wpisu | 0x9502C | ważone, z przesunięciem o jeden (niżej) |
| Wykonanie efektu | 0x950DB | instrukcja wyboru z 16 przypadkami (numery darów 0–15) |

### Cztery tabele

Wpis ma 24 bajty: `{i32 numer daru, i32 waga, i32 obrazek, 3 × wskaźnik na tekst (PL, EN, DE)}`,
a lista kończy się wpisem z numerem daru `-1`.

| Tabela | Adres w pamięci | Offset w pliku | Wpisów | Suma wag |
|---|---|---|---|---|
| świątynia (gracz) | 0x135C3C | **0x16203C** | 16 | 160 |
| świątynia (komputer) | 0x135F3C | **0x16233C** | 14 | 140 |
| miejsce kultu (gracz) | 0x135DD4 | **0x1621D4** | 14 | 140 |
| miejsce kultu (komputer) | 0x1360A4 | **0x1624A4** | 12 | 120 |

Tabele leżą w pliku jedna za drugą, więc **liczby wpisów nie da się zmienić** bez przenoszenia
tabel i dopisywania relokacji. Edytowalne są numer daru, obrazek i waga każdego istniejącego wpisu;
waga 0 praktycznie wyłącza wpis.

Kolejność wpisów można zmieniać strzałkami w kolumnie „Kolejność” (zamiana z sąsiednim wpisem).
Program zamienia wtedy dar, obrazek i wagę, a gdy edycja tekstów jest dostępna, także teksty wpisu,
które przy zapisie trafiają na nowe miejsca tak samo jak tekst zmieniony ręcznie (patrz niżej).
Jeśli tekstów w danym pliku zmienić nie można, zostają na swoich miejscach, bo kolumna z tekstem ma
pokazywać to, co gra naprawdę wypisze. Dla gry kolejność ma znaczenie tylko na brzegach tabeli:
pierwszy wpis dostaje jedną szansę więcej, a ostatni jedną mniej (patrz „Losowanie i dokładne szanse”).

Numer daru nie ma nic wspólnego z tekstem wpisu. Po zmianie efektu komunikat w grze zostaje stary.
Dlatego ostatnia kolumna tabeli pokazuje tekst, który gra naprawdę wypisze, a przycisk „Zmień…”
pozwala go poprawić (jak, o tym w następnym punkcie).

### Opisy darów (teksty)

Każdy wpis ma trzy wskaźniki na tekst: polski, angielski i trzeci. Gra wybiera je numerem języka,
a polska wersja ma język 0, więc pokazuje tekst polski; trzeci wskaźnik prowadzi w tym pliku zawsze
do tekstu pustego. **Offset tekstu w pliku = wskaźnik
z wpisu + 0x13C400** (loader DOS/4GW dolicza bazę obiektu danych). Kodowanie to Mazovia.

**Wspólny obszar.** Wszystkie 168 wskaźników (56 wpisów × 3) prowadzą w jeden ciągły obszar
**0x142C7A–0x146606**, czyli 14 732 bajty, wypełniony co do bajtu: tekst kończy się zerem, a zaraz
za nim zaczyna się następny. Żadnego tekstu nie da się więc wydłużyć w miejscu. Program traktuje
ten obszar jako pulę i przy zapisie układa go od nowa:

* teksty jeden za drugim, od 0x142C7A, każdy z bajtem zerowym na końcu;
* **takie same teksty zapisywane są raz**. W oryginale powtórzeń jest 56 (te same opisy mają np.
  tabele gracza i komputera), a same puste trzecie teksty to 56 bajtów. Dzięki temu oryginalne
  teksty zajmują po ułożeniu **6 978 z 14 732 bajtów**: na dłuższe opisy jest ponad dwa razy tyle
  miejsca, ile zajmują. Program pokazuje zajętość pod tabelą i w okienku edycji, a zapisu, który
  by się nie zmieścił, nie wykona (błąd zamiast uszkodzonego pliku);
* reszta puli jest zerowana, więc kolejne zapisy tych samych tekstów nie zmieniają już ani bajtu.

**Dlaczego trzeba ruszyć relokacje.** Wskaźnik w pliku to offset wewnątrz obiektu danych, ale
prawdziwy adres wpisuje do pamięci loader DOS/4GW i bierze go **nie z tych bajtów, a z wpisu
relokacji**: `{gdzie, obiekt, offset celu}`. Zmiana samego dworda we wpisie tabeli nic by nie dała –
loader nadpisałby go z powrotem. Program zmienia oba miejsca: dword we wpisie tabeli i 16-bitowy
offset celu w tablicy relokacji. Wszystkie 168 wskaźników mają tam wpis typu 7 (32-bitowy offset)
z 16-bitowym celem, a cała pula leży poniżej 0x10000 obiektu danych, więc rozmiary wpisów
relokacji się nie zmieniają i nic w pliku się nie przesuwa. Przy otwarciu pliku program
sprawdza to wszystko (każdy wskaźnik ma swój wpis relokacji o zgodnym celu, każdy tekst leży w puli,
a w samej puli loader nie wpisuje żadnego adresu) i przy pierwszej niezgodności wyłącza edycję tekstów,
zamiast psuć plik. **Pula nie jest przenoszona ani powiększana**. Wyjście poza nią wymagałoby 32-bitowych
celów w relokacjach, czyli przesunięcia całej tablicy relokacji.

**Jak gra rysuje ten tekst.** Kod okienka daru (0x94DDC) rysuje pergamin z `temple.s32` (klatka 0x16,
329×178 px, od y = 150, i klatka 0x17 obok niej, 311×168 px, od y = 156, co daje razem x 0–639,
y 150–327), obrazek daru (wszystkie klatki 58×39 px) w (294, 285), czyli x 294–351, y 285–323,
i tekst czcionką 0x11 między x = 0x46 i x = 0x239, od y = 0xD2, z wyrównaniem 6: zawijanie po słowach, każdy wiersz wyśrodkowany (kod rysujący tekst, 0x59CC7). Program liczy to dokładnie tak samo, bo ma w sobie szerokości klatek tej czcionki, i pokazuje gotowy podgląd wierszy. Stąd ostrzeżenia:

| Liczba wierszy | Co się stanie |
|---|---|
| 1–4 | jak w oryginale (najdłuższy tekst oryginału, MIECZ GŁUPCÓW, ma 226 znaków i 4 wiersze) |
| 5–6 | 5. wiersz zaczyna się na y = 290, a 6. na y = 310, więc przechodzą przez obrazek daru, a szósty wystaje poniżej dolnej krawędzi prawej połowy pergaminu (y 323) |
| 7 i dalsze | gra rysuje je poniżej okienka, a okienko przy zamykaniu odtwarza tylko y 150–327, więc resztę widać na mapie, dopóki gra jej nie przerysuje |

Dwie pułapki, których program nie przepuszcza:

* **Znak `%`**: gra podaje tekst (i każdy złamany wiersz osobno) jako **wzorzec do `printf`**
  (kod wypisujący tekst), więc `%` byłby potraktowany jak polecenie formatowania: w okienku
  pojawiłaby się przypadkowa liczba albo gra by się wysypała.
* **Znaki bez klatki w tej czcionce** (0xE2–0xFF strony Mazovia): gra czyta wtedy nagłówek klatki
  spod offsetu 0, dostaje szerokość 0x1000 i łamie wiersz na takim znaku, nic nie rysując.
  Wszystkie polskie litery klatki mają.

Enter w polu edycji wstawia bajt 0x0A, czyli wymusza złamanie wiersza. Słowa dłuższego od wiersza gra nie dzieli: wypisuje pusty wiersz i gubi po jednym znaku, aż słowo się zmieści, a program o tym ostrzega.

Obrazek (pole +8) to numer klatki, a zarazem numer dźwięku
(przy `-1` gra bierze dźwięk 7 i nie rysuje obrazka). Lista w programie podaje 0–21 i 24, bo
tylko dla nich w grze są dźwięki; 23 to tło okienka daru, a 22 nie ma
ani dźwięku, ani znanego zastosowania. Klatka 18 (okuta tarcza z czaszką) istnieje, ale w oryginale
nie jest używana.

### Losowanie i dokładne szanse

```
S = suma wag
r = losowa liczba od 0 do S-1
acc = 0; i = 0
pętla: acc += waga[i]; jeśli acc >= r → wybrany jest wpis i; i++
```

`r = 0` zawsze trafia w pierwszy wpis, więc **pierwszy wpis ma o jedną szansę więcej**, niż wynika
z jego wagi, a **ostatni o jedną mniej** (`r` nie dochodzi do `S`). Program liczy to dokładnie tym
samym wzorem co gra. Liczba szans wpisu *i* to
`max(0, min(suma(0..i), S-1) − suma(0..i-1))`, plus 1 dla wpisu pierwszego, i pokazuje ją
w kolumnie „Szansa”. (Sprawdzone przez porównanie z przejściem wszystkich wartości `r`.)

**Pułapka w misjach 2, 6, 12 i 16** (czyli w misjach 3 i 7 obu kampanii, rozpisane niżej).
Dla gracza-człowieka kod wejścia do świątyni (0x95535) losuje tam
w pętli `while (dar != 0 && dar != 15)`, czyli do trafienia na „nowy oddział” albo „brak efektu”.
Jeśli w tabeli gracza żaden **osiągalny** wpis (szansa > 0) nie ma daru 0 ani 15, pętla nigdy się
nie skończy i gra się zawiesi. Program traktuje to jako błąd i nie pozwala zapisać takiego pliku.

### Które to misje 2, 6, 12 i 16

Pole gry `0x222F1` (w wersji DOS `świat+0x222F1`, `int` bez wyrównania) trzyma **numer misji
kampanii liczony od zera**: 0–9 to kampania chrześcijańska (mapy `k_*`), 10–19 pogańska (mapy `p_*`),
a `-1` oznacza grę poza kampanią (potyczka / gra wieloosobowa). Numer pokazywany graczowi
to `numer % 10 + 1`, więc cztery wartości, na które patrzy kod tworzący nowy oddział (0x94AFF), to misje 3 i 7 obu
kampanii:

| `0x222F1` | Kampania | Misja w grze | Mapa | Cel misji |
|---|---|---|---|---|
| 2 | chrześcijańska | 3 | `k_mapa3l.map` | Zdobyć zamek przeciwnika |
| 6 | chrześcijańska | 7 | `k_mapa7z.map` | Odbić królową |
| 12 | pogańska | 3 | `p_mapa3z.map` | Zdobyć zamek przeciwnika |
| 16 | pogańska | 7 | `p_mapa7j.map` | Zdobyć najbardziej zaawansowany technologicznie zamek władcy Kalev |

W wersji DOS to cztery porównania pod `0x94BD4`, `0x94BE4`, `0x94BF4` i `0x94C04`; trafienie
któregokolwiek z nich przestawia losowanie z listy 5 pozycji pod `0x161FFC` (w oryginalnym
pliku potwory: Ważka, Cyklop, Troll, Skorpion, Szkielet) na listę 7 pozycji pod `0x162010`
(w oryginale ludzie: Lekka piechota, Ciężka piechota, Pikinier, Halabardnik, Lekka jazda,
Rycerstwo, Dragon). Warunek nie patrzy na właściciela armii, więc obie listy obowiązują tak samo
gracza i komputer. Ten sam zestaw misji włącza natomiast opisaną wyżej pętlę przelosowywania daru,
a ta już tylko dla gracza-człowieka.

Niezależnie od tych list dwie świątynie mają **sztywny** skład daru 0, czyli 4 pozycje pod `0x16202C`,
w oryginale Taran + 3 × Budowniczy. Dostaje go każdy, kto do nich wejdzie: w misji 2 świątynia
na polu (95, 16), w misji 12 na polu (58, 77). Tej listy program nie udostępnia do zmiany.

### Numery darów i liczby wpisane w kod

Kod wykonujący dar (0x950DB) nie czyta żadnej tabeli wartości. Wszystkie liczby są operandami instrukcji.
Te same liczby obowiązują gracza i komputer (oba przechodzą przez tę funkcję) oraz zakopane skarby,
które korzystają z tych samych numerów darów.

| Dar | Efekt | Liczba w kodzie (offset w pliku) | Oryginalnie | Zakres w programie |
|---|---|---|---|---|
| 0 | nowy oddział (losowe jednostki z list powyżej) | najmniej 0x94B24, najwięcej 0x94B1F | 1–5 | 1–10 |
| 1 | grom (armia ginie) | — | — | — |
| 2 | usunięcie zmęczenia | zmęczenie 0x95162 | −100 | −100…100 |
| 3 | wzrost morale (dar fabularny, tylko skarby) | morale 0x951A9 | +20 | −20…20 |
| 4 | uzdrowienie | zdrowie := 0x9521B | 100 | 0–100 |
| 5 | uzdrowienie i wypoczynek | zdrowie := 0x9528C, zmęczenie := 0x95297 | 100, 0 | 0–100 |
| 6 | doświadczenie (więcej) | liczba nożyków 0x952E9 | 3 | 0–99 |
| 7 | wzrost morale | morale 0x95331 | +2 | −20…20 |
| 8 | doświadczenie (mniej) | liczba nożyków 0x95384 | 2 | 0–99 |
| 9 | złoto | 0x953D5 | 100 | 1–1000 |
| 10 | złoto | 0x953F2 | 200 | 1–1000 |
| 11 | złoto | 0x9542C | 50 | 1–1000 |
| 12 | złoto | 0x9540F | 300 | 1–1000 |
| 13 | spadek morale | morale 0x95440 | −20 | −20…20 |
| 14 | klątwa | morale 0x95487, zmęczenie 0x95499 | −1, +50 | −20…20, −100…100 |
| 15 | brak efektu | — | — | — |

Skąd te zakresy:

* **Morale** mieści się w 0–20 (kod pod 0x61D9C dodaje do bajtu ze znakiem i przycina),
  więc ±20 to cały sensowny zakres i nie ma ryzyka przepełnienia.
* **Zmęczenie** mieści się w 0–100 (kod pod 0x61C1D, tak samo). Dodanie więcej niż
  **27** przekręca bajt ze znakiem jednostkom, które są już zmęczone, i przycięcie daje im 0 zamiast
  100. Ten sam błąd ma oryginalna KSIĘGA PLAG z +50. Program o tym ostrzega, ale nie blokuje.
* **Zdrowie i zmęczenie daru 5** są wpisywane wprost w pola jednostki (bez przycinania), więc 0–100.
* **Złoto**: kod pod 0x94CCE tworzy oddział ze złotem po 100 sztuk na jednostkę, a oddział ma
  najwyżej 10 jednostek, stąd maksimum 1000. Wartość 0 dałaby pusty oddział.
* **Nożyki**: to liczba obrotów pętli dodającej doświadczenie. 3 nożyki = 1 poziom, najwyższy poziom
  to 3, więc 9 wystarcza, żeby jednostka bez doświadczenia od razu doszła na szczyt.
* **Liczba jednostek** daru 0: bufor kodu tworzącego nowy oddział (0x94AFF) i limit oddziału to 10 jednostek.

---

## Mury: jak to działa w grze (DOS, Windows analogicznie)

Mur ma trzy poziomy; gra pokazuje je graczowi jako 1–3 (`b+0x1a5` plus 1), zamek startuje na
poziomie 0, twierdza na 1. Wszystkie dane murów leżą w jednej tabeli pod adresem `0x1339D8`
w pamięci gry (**plik: 0x15FDD8** w wersji DOS), trzy wpisy po 4 bajty:

| Pole | Rozmiar | Znaczenie |
|---|---|---|
| +0 | u16 | wytrzymałość: mnożnik ×/256 obrażeń **zadawanych murom** (427, 341, 256; im mniej, tym mocniejszy mur) |
| +2 | u8 | liczba tur rozbudowy **do** tego poziomu |
| +3 | u8 | koszt rozbudowy **do** tego poziomu w sztukach złota |

Oryginalna zawartość: `AB 01 00 00 | 55 01 05 01 | 00 01 0A 01`.

| Operacja | Funkcja | Co robi |
|---|---|---|
| Czy można rozbudować | 0x70D52 | `poziom < 2` **i** `poziom < technologia−1` **i** licznik `b+0x1ad` == 0 |
| Zlecenie rozbudowy | 0x70DD4 | czyta wpis `poziom+1`: jeśli skarbiec ≥ koszt, to `b+0x1ad = tury` i `skarbiec −= koszt` |
| Odliczanie | 0x6F919 | raz na turę właściciela: `b+0x1ad −= 1`, a przy zerze `poziom += 1` |

* Rozbudowa z poziomu L czyta wpis L+1, a poziom jest zawsze < 2, więc gra czyta tylko czas
  i koszt wpisów 1 i 2, czyli **cztery bajty**. Czasu i kosztu wpisu 0 nie czyta nigdy (nie da się
  „rozbudować do poziomu 0”), dlatego zakładka ich nie pokazuje.
* Poziom 2. wymaga 2., a poziom 3. wymaga 3. poziomu technologicznego zamku.
* Koszt jest czytany jako bajt **bez znaku** i porównywany ze skarbcem też bez znaku, więc cały
  zakres 0–255 działa poprawnie (200 nie zamienia się w liczbę ujemną dodającą złoto).
* Licznik tur musi być ≥ 1. Przy 0 gra pobrałaby złoto, licznik od razu byłby zerowy, mur nigdy by
  się nie podniósł, a „Rozbuduj mury” dalej byłoby aktywne, czyli studnia bez dna. Dlatego pole
  czasu ma minimum 1.
* Tych bajtów nie czyta żadne inne miejsce w kodzie (sprawdzone na deasemblacji), a kod zlecenia
  rozbudowy (0x70DD4) jest wołany tylko z dwóch miejsc: z menu zamku (0x72973) i z obsługi
  reguły AI `rozbudowa_murow` (0xA9CAC). Nowe wartości obowiązują więc i gracza, i komputer. Komputer nie ma
  tu zniżki, jaką ma na licencje i budynki.
* Menu „Rozbuduj mury” **nie pokazuje ceny** (inaczej niż menu budowy, gdzie podpowiedzi typu
  „400 sztuk zlota” są osobnymi tekstami w pliku), więc po zmianie ceny nigdzie w grze nie zostaje
  stara liczba. Kliknięcie przy zbyt małym skarbcu po prostu nic nie robi, bez komunikatu, tak samo
  jak w oryginale.
* Wytrzymałości (pole +0) program nie zmienia; służą mu za znacznik rozpoznawczy tabeli.
  W wersji Windows adres tabeli nie był sprawdzony na pliku, dlatego `WallTable` dostaje tam
  `offset=None` i szuka jej po bajtach `AB 01 00 00 55 01 ?? ?? 00 01 ?? ??` (w pliku DOS taki wzór
  występuje dokładnie raz). Gdy nie znajdzie albo znajdzie kilka miejsc, ustawienie się wyłącza.

---

## Łączenie i dzielenie: jak to działa w grze (DOS, Windows analogicznie)

„Oddział” w grze to dowolna grupa 1–10 jednostek stojąca na jednym polu. Pojedyncza jednostka to oddział
z jedną jednostką. Gra nie rozróżnia „jednostki” i „oddziału”, rozróżnia tylko **rodzaj operacji**:

| Operacja | Funkcja | Minimum PA (sprawdzane) | Koszt PA (odejmowany) |
|---|---|---|---|
| Cały zaznaczony oddział (także 1-osobowy) dołącza do innego | 0x746EB | 0x74851 | 0x7485E |
| Część jednostek oddziału przechodzi na **puste** sąsiednie pole | 0x74B38 → 0x748CE | 0x74A48 | 0x74DAD |
| Część jednostek oddziału przechodzi do **sąsiedniego oddziału** | jw. | 0x74A9F | 0x74DAD |

- Minimum dotyczy najmniejszej liczby PA wśród **przenoszonych** jednostek; jednostki oddziału docelowego
  nie są sprawdzane ani karane.
- Krzyżyk na ikonce zaznaczonej jednostki na dolnym pasku (DOS 0x3BDF1, Win 0x4236C7) ma osobne
  porównanie z 4: PA ≥ 4 → szary, mniej → czerwony. Program ustawia je razem z minimum dzielenia.
- Przejście części jednostek do sąsiedniego oddziału to dla gry rozdzielenie, kosztuje 0x74DAD,
  koszt łączenia 0x7485E nie jest wtedy naliczany.
- Wszystkich jednostek oddziału nie da się przenieść przez „rozdzielenie”, bo wtedy działa łączenie całego oddziału.
- Kara to zwykłe odejmowanie bajtu bez pilnowania zera. Jeśli minimum jest mniejsze niż koszt, jednostka
  z liczbą PA pomiędzy nimi przekręca się na ok. 250 PA i potem przechodzi każde kolejne sprawdzenie.
  (Wyjątek: łączenie w wersji Windows obcina karę do posiadanych PA.)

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
| Poprawki | Naziemne nie dołączają do latających nad niedostępnym terenem (nowy kod + 2–3 wstawki) | 0x2D54, 0x74847, 0x74A92, kod 0x13B820 | 0x22076, 0x2211B, 0x223C9, kod 0xE8C20 |
| | Zmęczenie zatrzymuje się na 100, a nie przekręca na zero (2 × 46 B kodu) | 0x61C7A, 0x61D5A | — |
| | Gniew Boży nie zawiesza walki (98 B kodu) | 0x7B0CA | — |
| | Po odmowie ślubu poseł z propozycją małżeństwa wraca (1 bajt z 7-bajtowej instrukcji) | 0xA48FA | — |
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

## Zmiana „po odmowie ślubu poseł z propozycją małżeństwa wraca”

To nie jest poprawka błędu, tylko zmiana zachowania gry (kod nadal jest w zakładce „Poprawki”).
Królową prowadzi osobna funkcja (**plik 0xA47A4**, kod 0x6B3A4), wołana na początku każdej tury
gracza; w 7. misji kampanii chrześcijańskiej (misja 6 pola `0x222F1`) gra pomija ją w całości.
Stan królowej leży w rekordzie gracza pod `+0x58B`, w kodzie `[eax+0x22883]`: `0` = jeszcze
nieżonaty, `-1` = nigdy (odmowa albo ucieczka), `1..9` = nastrój. Przy stanie `0` i sile
królestwa co najmniej 1000 (liczy ją funkcja pod 0x93EB5) gra losuje portret, odtwarza `p_posla`
i pokazuje okno z propozycją (**plik 0x9C4BB**). Komputer zawsze się zgadza, więc do zapisu odmowy nie
dochodzi nigdy. Gracz, który odmówi, dostaje `-1` i poseł nie wraca już do końca gry:

```
0xA4891  83 7D FC 00                    cmp  dword [ebp-4], 0          ; odpowiedź z okna
0xA4895  74 51                          je   0xA48E8                   ; „nie”
0xA4897  ...                            stan := 5, następne zdarzenie za 5–8 tur (losowo)
0xA48E6  EB 19                          jmp  0xA4901
0xA48E8  8B 15 EC 45 07 00              mov  edx, [0x745EC]            ; wpis relokacji
0xA48EE  69 05 F4 45 07 00 8F 05 00 00  imul eax, [0x745F4], 0x58F     ; wpis relokacji
0xA48F8  01 D0                          add  eax, edx
0xA48FA  C6 80 83 28 02 00 FF           mov  byte [eax+0x22883], 0xFF  ; stan := -1
0xA4901  E9 22 05 00 00                 jmp  0xA4E28                   ; koniec funkcji
```

Zmiana to jeden bajt: `C6 80 83 28 02 00 FF` → `C6 80 83 28 02 00 00` pod **plik 0xA48FA**,
czyli argument `FF` → `00` pod **plik 0xA4900**. Stan `0` to ten sam, od którego zaczyna każdy
gracz, więc w następnej turze gra wchodzi w tę samą gałąź i składa propozycję jeszcze raz –
dopóki gracz się nie zgodzi (stan `5`) albo siła królestwa nie spadnie poniżej 1000. Nic innego
nie musi się ruszać: w zakresie 0xA48FA–0xA4900 nie ma ani jednego wpisu relokacji (najbliższe to
0xA48EA i 0xA48F0, operandy dwóch instrukcji wyżej), długość i położenie instrukcji zostają takie
same i nic nie skacze w jej środek. Wyłączenie zmiany przywraca `FF`, czyli oryginał co do bajtu.

Ten sam bajt `C6 80 83 28 02 00 FF` występuje w pliku jeszcze dwa razy i zmiana celowo ich nie
rusza: **plik 0xA4A57** (królowa z nastrojem 1 odchodzi) oraz **plik 0x71344**
(kod niszczenia budynków, gdy gracz stracił ostatni). Te dwa przypadki nadal kończą sprawę na
zawsze – zmiana dotyczy wyłącznie odmowy.

Między kolejnymi propozycjami nie ma przerwy (poseł wraca w każdej następnej turze), bo gałąź
stanu `0` kończy się skokiem do 0xA4E28 jeszcze przed sprawdzeniem licznika następnego zdarzenia
(`+0x22885`). Odliczanie wymagałoby dodatkowych instrukcji, a w tej funkcji nie ma na nie
miejsca: prawie każda jej instrukcja ma wpis relokacji, więc nic nie da się przesunąć, a jedyne
wolne miejsce na końcu sekcji kodu jest już zajęte przez poprawkę „naziemne nie dołączają do
latających” razem z polem rozmiaru obiektu LE pod `0x2D54`.

W zapisanej grze, w której gracz już odmówił, stan `-1` siedzi w samym zapisie i zmiana go nie
cofnie – działa od następnej odmowy, czyli w praktyce od nowej gry.

Wersji Windows zmiana nie obejmuje – adresy tej funkcji w `clash95.exe` nie były sprawdzone
na pliku.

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

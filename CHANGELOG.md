# Historia zmian

Numer wersji jest w `clash_patcher/version.py`, widać go w tytule okna i w zakładce „Informacje”.

## Niewydane
- Zmęczenie: nowa zakładka z mnożnikiem „Męczenie się jednostek” (0,0–1,0, krok 0,1, domyślnie 1,0
  = oryginał). Skaluje cztery miejsca, w których gra dodaje +10: tura skończona z mniej niż 4 PA
  (tylko gracz), walka oddziałów (atakujący i broniący się) i atak na zamek lub twierdzę. Dar
  KSIĘGA PLAG (+50) ma osobne pole i zostaje bez zmian. Tylko wersja DOS.
- Zmęczenie: mnożnik „Regeneracja zmęczenia jednostek pieszych” (0,0–1,0, krok 0,1, domyślnie 1,0
  = oryginał). Skaluje odpoczynek jednostek chodzących pieszo (16 typów, m.in. piechota, łucznicy,
  muszkieterowie): −20 na mapie i −50 w zamku lub twierdzy. Przy 0,0 same nie odpoczywają.
  Pozostałe jednostki odpoczywają jak dotąd. Tylko wersja DOS.
- Poprawki: nowa zmiana „Rycerstwo i Ciężka jazda: zamienione ikonki i postacie”. W oryginale
  ikonki, postacie na mapie i w bitwie oraz animacje ataku obu jednostek są pomylone względem
  ekranu „Info”. Po włączeniu Rycerstwo i Ciężka jazda zamieniają się wyglądem; nazwy, statystyki,
  ceny, głosy i ekrany „Info” zostają. Tylko wersja DOS.
- Królowa: nowa zakładka z dwoma ustawieniami. „Minimalna siła królestwa, przy której
  przychodzi poseł” z propozycją małżeństwa: w oryginale 1000, do ustawienia 0–99 999;
  obowiązuje też komputer, który propozycję zawsze przyjmuje. „Po odmowie ślubu poseł
  z propozycją małżeństwa wraca”: w oryginale odmowa zapisuje graczowi stan królowej „nigdy”
  i poseł nie wraca do końca rozgrywki, a po włączeniu propozycja wraca co ustawioną liczbę
  tur (1–255, domyślnie 5), dopóki gracz się nie zgodzi; ucieczka obrażonej królowej i utrata
  wszystkich budynków nadal kończą sprawę na zawsze. Zastępuje przełącznik o tej samej nazwie
  z zakładki „Poprawki”, który z niej zniknął: plik zmieniony tamtym przełącznikiem (jeden
  bajt pod 0xA4900) program pokazuje jako włączone ustawienie z odstępem 1 tury. Tylko wersja
  DOS.
- Królowa: zakładka rozszerzona o ustawienia wszystkich stron życia królowej (tylko wersja DOS;
  każde czyta wartość z pliku, ma zakres i przywraca oryginalne bajty po ustawieniu oryginału):
  - Zachcianki: cena każdej z 25 próśb (1–9999, w oryginale 20–500) i ich teksty (polski
    i angielski); odstęp do następnej zachcianki gracza (w oryginale losowo 5–8 tur, min. 2,
    max. 255); odstęp do pierwszej zachcianki po ślubie (5–8, 1–255; dotyczy też komputera);
    zmiana nastroju po zapłacie i po odmowie (w oryginale +1 i −1, kroki 0–8) oraz opcja „bez
    kary, gdy nie stać gracza” (przy wyłączonym przycisku „Tak” odmowa nie obniża nastroju).
  - Nastrój i potomkowie: nastrój po ślubie i po narodzinach (w oryginale 5, 1–9; dotyczą też
    komputera), próg potomka (w oryginale 9, 2–9; także komputer) i podział na synów i córki
    (w oryginale 51 z 101 wyników losowania to córka, do ustawienia 0–101).
  - Królowa komputera: krok wzrostu nastroju (w oryginale +1, 0–8; 0 = bez potomków) i odstęp
    między wzrostami (w oryginale 5–8 tur, 1–255).
  - Odejście królowej: próg odejścia (w oryginale 1), opcja „nigdy nie odchodzi”, zemsta dla każdej
    z czterech równie prawdopodobnych możliwości (tylko odchodzi / zabiera złoto / zaraza /
    podpala zamek; cztery razy „tylko odchodzi” wyłącza zemstę) i długość zarazy (w oryginale 5,
    1–7).
  - Teksty: propozycja małżeństwa, 10 opisów nastroju w oknie dworu, 4 komunikaty o odejściu
    i zwiastuny narodzin syna i córki (polski i angielski, kodowanie Mazovia, max. 255 bajtów
    po sformatowaniu, w komunikatach o odejściu jedno `%s` = nazwa zamku). Teksty królowej
    i zachcianek dzielą wydzielone obszary pliku; licznik pokazuje, ile miejsca zostało.
  Nastrój zawsze mieści się w 1–9, bo okno dworu wybiera jego opis z tablicy dziesięciu pozycji
  bez sprawdzania zakresu; wyższego maksimum program nie oferuje. Zmiany sprawdzono na kopii
  pliku (bajty, dezasembler, wpisy relokacji, emulacja całej funkcji królowej), **nie** w
  działającej grze.
- Poprawki: nowa poprawka „Gniew Boży nie zawiesza walki”. W oryginale Gniew Boży, który dobije
  oddział stojący poza widokiem pola bitwy, zawiesza grę w animacji jego śmierci (animacja
  posuwa się tylko wtedy, gdy gra rysuje ginącą jednostkę). Trafia w to przede wszystkim walka
  z komputerem. Po włączeniu gra przed animacją przewija widok do ginącego oddziału, tak samo
  jak przy każdej innej śmierci. Tylko wersja DOS.
- Narzędzia: źródła asemblerowe nowych zmian kodu gry są w `tools/`: `build_godanger_patch.py`
  (Gniew Boży), `build_cavalry_patch.py` (Rycerstwo i Ciężka jazda), `build_footrest_patch.py`
  (regeneracja jednostek pieszych), `build_queen_patch.py` (powrót posła po odmowie)
  i `build_queen_mood_patch.py` (nastrój królowej).
  Z podaną ścieżką do `CLASH.EXE` sprawdzają też oryginalne bajty i wpisy relokacji w pliku.
- Kod podzielony na pakiet `clash_patcher` (warstwy `exe/`, `manual/`, `ui/`) zamiast dwóch
  plików po ~1,5 tys. linii; adresy każdej wersji gry w osobnym pliku, każda zakładka
  w osobnym module. Program działa tak samo, zmienia się tylko polecenie uruchomienia:
  `python -m clash_patcher` (`uruchom.bat` jak dotąd).
- Świątynia i port: kolejność wpisów w tabelach darów można zmieniać strzałkami w nowej kolumnie
  „Kolejność” (zamiana z sąsiednim wpisem). Dar, przedmiot, waga i tekst przechodzą razem; tekst
  zostaje na miejscu tylko wtedy, gdy w danym pliku tekstów nie da się zmienić. Kolejność zmienia
  szanse tylko na brzegach tabeli: pierwszy wpis ma o jedną szansę więcej, niż wynika z jego wagi,
  a ostatni o jedną mniej. Tylko wersja DOS.
- Okno programu: szary tekst pomocniczy jest czytelny także w ciemnym motywie, wiersze tabel darów
  mają zwykłą wysokość (tekst daru w jednym wierszu, całość w podpowiedzi), a okno otwiera się
  w rozmiarze 1280 × 864 zamiast 900 × 760. W tytule okna oraz na listach jednostek i darów
  zamiast półpauzy jest dwukropek.
- Poprawki: nowa poprawka „Zmęczenie zatrzymuje się na 100, a nie przekręca na zero”. W oryginale
  dodanie więcej niż 27 zmęczenia może przekręcić licznik mocno zmęczonej jednostki i zamiast kary
  dać jej pełny wypoczynek. Trafia w to KSIĘGA PLAG (+50) przy zmęczeniu 78 lub większym.
  Po włączeniu zmęczenie dochodzi najwyżej do 100, a zakładka „Świątynia i port” przestaje
  ostrzegać przed takimi wartościami. Tylko wersja DOS.
- Świątynia i port: wiadomo już, w których misjach gra losuje z osobnej listy jednostek: w 3. i 7.
  misji obu kampanii. Ustawienie nazywa się teraz „Świątynia: wariant z misji 3 i 7 obu kampanii”
  (wcześniej „wariant w wybranych misjach”), a jego opis ma tabelę z mapami i celami tych misji.
- Opisy: długie szare opisy przy polach są teraz w osobnych oknach pod ikoną ⓘ (przy tytule ramki
  albo w prawym górnym rogu niektórych zakładek). Okno mówi, co ustawienie zmienia w grze, a niżej
  podaje szczegóły techniczne: offsety w pliku, instrukcje i źródło informacji.
- Dokumentacja: `CLASH_EXE_CONFIG.md` opisuje nowe ustawienia i poprawki (adresy, listingi kodu),
  układ pakietu, dodawanie opisów ⓘ oraz misje 3 i 7 obu kampanii. Większość adresów funkcji gry
  to teraz offsety w pliku zamiast adresów w pamięci.

## 1.1.0 – 2026-11-09
- Punkty akcji: minimum dzielenia ustawia teraz także kolor krzyżyka na ikonce jednostki
  na dolnym pasku. Wcześniej po zmianie minimum (np. na 8) krzyżyk był szary już od 4 PA,
  chociaż odłączyć jednostki się nie dało.
- Numer wersji w tytule okna i w zakładce „Informacje”.
- Wydania: tag `vX.Y.Z` musi zgadzać się z `version.py` (dziś `clash_patcher/version.py`).

## 1.0.0 – 2026-11-05
Pierwsza wersja (stan po scaleniu PR #1): świątynia, port i dary, kuźnia/warsztat/poziomy, mury,
punkty akcji, premia za okopanie, poprawka „naziemne nie dołączają do latających”, kody,
budowanie pliku .exe przez GitHub Actions.

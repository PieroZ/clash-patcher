# Clash: konfigurator pliku .exe

<img width="961" height="288" alt="Poprawki" src="https://github.com/user-attachments/assets/028c7666-b1b0-4882-9424-75e23c323a4b" />
<img width="902" height="792" alt="KuzniaWarsztatPoziomy" src="https://github.com/user-attachments/assets/797cfc1e-9ace-4ef8-817e-a5b58486003d" />
<img width="902" height="792" alt="SwiatyniaPort" src="https://github.com/user-attachments/assets/862baa32-1171-4fb3-9f31-eb832b57a8b4" />


Narzędzie z interfejsem graficznym (PySide6) do zmiany ustawień zaszytych w pliku wykonywalnym gry
Clash (LONGSOFT), bez ręcznego grzebania w edytorze hex.

Obsługiwane wersje (rozpoznawane po rozmiarze pliku):

| Wersja | Plik | Rozmiar |
|---|---|---|
| DOS, polska (GOG) | `LONGSOFT\CLASH\CLASH.EXE` | 1 481 338 B |
| Windows | `clash95.exe` | 1 232 384 B |

## Co można zmienić

- **Świątynia i port**: jakie jednostki można wylosować (także osobna lista, z której świątynie
  losują w misjach 3 i 7 obu kampanii),
  wszystkie dary świątyń i miejsc kultu (co, z jakim prawdopodobieństwem i z jakim przedmiotem –
  osobno dla obu religii oraz dla gracza i komputera, z możliwością przestawiania kolejności wpisów
  strzałkami) i siła każdego daru (złoto, morale, zmęczenie,
  zdrowie, doświadczenie, liczba jednostek w nowym oddziale).
- **Opisy darów**: treść komunikatu, który gra pokazuje w okienku daru świątyni i miejsca kultu
  (osobno polski i angielski, przycisk „Zmień…” w tabeli darów). Program pokazuje na bieżąco, jak gra
  złamie wiersze tą samą czcionką i szerokością co w grze, ostrzega, gdy tekst wyjdzie za pergamin
  albo na obrazek daru, i pilnuje wspólnego limitu miejsca, bo wszystkie opisy leżą w pliku w jednym
  ciągu, więc dłuższy opis trzeba opłacić skróceniem innego (albo tekstu angielskiego, którego polska
  wersja gry nie pokazuje).
- **Kuźnia, warsztat, poziomy**: które jednostki wymagają kuźni / warsztatu i jaki minimalny poziom zamku.
- **Mury**: koszt (0–255 sztuk złota) i czas (1–255 tur) rozbudowy muru do 2. i 3. poziomu.
- **Punkty akcji**: koszt i wymagane minimum PA przy dzieleniu i łączeniu oddziałów.
- **Walka**: premia za okopanie (oryginalne ×1,25 albo stałe +N).
- **Zmęczenie**: dwa mnożniki 0,0–1,0 (krok 0,1), oba domyślnie 1,0 = oryginał. *Męczenie się*:
  ile zmęczenia jednostka dostaje za walkę i za turę skończoną z mniej niż 4 punktami akcji
  (1,0 = +10, 0,5 = +5, 0,0 = wcale). *Regeneracja zmęczenia jednostek pieszych*: ile zmęczenia
  schodzi im na początku tury (1,0 = −20 na mapie i −50 w zamku, 0,0 = same nie odpoczywają).
  Tylko wersja DOS.
- **Królowa**: minimalna siła królestwa, przy której przychodzi poseł z propozycją małżeństwa
  (w oryginale 1000; dotyczy też komputera), i powrót posła po odmowie: w oryginale odmowa jest
  ostateczna, a po włączeniu propozycja wraca co ustawioną liczbę tur (1–255), dopóki gracz się
  nie zgodzi. Dalej w zakładce: *zachcianki* (cena i tekst każdej z 25, odstępy między nimi, zmiana
  nastroju po zapłacie i odmowie, brak kary, gdy gracza nie stać), *nastrój i potomkowie* (nastrój
  po ślubie i narodzinach, próg potomka, szansa na córkę), *królowa komputera* (krok i odstęp
  wzrostu nastroju), *odejście królowej* (próg odejścia, „nigdy nie odchodzi”, zemsta, długość
  zarazy) i *teksty królowej* (propozycja, opisy nastroju, komunikaty o odejściu i narodzinach).
  Nastrój zawsze mieści się w 1–9. Tylko wersja DOS.
- **Poprawki**: poprawki błędów gry i drobne zmiany zachowania: blokada exploita z dołączaniem jednostek
  naziemnych do latających stojących nad wodą / kraterem; przekręcanie się zmęczenia (dodanie
  więcej niż 27 zmęczenia daje zmęczonym jednostkom zerowe zmęczenie zamiast kary – trafia w to
  oryginalna KSIĘGA PLAG z +50); zawieszanie się gry, gdy Gniew Boży dobije w walce taktycznej
  oddział stojący poza widokiem (najczęściej w walce z komputerem); a także zmiana
  nieobowiązkowa: zamiana miejscami ikonek i postaci Rycerstwa i Ciężkiej jazdy
  (w oryginale są pomylone; nazwy, statystyki i ekrany „Info” zostają bez zmian).
- **Kody**: treść 11 kodów (cheatów) wbudowanych w grę.

Przy tytule każdej ramki (i w prawym górnym rogu niektórych zakładek) jest ikona **ⓘ**.
Otwiera okno z całym opisem danego ustawienia: co dokładnie zmienia w grze, a niżej szczegóły
techniczne: offsety w pliku, instrukcje i to, skąd dana informacja pochodzi. Przy świątyni jest
tam np. tabela czterech misji, w których gra losuje z innej listy jednostek.

Dzięki temu samo okno programu zostaje czyste, bo przy polach nie ma ścian szarego tekstu.
Do zmieniania wartości opisy nie są potrzebne, więc nie zaglądaj tam, jeśli wiesz, co ustawiasz.

## Wersje

Aktualny numer wersji jest w `clash_patcher/version.py` (widać go też w tytule okna programu), lista zmian
w [CHANGELOG.md](CHANGELOG.md). Gotowy plik `.exe` każdej wersji jest w zakładce *Releases* na GitHubie.

## Uruchomienie

**Najprościej (Windows):** zainstaluj Pythona z https://www.python.org/downloads/ (w instalatorze zaznacz
„Add python.exe to PATH”), pobierz to repozytorium (Code → Download ZIP, rozpakuj) i kliknij dwa razy
`uruchom.bat`. Za pierwszym razem doinstaluje się PySide6 (chwilę to trwa). Plik `CLASH.EXE` można też
przeciągnąć myszką na `uruchom.bat`, a otworzy się od razu.

**Ręcznie:** w **wierszu poleceń Windows** (Start → wpisz `cmd`), nie w oknie Pythona `>>>`:

```
cd ŚCIEŻKA\DO\clash-patcher
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m clash_patcher %SCIEZKA_DO_PLIKU% (np. "C:\Games\Clash\LONGSOFT\CLASH\CLASH.EXE")
```

Ścieżkę do gry można pominąć i otworzyć plik przyciskiem „Otwórz”.

Przed pierwszym zapisem program tworzy kopię `NAZWA.EXE.bak` (przycisk „Przywróć oryginał” ją odtwarza).
Przy otwarciu każde ustawienie jest weryfikowane. Jeśli bajty w pliku nie wyglądają jak w znanej wersji gry,
ustawienie zostaje wyłączone zamiast uszkodzić plik.

## Budowanie pliku .exe

Gotowy `.exe` nie wymaga od użytkownika ani Pythona, ani PySide6. Najnowszy buduje się na GitHubie przy każdej zmianie (zakładka **Actions** → „Build exe” → artefakt `clash-exe-config`), a po wypchnięciu tagu `v*` (np. `v1.0`) trafia dodatkowo do wydania
w **Releases**.

Lokalnie, w **wierszu poleceń Windows**:

```
cd ŚCIEŻKA\DO\clash-patcher
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt -r requirements-build.txt
python build_exe.py
```

Wynik: `dist\clash-exe-config.exe`, jeden plik, bez okna konsoli.

Przydatne opcje: `--onedir` (katalog z plikami zamiast jednego `.exe`, za to szybszy start),
`--console` (zostawia okno konsoli, widać wtedy komunikaty o błędach), `--icon PLIK.ICO`,
`--name NAZWA`. Pełna lista: `python build_exe.py --help`.

## Pliki

| Plik | Opis |
|---|---|
| `uruchom.bat` | uruchamianie dwuklikiem (tworzy venv i instaluje zależności) |
| `clash_patcher/` | cały program (uruchomienie: `python -m clash_patcher`) |
| `clash_patcher/exe/` | plik gry: co gdzie w nim leży i jak to odczytać i zapisać |
| `clash_patcher/exe/profiles/` | adresy osobno dla każdej wersji gry (`dos_pl.py`, `win95.py`) |
| `clash_patcher/manual/` | opisy ustawień i szczegóły techniczne okienek ⓘ |
| `clash_patcher/ui/` | interfejs graficzny: widgety, zakładki (`ui/tabs/`), okno główne |
| `CLASH_EXE_CONFIG.md` | tabela adresów, opis poprawek, jak dodać nowe znalezisko |
| `tools/build_nofly_patch.py` | źródło asemblerowe poprawki „naziemne nie dołączają do latających” (`pip install -r requirements-dev.txt`) |
| `tools/build_godanger_patch.py` | źródło asemblerowe poprawki „Gniew Boży nie zawiesza walki” (jw.; z podaną ścieżką do `CLASH.EXE` sprawdza też bajty i wpisy relokacji w pliku) |
| `tools/build_cavalry_patch.py` | źródło asemblerowe zamiany Rycerstwa i Ciężkiej jazdy (jw.; z podaną ścieżką do `CLASH.EXE` sprawdza też bajty i wpisy relokacji) |
| `tools/build_footrest_patch.py` | źródło asemblerowe regeneracji zmęczenia jednostek pieszych (jw.) |
| `tools/build_queen_patch.py` | źródło asemblerowe powrotu posła po odmowie (zakładka „Królowa”; jw., z podaną ścieżką do `CLASH.EXE` sprawdza też bajty, wpisy relokacji i skoki w pliku) |
| `tools/build_queen_mood_patch.py` | źródło asemblerowe zmian nastroju królowej (zakładka „Królowa”; jw., z podaną ścieżką do `CLASH.EXE` sprawdza też bajty, wpisy relokacji i skoki w pliku) |
| `build_exe.py` | budowanie `clash-exe-config.exe` z pakietu `clash_patcher` (PyInstaller) |
| `.github/workflows/build-exe.yml` | budowanie `.exe` na GitHub Actions przy każdej zmianie |

Repozytorium nie zawiera plików gry (`.exe`, zapisów `.DAT`).

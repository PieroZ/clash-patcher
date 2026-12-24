# Historia zmian

Numer wersji jest w `clash_patcher/version.py`, widać go w tytule okna i w zakładce „Informacje”.

## Niewydane
Nowe ustawienia i poprawki działają tylko w wersji DOS. Zakresy, adresy i listingi kodu są
w oknach ⓘ i w `CLASH_EXE_CONFIG.md`.

- Królowa: nowa zakładka. Ustawienia: siła królestwa, przy której przychodzi poseł z propozycją
  małżeństwa (w oryginale 1000), jego powrót po odmowie co 1–255 tur (w oryginale nie wraca), ceny
  i częstość zachcianek, nastrój, potomkowie, królowa komputera, odejście i zemsta królowej oraz
  polskie i angielskie teksty. Część ustawień dotyczy też komputera. Zmiany sprawdzono na kopii
  pliku i w emulatorze, **nie** w działającej grze.
- Zmęczenie: nowa zakładka z mnożnikami 0,0–1,0 (1,0 = oryginał) dla męczenia się jednostek
  i dla odpoczynku jednostek pieszych (16 typów, m.in. piechota i łucznicy).
- Poprawki, trzy nowe przełączniki:
  - „Gniew Boży nie zawiesza walki”: w oryginale gra zawiesza się, gdy Gniew Boży dobije oddział
    poza widokiem pola bitwy, najczęściej w walce z komputerem.
  - „Zmęczenie zatrzymuje się na 100, a nie przekręca na zero”: w oryginale KSIĘGA PLAG może dać
    mocno zmęczonej jednostce pełny wypoczynek zamiast kary.
  - „Rycerstwo i Ciężka jazda: zamienione ikonki i postacie”: w oryginale ich grafiki są pomylone
    względem ekranu „Info”. Nazwy i statystyki zostają.
- Świątynia i port: kolejność darów w tabelach można zmieniać strzałkami. „Wariant w wybranych
  misjach” nazywa się teraz „wariant z misji 3 i 7 obu kampanii”.
- Okno programu: opisy ustawień są pod ikoną ⓘ, szary tekst jest czytelny w ciemnym motywie,
  a okno jest większe (1280 × 864).
- Kod podzielony na pakiet `clash_patcher`. Nowe polecenie uruchomienia: `python -m clash_patcher`
  (`uruchom.bat` jak dotąd). Źródła asemblerowe zmian kodu gry są w `tools/`.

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

# Historia zmian

Numer wersji jest w `clash_patcher/version.py`, widać go w tytule okna i w zakładce „Informacje”.

## Niewydane
- Kod podzielony na pakiet `clash_patcher` (warstwy `exe/`, `manual/`, `ui/`) zamiast dwóch
  plików po ~1,5 tys. linii; adresy każdej wersji gry w osobnym pliku, każda zakładka
  w osobnym module. Program działa tak samo, zmienia się tylko polecenie uruchomienia:
  `python -m clash_patcher` (`uruchom.bat` jak dotąd).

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

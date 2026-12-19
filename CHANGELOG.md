# Historia zmian

Numer wersji jest w `clash_patcher/version.py`, widać go w tytule okna i w zakładce „Informacje”.

## Niewydane
- Poprawki: nowa zmiana „Po odmowie ślubu poseł z propozycją małżeństwa wraca”. W oryginale
  propozycja małżeństwa pojawia się raz, w pierwszej turze z siłą królestwa co najmniej 1000,
  a odmowa zapisuje graczowi stan królowej „nigdy”, więc poseł nie wraca do końca rozgrywki
  (a z nim potomkowie, których królowa rodzi co kilka tur). Po włączeniu odmowa zostawia stan
  „jeszcze nieżonaty” i propozycja wraca w każdej następnej turze gracza, dopóki ten się nie
  zgodzi; ucieczka obrażonej królowej i utrata wszystkich budynków nadal kończą sprawę na
  zawsze. Jeden bajt pod 0xA4900, tylko wersja DOS.
- Poprawki: nowa poprawka „Gniew Boży nie zawiesza walki”. W oryginale Gniew Boży, który dobije
  oddział stojący poza widokiem pola bitwy, zawiesza grę w animacji jego śmierci (animacja
  posuwa się tylko wtedy, gdy gra rysuje ginącą jednostkę). Trafia w to przede wszystkim walka
  z komputerem. Po włączeniu gra przed animacją przewija widok do ginącego oddziału, tak samo
  jak przy każdej innej śmierci. Tylko wersja DOS.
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

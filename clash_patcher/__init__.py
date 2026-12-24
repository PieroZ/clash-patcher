"""Clash Patcher: zmiana ustawien zaszytych w pliku .exe gry Clash (LONGSOFT).

Uruchomienie:  python -m clash_patcher [sciezka/do/CLASH.EXE]

Uklad pakietu, od warstwy najnizszej:

    plural.py   odmiana polskich slow po liczbie (uzywaja jej wszystkie warstwy)
    exe/        plik gry: co gdzie w nim lezy i jak to odczytac i zapisac.
                Sama logika - bez Qt i bez HTML-a.
    manual/     teksty dla czlowieka: krotkie opisy pol i szczegoly techniczne,
                ktore program pokazuje w okienkach pod ikona "i".
    ui/         interfejs graficzny (PySide6): widgety, zakladki, okno glowne.

Warstwa wyzsza korzysta z nizszej, nigdy odwrotnie.
"""
APP_NAME = "Clash Patcher"

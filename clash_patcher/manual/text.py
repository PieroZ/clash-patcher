"""Krotkie opisy znalezisk: co dane ustawienie zmienia w grze.

Program pokazuje je obok pol i na gorze okienek "i". Szczegoly techniczne
(offsety, instrukcje) sa osobno, w details.py.
"""
from clash_patcher.exe.gifts import GiftAmounts


NOTE_SPLIT_ICON = (
    "To samo minimum steruje kolorem krzyżyka na ikonce zaznaczonej jednostki na dolnym pasku "
    "(czerwony = za mało PA, żeby ją odłączyć)."
)

DESC_NO_GROUND_ON_FLY = (
    'Blokuje exploit: dołączanie jednostek naziemnych do oddziału latającego, który stoi nad wodą, k'
    'raterem lub innym terenem niedostępnym dla piechoty. Przy łączeniu oddziałów i przy przenoszeni'
    'u części jednostek do sąsiedniego oddziału gra sprawdza teraz, czy dołączane jednostki mogłyby '
    'wejść na pole docelowego oddziału (tak samo jak przy zwykłym ruchu). Jeśli nie, akcja jest odr'
    'zucana tak jak przy braku punktów akcji. Łączenie przy rozstawianiu armii na starcie scenariusza ni'
    'e jest sprawdzane.'
)

TITLE_TIREDNESS_ADD = "Zmęczenie zatrzymuje się na 100, a nie przekręca na zero"

DESC_TIREDNESS_ADD = (
    'Poprawia błąd: gra dodaje zmęczenie w bajcie ze znakiem i dopiero wynik przycina do 0–100, '
    f'więc dodanie więcej niż {GiftAmounts.TIREDNESS_SAFE_ADD} przekręca bajt jednostkom, które są '
    'już zmęczone, i zamiast kary daje im zerowe zmęczenie. Trafia w to oryginalna KSIĘGA PLAG '
    '(dar 14, +50 zmęczenia): oddział o zmęczeniu 78 lub większym dostaje po niej pełny wypoczynek '
    'zamiast klątwy. Po włączeniu poprawki gra liczy sumę na liczbach 32-bitowych i dopiero ją '
    'przycina, więc zmęczenie dochodzi najwyżej do 100 i nie spada. Poza tym jednym przypadkiem '
    'nic się nie zmienia: każda wartość, która i tak nie przekręcała bajtu, daje dokładnie ten sam '
    'wynik co w oryginale. Poprawka obejmuje oba miejsca kodu, które dodają zmęczenie, więc działa '
    'na dary świątyń, miejsc kultu i zakopanych skarbów, a także na zmęczenie z walki, z początku '
    'tury i z odpoczynku oddziału w zamku.'
)

HOW_TIREDNESS_ADD = (
    '<p>Zmęczenie leży w rekordzie jednostki pod <code>+0x0A</code> jako bajt ze znakiem i w całej '
    'grze mieści się w 0–100. Dodają je dwa miejsca w kodzie o takiej samej treści: kod dodający '
    'zmęczenie jednej jednostce (funkcja od <code>0x61C1D</code>, wskaźnik jednostki trzyma '
    'w <code>[ebp-0x0C]</code>) i kod robiący to samo po kolei każdej jednostce oddziału (funkcja '
    'od <code>0x61CAF</code>, wskaźnik w <code>[ebp-0x14]</code>). Zmieniany fragment ma w obu '
    '46 bajtów; w pierwszym leży pod <code>0x61C7A</code> i wygląda tak:</p>'
    '<pre>'
    '8A 45 F8       mov   al, [ebp-0x08]        ; liczba do dodania\n'
    '8B 55 F4       mov   edx, [ebp-0x0C]\n'
    '00 42 0A       add   [edx+0x0A], al        ; tu przekręca się bajt\n'
    '8B 55 F4       mov   edx, [ebp-0x0C]\n'
    '0F BE 52 0A    movsx edx, byte [edx+0x0A]\n'
    '85 D2          test  edx, edx\n'
    '7D 07          jge   0x61C95\n'
    '8B 45 F4       mov   eax, [ebp-0x0C]\n'
    'C6 40 0A 00    mov   byte [eax+0x0A], 0    ; poniżej zera -&gt; 0\n'
    '8B 45 F4       mov   eax, [ebp-0x0C]\n'
    '0F BE 40 0A    movsx eax, byte [eax+0x0A]\n'
    '83 F8 64       cmp   eax, 0x64\n'
    '7E 07          jle   0x61CA8\n'
    '8B 45 F4       mov   eax, [ebp-0x0C]\n'
    'C6 40 0A 64    mov   byte [eax+0x0A], 0x64 ; powyżej 100 -&gt; 100'
    '</pre>'
    '<p>Suma wychodzi z <code>add</code> jako bajt ze znakiem, więc powyżej 127 jest ujemna '
    'i pierwsze przycięcie zapisuje 0. Poprawka wstawia w te 46 bajtów kod, który dodaje '
    'w 32 bitach i przycina sumę, zanim zapisze bajt:</p>'
    '<pre>'
    '8B 45 F8       mov   eax, [ebp-0x08]       ; liczba do dodania, całym dwordem\n'
    '8B 55 F4       mov   edx, [ebp-0x0C]\n'
    '0F BE 52 0A    movsx edx, byte [edx+0x0A]  ; zmęczenie 0..100\n'
    '01 D0          add   eax, edx              ; suma w 32 bitach, bez przekręcania\n'
    '85 C0          test  eax, eax\n'
    '7D 02          jge   0x61C8C\n'
    '31 C0          xor   eax, eax              ; poniżej zera -&gt; 0\n'
    '83 F8 64       cmp   eax, 0x64\n'
    '7E 02          jle   0x61C93\n'
    'B0 64          mov   al, 0x64              ; powyżej 100 -&gt; 100\n'
    '8B 55 F4       mov   edx, [ebp-0x0C]\n'
    '88 42 0A       mov   [edx+0x0A], al        ; dopiero teraz zapis\n'
    '90 (×15)       nop                         ; do 46 bajtów'
    '</pre>'
    '<p>Liczba jest brana całym dwordem, bo w tym samym slocie sprawdza ją instrukcja '
    '<code>83 7D F8 00</code> (<code>cmp dword [ebp-0x08], 0</code>) z początku funkcji dla '
    'oddziału, a więc wołający podają ją z rozszerzonym znakiem.</p>'
    '<p>W drugim miejscu (fragment pod <code>0x61D5A</code>) te same instrukcje adresują jednostkę '
    'przez <code>[ebp-0x14]</code>, więc bajt <code>F4</code> w operandach jest tam bajtem '
    '<code>EC</code>; poza tym i poza adresami skoków nic się nie różni.</p>'
    '<p>Żadnych adresów w pliku nie trzeba przy tym poprawiać. Jedyny skok z zewnątrz, '
    '<code>EB 2E</code> pod <code>0x61C78</code> (i <code>0x61D58</code>), omija cały fragment '
    'i celuje w pierwszy bajt za nim; do środka fragmentu nie skacze nic poza nim samym; tablica '
    'relokacji pliku nie ma w tym zakresie ani jednego wpisu, bo wszystko jest adresowane przez '
    '<code>ebp</code>. Nowy kod zmienia tylko <code>eax</code> i <code>edx</code>, dokładnie jak '
    'oryginalny, więc <code>ecx</code>, <code>esi</code>, <code>edi</code> i <code>ebp</code> '
    'zostają nietknięte.</p>'
)


DESC_GIFTS = (
    'Co i z jakim prawdopodobieństwem można dostać w świątyni (religia chrześcijańska) i w miejsc'
    'u kultu (religia pogańska). Gra ma cztery osobne tabele: dla każdej religii inną dla gracz'
    'a i inną dla komputera. Wybiera je po religii właściciela armii, która weszła do świątyni.'
)

TITLE_TEMPLE_MISSION = 'Świątynia: wariant z misji 3 i 7 obu kampanii'

NOTE_TEMPLE_MISSION = (
    'Używany zamiast zwykłej listy w misjach 3 i 7 obu kampanii, dlatego dar „nowy oddział” '
    'daje w nich ludzi, a w pozostałych misjach i w grze poza kampanią potwory.'
)

# Misje, w ktorych kod tworzacy nowy oddzial bierze liste ludzi zamiast listy potworow. Kolumny: wartosc
# pola gry 0x222F1 (numer misji kampanii liczony od zera), kampania, numer pokazywany graczowi
# (numer % 10 + 1), plik mapy, cel misji z g_missionObjectives (0x137F20 w pamieci gry).
TEMPLE_MISSION_ROWS = (
    (2, "chrześcijańska", 3, "k_mapa3l.map", "Zdobyć zamek przeciwnika"),
    (6, "chrześcijańska", 7, "k_mapa7z.map", "Odbić królową"),
    (12, "pogańska", 3, "p_mapa3z.map", "Zdobyć zamek przeciwnika"),
    (16, "pogańska", 7, "p_mapa7j.map",
     "Zdobyć najbardziej zaawansowany technologicznie zamek władcy Kalev"),
)


# Zrodlo opisow misji i znaczenia pola 0x222F1 - rozpracowany kod gry obok tego projektu.
SRC_MISSIONS = (
    "Cztery numery misji odczytane wprost z pliku gry, z porównań wymienionych wyżej. "
    "Nazwy map leżą w pliku jako zwykły tekst, pod <code>0x14DE11</code>, <code>0x14DF03</code>, "
    "<code>0x14E0D2</code> i <code>0x14E1B7</code>. Cele misji są takie, jakie gra pokazuje "
    "w okienku „Misja N” na początku każdej z nich."
)


DESC_GIFT_TEXTS = (
    'Tekst pokazywany w okienku daru należy do wpisu tabeli, nie do numeru daru: po zmianie efektu '
    'komunikat zostaje stary, więc trzeba go poprawić tutaj. Wszystkie teksty czterech tabel leżą '
    'w pliku w jednym ciągu, jeden za drugim, dlatego mają wspólny limit miejsca, a nie własną '
    'długość każdy. Program ułoży je przy zapisie od nowa (powtarzające się zapisze raz) '
    'i poprawi wskaźniki wpisów razem z wpisami relokacji, z których loader gry bierze adresy.'
)

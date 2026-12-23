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


TITLE_GOD_ANGER_DEATH = "Gniew Boży nie zawiesza walki"

DESC_GOD_ANGER_DEATH = (
    'Poprawia błąd: strona, która przez dwie tury walki taktycznej nic nie zrobi (nie ruszy się, '
    'nie zaatakuje i nie wystrzeli), dostaje Gniew Boży – każdy jej oddział traci od 20 do 30 '
    'żołnierzy, a oddziały zbite do zera giną. Animacja śmierci jednostki naziemnej posuwa się '
    'jednak tylko wtedy, gdy gra ją rysuje, a widok pola bitwy to 7 na 7 kafelków: oddział ginący '
    'poza widokiem nigdy nie zniknie i gra zawiesza się w tej animacji na dobre. Trafia w to '
    'przede wszystkim walka z komputerem, bo to komputer stoi czasem bezczynnie całą turę, '
    'a jego oddziały rzadko są wtedy wszystkie w widoku. Po włączeniu poprawki gra przed '
    'animacją przewija widok do ginącego oddziału, tak samo jak przy każdej innej śmierci '
    '(w walce wręcz i od strzału), więc animacja się kończy, a gracz widzi, co zrobił Gniew Boży.'
)

HOW_GOD_ANGER_DEATH = (
    '<p>Gniew Boży (funkcja od <code>0x7AD50</code>) po pokazaniu komunikatu i błyskawicy '
    'przechodzi po 22 slotach oddziałów walki i każdemu oddziałowi karanej strony odejmuje '
    'losowo od 20 do 30 żołnierzy, a oddział, któremu zostanie mniej niż jeden, '
    'oddaje funkcji animacji śmierci (<code>0x83EF3</code>).</p>'
    '<p>Ta funkcja dla jednostki naziemnej ustawia przezroczystość na 255 i kręci się w pętli '
    '(od <code>0x83F6D</code>), dopóki nie spadnie ona do zera:</p>'
    '<pre>'
    'while (przezroczystość != 0) {\n'
    '    call 0x80CC5      // animacje bezczynności, dźwięk\n'
    '    call 0x81149      // przerysowanie kafelka jednostki\n'
    '    ...               // i kafelków sąsiednich\n'
    '}'
    '</pre>'
    '<p>Przezroczystość zmienia jednak <b>tylko</b> kod rysujący jednostkę (<code>0x7E77A</code>), '
    'a kod przerysowania kafelka (<code>0x7FC3B</code>) wychodzi od razu, gdy kafelek leży poza '
    'widokiem (porównania z <code>bitwa+0x328</code> i <code>bitwa+0x32C</code>, widok ma 7 na 7 '
    'kafelków). Dla jednostki poza widokiem nic więc tej liczby nie rusza i pętla nie kończy się '
    'nigdy.</p>'
    '<p>Pozostali wołający tę funkcję robią najpierw to samo, co robi animacja ataku '
    '(<code>0x8314C</code>):</p>'
    '<pre>'
    'if (jednostka poza widokiem) {     // sprawdza to 0x7ABCA\n'
    '    call 0x82B1E                   // widok := jednostka - 3, z przycięciem\n'
    '    call 0x7FD80                   // przerysowanie całego widoku\n'
    '}'
    '</pre>'
    '<p>Gniew Boży jest jedynym miejscem w grze, które tego nie robi, i poprawka dokłada mu '
    'dokładnie te trzy wiersze. Mieszczą się na miejscu, bo zaraz za wołaniem animacji śmierci '
    'oryginał powtarza dwa zapisy, które ta animacja i tak już zrobiła na swoim końcu '
    '(<code>0x8432B</code>–<code>0x84384</code>): <code>typ := -1</code> w rekordzie oddziału '
    'i zwolnienie kafelka pola bitwy. Te 98 bajtów (<code>0x7B0CA</code>) wygląda tak:</p>'
    '<pre>'
    '8B 45 F8        mov   eax, [ebp-0x08]      ; numer slotu\n'
    'E8 21 8E 00 00  call  0x83EF3              ; animacja śmierci\n'
    'A1 48 BF 07 00  mov   eax, [bitwa]         ; &lt;- wpis relokacji\n'
    '6B 55 F8 1F     imul  edx, [ebp-0x08], 0x1F\n'
    '01 D0           add   eax, edx\n'
    '66 C7 80 54 03 00 00 FF FF    mov word [eax+0x354], 0xFFFF   ; typ := -1\n'
    '                ... to samo wyliczenie wskaźnika jeszcze dwa razy,\n'
    '                    z dwóch słów rekordu (x, y) liczony adres kafelka ...\n'
    '66 C7 80 FE 05 00 00 FF FF    mov word [eax+0x5FE], 0xFFFF   ; kafelek := wolny'
    '</pre>'
    '<p>a po zmianie tak:</p>'
    '<pre>'
    '6B 5D F8 1F     imul  ebx, [ebp-0x08], 0x1F\n'
    '90 90 90        nop                        ; do wpisu relokacji\n'
    '03 1D 48 BF 07 00             add ebx, [bitwa]   ; rekord oddziału &lt;- wpis relokacji\n'
    '0F B7 83 58 03 00 00          movzx eax, word [ebx+0x358]    ; x\n'
    '0F B7 93 5A 03 00 00          movzx edx, word [ebx+0x35A]    ; y\n'
    'EB 04           jmp   0x7B0EB              ; ominięcie wpisu relokacji\n'
    '48 BF 07 00     (dword wpisu relokacji)\n'
    'E8 DA FA FF FF  call  0x7ABCA              ; czy (x, y) jest w widoku?\n'
    '85 C0           test  eax, eax\n'
    '75 26           jne   0x7B11A              ; widać go - od razu animacja\n'
    'EB 17           jmp   0x7B10D              ; ominięcie dwóch wpisów relokacji\n'
    '                ... 23 bajty: dwa dwordy wpisów relokacji i nop-y ...\n'
    '8B 45 F8        mov   eax, [ebp-0x08]\n'
    'E8 09 7A 00 00  call  0x82B1E              ; widok na ten oddział\n'
    'E8 66 4C 00 00  call  0x7FD80              ; przerysowanie całego widoku\n'
    '8B 45 F8        mov   eax, [ebp-0x08]\n'
    'E8 D1 8D 00 00  call  0x83EF3              ; animacja śmierci jak w oryginale\n'
    '90 (×10)        nop                        ; do 98 bajtów'
    '</pre>'
    '<p>Cztery wpisy relokacji z tego zakresu (<code>0x7B0D3</code>, <code>0x7B0E7</code>, '
    '<code>0x7B101</code> i <code>0x7B109</code>; typ 7, obiekt danych, cel <code>0x7BF48</code>, '
    'czyli stan bitwy) zostają co do bajtu na swoich miejscach: pierwszy jest operandem '
    'instrukcji <code>add ebx, [bitwa]</code>, a trzy pozostałe nowy kod omija dwoma skokami. '
    'Tablica relokacji się więc nie zmienia i nic w pliku się nie przesuwa; dopisanie własnego '
    'wpisu wymagałoby przebudowania jej całej.</p>'
    '<p>W środek zmienianego zakresu nic nie skacze. Oba skoki z początku pętli '
    '(<code>0x7B08D</code> i <code>0x7B0C8</code>) celują w <code>jmp</code> pod '
    '<code>0x7B12C</code>, czyli w pierwszy bajt za zakresem, którego poprawka nie rusza; '
    'w całym pliku nie ma ani jednego innego skoku w ten zakres, ani wpisu relokacji, który by '
    'w niego celował (sprawdzone na wszystkich 32 485 wpisach). Nowy kod używa tylko '
    '<code>eax</code>, <code>edx</code> i <code>ebx</code>, a wołane funkcje gry odkładają '
    '<code>ebx</code> na stos.</p>'
    '<p>Wersji Windows poprawka nie obejmuje: adresy tych funkcji w <code>clash95.exe</code> '
    'nie były sprawdzone na pliku.</p>'
)


TITLE_QUEEN_STRENGTH = "Minimalna siła królestwa, przy której przychodzi poseł"

NOTE_QUEEN_STRENGTH = (
    'Poseł króla Wolfganga z propozycją małżeństwa przychodzi na początku pierwszej tury, w której '
    'siła królestwa gracza wynosi co najmniej tyle (w oryginale 1000). Siła królestwa to suma po '
    'zamkach i twierdzach gracza: złoto w skarbcu, chłopi, ulepszenia (szpital 200, szkoła 400, '
    'kuźnia 230, koszary 200, warsztat 190) i ceny wykupionych licencji, a do tego złoto i chłopi '
    'wiezieni w armiach. Próg obowiązuje też komputer, który propozycję zawsze przyjmuje: niższy '
    'daje mu królową i potomków (darmowych dowódców) wcześniej, wyższy – później. Tylko wersja DOS.'
)

TITLE_QUEEN_RETRY = "Po odmowie ślubu poseł z propozycją małżeństwa wraca"

NOTE_QUEEN_RETRY = (
    'W oryginale odmowa jest ostateczna: gra zapisuje graczowi stan królowej „nigdy” i poseł nie '
    'wraca do końca rozgrywki, a razem z nim przepadają potomkowie, których królowa rodzi co kilka '
    'tur (każdy to darmowy dowódca w zamku). Po włączeniu odmowa zostawia stan „jeszcze nieżonaty”, '
    'a poseł – razem z filmikiem o swoim przybyciu – wraca po ustawionej liczbie tur, i tak za '
    'każdym razem, dopóki gracz się nie zgodzi. Jeśli w tej turze siła królestwa jest za mała, '
    'przychodzi w pierwszej turze, w której znów wystarczy. Zgoda działa dokładnie jak '
    'w oryginale. Odejście obrażonej królowej i utrata wszystkich budynków nadal kończą sprawę na '
    'zawsze. Komputer propozycję zawsze przyjmuje, więc jego zmiana nie dotyczy. W zapisanej '
    'grze, w której gracz już odmówił, stan „nigdy” siedzi w samym zapisie i zmiana go nie cofnie: '
    'działa od następnej odmowy, czyli w praktyce od nowej gry. Tylko wersja DOS.'
)

TITLE_QUEEN_WHIM_COSTS = "Koszt każdej z 25 zachcianek królowej"

NOTE_QUEEN_WHIM_COSTS = (
    'Zachcianka to prośba królowej o prezent za złoto. Gra ma 25 różnych próśb i każda ma własną '
    'cenę (w oryginale od 20 do 500 złota). Tu można ustawić cenę każdej z nich, od 1 do 9999. '
    'Zero jest zabronione: przy cenie 0 gracz bez złota mógłby „zapłacić”, a kod wydawania złota '
    'dzieli przez liczbę zamków ze złotem i przy braku złota gra by się zawiesiła. Cena zmienia '
    'się tylko u gracza, bo komputer nie spełnia zachcianek. Tylko wersja DOS.'
)

TITLE_QUEEN_INTERVAL_WHIM = "Co ile tur królowa prosi o kolejny prezent"

NOTE_QUEEN_INTERVAL_WHIM = (
    'Po każdej zachciance (spełnionej albo odrzuconej) gra losuje, ile tur minie do następnej: '
    'od 5 do 8 (w oryginale). Tu można ustawić dolną i górną granicę tego losowania, od 2 do '
    '255 tur. Dolna granica nie może być równa 1: odmowa, która obniża nastrój do progu odejścia, '
    'mogłaby wtedy wyznaczyć następną zachciankę na tę samą turę, w której królowa odchodzi, i '
    'okno prośby pojawiłoby się tuż po jej odejściu. Dolna granica nie może przekraczać górnej. '
    'Dotyczy tylko gracza; odstęp przed pierwszą zachcianką i odstęp komputera to osobne '
    'ustawienia. Tylko wersja DOS.'
)

TITLE_QUEEN_INTERVAL_WEDDING = "Po ilu turach od ślubu pierwsza zachcianka"

NOTE_QUEEN_INTERVAL_WEDDING = (
    'Zaraz po zgodzie na ślub gra losuje, za ile tur królowa pierwszy raz o coś poprosi: od 5 do '
    '8 tur (w oryginale). Tu można ustawić granice tego losowania, od 1 do 255 tur; dolna nie '
    'może przekraczać górnej. Ten sam kod obsługuje też komputer, więc dotyczy też komputera: '
    'u niego to odstęp do pierwszego wzrostu nastroju. Odstęp między kolejnymi zachciankami '
    'gracza i odstęp nastroju komputera mają osobne ustawienia. Tylko wersja DOS.'
)

TITLE_QUEEN_INTERVAL_AI = "Co ile tur rośnie nastrój królowej komputera"

NOTE_QUEEN_INTERVAL_AI = (
    'Komputer nie spełnia zachcianek, ale nastrój jego królowej rośnie sam co 5–8 tur (w '
    'oryginale; to losowanie od 5 do 8). Tu można ustawić granice tego losowania, od 1 do 255 '
    'tur; dolna nie może przekraczać górnej. Im rzadziej, tym później komputer ma potomka '
    '(darmowego dowódcę). Dotyczy tylko komputera. Tylko wersja DOS.'
)

TITLE_QUEEN_MOOD = "Nastrój królowej: zmiany, progi i brak złota"

NOTE_QUEEN_MOOD = (
    'Nastrój królowej to liczba od 1 do 9. Zaczyna się od 5, spełniona zachcianka podnosi ją o 1 '
    '(najwyżej do progu potomka), odmowa obniża o 1, a gdy spadnie do progu odejścia, królowa '
    'odchodzi. Wszystkie te liczby można zmienić. Nastrój zawsze mieści się w 1–9, bo okno dworu '
    'wybiera opis nastroju z tablicy dziesięciu pozycji bez sprawdzania zakresu, więc wyższy '
    'nastrój przeczytałby opis spoza tablicy. Zmiany sprawdzono na kopii pliku i w emulacji '
    'kodu, nie w działającej grze. Tylko wersja DOS.'
)

NOTE_QUEEN_MOOD_WHIMS = (
    'O ile zmienia się nastrój po spełnionej zachciance (w oryginale +1, od 0 do 8; nastrój '
    'nie przekroczy progu potomka) i po odmowie (w oryginale −1, od 0 do 8; nastrój nie spadnie '
    'poniżej dolnej granicy, czyli progu odejścia, a przy „nigdy nie odchodzi” o 1 powyżej niego). '
    'Opcja „bez kary, gdy nie stać gracza” sprawia, że naciśnięcie „Nie” przy wyłączonym '
    'przycisku „Tak” (za mało złota) nie obniża nastroju; dobrowolna odmowa nadal kosztuje. '
    'Dotyczy tylko gracza.'
)

# Czesc notki nastroju krolowej (QueenMood): prog potomka - do ramki z nastrojem i potomkami.
NOTE_QUEEN_MOOD_THRESHOLD = (
    'Próg potomka: nastrój, przy którym królowa rodzi potomka (w oryginale 9, od 2 do 9). '
    'Ten sam próg ogranicza wzrost nastroju, więc dotyczy też komputera. Niższy próg to szybsze '
    'potomstwo, ale nastrój musi zostać wyższy od progu odejścia.'
)

NOTE_QUEEN_MOOD_AI = (
    'O ile rośnie nastrój królowej komputera co kilka tur (w oryginale +1, od 0 do 8; nie '
    'przekroczy progu potomka). Przy 0 nastrój nie rośnie, więc komputer nie ma potomków. '
    'Dotyczy tylko komputera.'
)

NOTE_QUEEN_MOOD_LEAVE = (
    'Próg odejścia: nastrój, przy którym obrażona królowa odchodzi (w oryginale 1; od 1 do '
    'progu potomka minus 1). „Nigdy nie odchodzi” podnosi dolną granicę odmowy o 1, więc '
    'żadna odmowa nie obniży nastroju do progu odejścia. Dotyczy tylko gracza.'
)

TITLE_QUEEN_MOOD_WEDDING = "Nastrój królowej tuż po ślubie"

NOTE_QUEEN_MOOD_WEDDING = (
    'Nastrój, z którym królowa zaczyna po zgodzie na ślub (w oryginale 5, od 1 do 9). Dotyczy '
    'też komputera, bo ten sam kod wykonuje się dla niego. Powinien mieścić się między progiem '
    'odejścia (wyłącznie) a progiem potomka (włącznie), inaczej królowa odejdzie albo '
    'urodzi potomka od razu. Tylko wersja DOS.'
)

TITLE_QUEEN_MOOD_HEIR = "Nastrój królowej po narodzinach potomka"

NOTE_QUEEN_MOOD_HEIR = (
    'Nastrój, na który gra ustawia królową po każdym potomku (w oryginale 5, od 1 do 9). Dotyczy '
    'też komputera. Powinien leżeć między progiem odejścia (wyłącznie) a progiem potomka '
    '(włącznie), bo nastrój równy progowi potomka oznacza kolejnego potomka przy najbliższej '
    'okazji. Tylko wersja DOS.'
)

TITLE_QUEEN_HEIR_SEX = "Syn czy córka: szansa na córkę"

NOTE_QUEEN_HEIR_SEX = (
    'Gra losuje liczbę od 0 do 100 (101 wyników) i dla pierwszych 51 z nich rodzi córkę, dla '
    'reszty syna, czyli w oryginale córka jest o włos częstsza (około 50,5 %). Tu można ustawić, '
    'ile z 101 wyników daje córkę: od 0 (zawsze syn) do 101 (zawsze córka). Dotyczy też '
    'komputera. Syn i córka są tak samo darmowym dowódcą. Tylko wersja DOS.'
)

TITLE_QUEEN_FLIGHT = "Zemsta odchodzącej królowej"

NOTE_QUEEN_FLIGHT = (
    'Gdy nastrój spadnie do progu odejścia, królowa odchodzi na zawsze i gra losuje jedną z '
    'czterech zemst, każdą z szansą 25 %: tylko odchodzi, zabiera całe złoto z jednego zamku, '
    'zatruwa studnię w jednym zamku (zaraza) albo podpala jeden zamek. Tu każdej z czterech '
    'równie prawdopodobnych możliwości można przypisać dowolną zemstę: cztery razy „Tylko '
    'odchodzi” oznacza, że królowa nigdy nie mści się na zamkach. Tylko wersja DOS.'
)

TITLE_QUEEN_PLAGUE = "Długość zarazy po zatruciu studni"

NOTE_QUEEN_PLAGUE = (
    'Jak długo trwa zaraza zesłana przez odchodzącą królową (w oryginale 5 tur, od 1 do 7). '
    'Dotyczy tylko zemsty „zatruwa studnię”. Tylko wersja DOS.'
)

TITLE_QUEEN_TEXTS = "Teksty królowej"

NOTE_QUEEN_TEXTS = (
    'Wszystkie teksty królowej poza zachciankami: propozycja małżeństwa, opisy nastroju w oknie '
    'dworu, komunikaty o odejściu i zwiastuny narodzin syna i córki. Można zmienić polską '
    'i angielską wersję każdego tekstu. Teksty muszą się zmieścić w wydzielonych obszarach pliku '
    'razem z tekstami zachcianek (licznik pokazuje, ile miejsca zostało), mogą mieć co najwyżej '
    '255 bajtów po wstawieniu nazwy zamku i nie mogą zawierać znaku %, z wyjątkiem jednego %s '
    '(nazwa zamku) w komunikatach 2–4 o odejściu. Tylko wersja DOS.'
)

# Opisy czterech zemst odchodzacej krolowej (wartosci 0..3 zakladki "Krolowa").
QUEEN_FLIGHT_OUTCOMES = ("Tylko odchodzi", "Zabiera całe złoto z jednego zamku",
                         "Zatruwa studnię w jednym zamku (zaraza)", "Podpala jeden zamek")

# Naglowki grup tekstow krolowej i podpisy wierszy w oknie ich edycji.
QUEEN_TEXT_GROUP_TITLES = {"marriage": "Propozycja małżeństwa", "mood": "Nastrój królowej w oknie dworu",
                           "flee": "Odejście królowej", "whim": "Zachcianki", "heir": "Narodziny potomka"}
QUEEN_TEXT_ROW_LABELS = {
    "marriage": ("Propozycja posła",),
    "mood": ("0: brak królowej",) + tuple(f"{i}" for i in range(1, 10)),
    "flee": QUEEN_FLIGHT_OUTCOMES,
    "whim": tuple(f"Zachcianka {i}" for i in range(1, 26)),
    "heir": ("Syn", "Córka"),
}

# Opis calej zakladki "Krolowa" (ikona "Opis" w jej prawym gornym rogu): akapity zwyklego tekstu.
INTRO_QUEEN = (
    'Gdy siła królestwa gracza dojdzie do progu (w oryginale 1000), na początku jego tury '
    'przychodzi poseł króla Wolfganga z portretem księżniczki i propozycją małżeństwa. Po zgodzie '
    'królowa co 5–8 tur prosi o prezent za złoto (zachcianka): spełniona prośba poprawia jej '
    'nastrój, odmowa go psuje. Przy najlepszym nastroju królowa rodzi potomka, czyli darmowego '
    'dowódcę w zamku gracza, a przy najgorszym odchodzi i czasem zabiera złoto z zamku, zsyła na '
    'niego zarazę albo go podpala.',
    'Zakładka pozwala zmienić: kiedy przychodzi poseł i czy wraca po odmowie; cenę i tekst '
    'każdej z 25 zachcianek oraz to, jak często królowa prosi i co zmienia w jej nastroju '
    'spełnienie lub odmowa (także brak kary, gdy gracza nie stać); nastrój po ślubie i po '
    'narodzinach, próg potomka i podział na synów i córki; królową komputera, której nastrój '
    'rośnie sam; próg odejścia, zemstę królowej, długość zarazy i opcję „nigdy nie odchodzi”; '
    'a także pozostałe teksty królowej.',
    'W 7. misji kampanii chrześcijańskiej („Odbić królową”) gra pomija królową w całości. '
    'Szczegóły każdego ustawienia są pod ikoną ⓘ przy jego ramce.',
)


TITLE_CAVALRY_SWAP = "Rycerstwo i Ciężka jazda: zamienione ikonki i postacie"

DESC_CAVALRY_SWAP = (
    'Zamienia miejscami wygląd dwóch jednostek: Rycerstwo dostaje ikonkę i postać Ciężkiej jazdy, '
    'a Ciężka jazda ikonkę i postać Rycerstwa. W oryginale są pomylone: na ekranie „Info” w zamku '
    'Rycerstwo ma skrzydła u ramion, a Ciężka jazda rogaty hełm i lancę, a na ikonkach, na mapie '
    'i w bitwie jest odwrotnie. Zamiana obejmuje ikonki (także w zamku i przy wyborze produkcji), '
    'postacie na mapie i w bitwie oraz animację ataku. Nazwy, statystyki, ceny, głosy i ekrany '
    '„Info” zostają bez zmian. Zapisane gry działają dalej i od razu pokazują nowy wygląd. '
    'Tylko wersja DOS.'
)

HOW_CAVALRY_SWAP = (
    '<p>Nazwy plików graficznych gra składa z nazwy sprite\'a zapisanej w rekordzie typu '
    'jednostki (typ 6 Ciężka jazda: <code>cavh</code>, typ 7 Rycerstwo: <code>ryc</code>). '
    'Sześć funkcji buduje te nazwy z numeru typu:</p>'
    '<table border="1" cellpadding="4" cellspacing="0" width="100%">'
    '<tr><th align="left">Początek funkcji</th><th align="left">Zmieniane miejsce</th>'
    '<th align="left">Plik, który nazywa</th></tr>'
    '<tr><td><code>0x62E10</code></td><td><code>0x62E48</code></td>'
    '<td><code>units_go\\&lt;n&gt;&lt;gracz&gt;.s32</code> (postać na mapie i w bitwie)</td></tr>'
    '<tr><td><code>0x62E7D</code></td><td><code>0x62EB5</code></td>'
    '<td><code>units_i\\&lt;n&gt;&lt;gracz&gt;_i.s32</code> (ikonka)</td></tr>'
    '<tr><td><code>0x62EF7</code></td><td><code>0x62F29</code></td>'
    '<td><code>units_i\\&lt;n&gt;g_i.s32</code> (ikonka w miejscach zamku)</td></tr>'
    '<tr><td><code>0x62F6C</code></td><td><code>0x62F9E</code></td>'
    '<td><code>units_i\\&lt;n&gt;c_i.s32</code> (portret w zamku)</td></tr>'
    '<tr><td><code>0x62FE1</code></td><td><code>0x63013</code></td>'
    '<td><code>units_i\\&lt;n&gt;c_i.pal</code> (jego paleta)</td></tr>'
    '<tr><td><code>0x63056</code></td><td><code>0x6308E</code></td>'
    '<td><code>units_at\\&lt;n&gt;&lt;gracz&gt;_a.s32</code> (animacja ataku)</td></tr>'
    '</table>'
    '<p>W każdej z nich osiem bajtów, które liczą przesunięcie rekordu typu, zastępuje wywołanie '
    'krótkiej procedury; adres w <code>E8</code> jest w każdym miejscu inny, bo to skok względny '
    '(w miejscach <code>0x62F29</code>, <code>0x62F9E</code> i <code>0x63013</code> numer typu leży '
    'pod <code>[ebp-4]</code> zamiast <code>[ebp-8]</code>):</p>'
    '<pre>'
    'oryginał:  31 C0  8A 45 F8  6B C0 58      xor eax, eax / mov al, [ebp-8] / imul eax, eax, 0x58\n'
    'po zmianie: 8A 45 F8  E8 .. .. .. ..       mov al, [ebp-8] / call 0xA63FA'
    '</pre>'
    '<p>Procedura leży pod <b>plikiem 0xA63FA</b>, na początku funkcji, której gra nigdy nie woła '
    '(18 bajtów nadpisuje jej początek). Zamienia 6 na 7 i 7 na 6, '
    'mnoży przez <code>0x58</code> (rozmiar rekordu) i wraca:</p>'
    '<pre>'
    '0F B6 C0     movzx eax, al\n'
    '8D 50 FA     lea   edx, [eax-6]\n'
    '83 FA 01     cmp   edx, 1\n'
    '77 03        ja    +3              ; inne typy bez zmian\n'
    '83 F0 01     xor   eax, 1          ; 6 &lt;-&gt; 7\n'
    '6B C0 58     imul  eax, eax, 0x58\n'
    'C3           ret'
    '</pre>'
    '<p>Nazwy, statystyki, ceny, głosy i ekrany „Info” czytają rekord typu w innych miejscach, '
    'więc zostają bez zmian. W zmienianych bajtach nie ma ani jednego wpisu relokacji, a nic '
    'innego w kodzie nie skacze w ich środek.</p>'
    '<p>Źródło poprawki: <code>tools/build_cavalry_patch.py</code>. Wersji Windows poprawka nie '
    'obejmuje: adresów tych funkcji w <code>clash95.exe</code> nie sprawdzono na pliku.</p>'
)

TITLE_TIREDNESS_GAIN = "Męczenie się jednostek"

NOTE_TIREDNESS_GAIN = (
    'Mnożnik zmęczenia, które jednostka dostaje za walkę i za turę skończoną z mniej niż 4 '
    'punktami akcji. 1,0 to oryginał (+10), 0,5 to połowa (+5), a 0,0 wyłącza męczenie. Dotyczy '
    'wszystkich rodzajów jednostek. Zmęczenie z daru świątyni (KSIĘGA PLAG) ma osobne pole na '
    'zakładce „Świątynia i port” i ten mnożnik go nie zmienia.'
)

TITLE_FOOT_RECOVERY = "Regeneracja zmęczenia jednostek pieszych"

NOTE_FOOT_RECOVERY = (
    'Mnożnik odpoczynku jednostek pieszych, czyli zmęczenia, które schodzi im na początku tury. '
    '1,0 to oryginał: −20, jeśli jednostka w poprzedniej turze nie ruszyła się i nie walczyła, '
    'a −50 w zamku lub twierdzy. 0,0 oznacza, że jednostki piesze same nie odpoczywają wcale. '
    'Pozostałe jednostki odpoczywają jak w oryginale. Dotyczy gracza i komputera.'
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

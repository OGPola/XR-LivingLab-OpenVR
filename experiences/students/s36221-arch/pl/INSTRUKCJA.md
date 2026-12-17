[Wersja angielska](../en/README.md)

# Vaporwave Drive (tytuł roboczy)

> **Stan: wersja 0.6 (przygotowanie do zajęć 3).** Szybka retro jazda w stylu gier arcade z lat 80., nastawiona na pobudzenie. Auto jedzie samo, a uczestnik kieruje nim tak, żeby zbierać kryształy i kulki oraz omijać neonowe auta. Kryształy przyspieszają auto, podbijają combo i ładują pasek TURBO. W TURBO auta można rozbijać. Sesja trwa 300 s.
>
> **Uwaga: dużo szybkich, jasnych efektów.** Doświadczenie nie jest przeznaczone dla osób z padaczką, zwłaszcza fotogenną (zob. „Bezpieczeństwo i ograniczenia”).

## Autorstwo i cytowanie
- Autor: s36221-arch (pseudonim)
- Rok powstania: 2026
- Tytuł projektu: Vaporwave Drive (tytuł roboczy)
- Adres oryginalnego projektu: https://github.com/s36221-arch/XR-LivingLab-OpenVR/tree/vaporwave-drive/experiences/students/s36221-arch
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: s36221-arch (2026). *Vaporwave Drive* [Doświadczenie VR, wersja 0.6]. XR Living Lab, IP PAN. https://github.com/s36221-arch/XR-LivingLab-OpenVR/tree/vaporwave-drive/experiences/students/s36221-arch
- Wkład własny i wcześniejsze prace:
  - Koncepcja doświadczenia jest własna. Cel (pobudzenie) został ustalony po prezentacji koncepcji u prowadzącego 11.12.2026.
  - Szkielet `main.py` pochodzi z [szablonu XR Living Lab](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/template): wybór trybu wyświetlania, obsługa przycisków kontrolera i stopka BIOPAC. Zmiany w nim opisałem w sekcji „Sterowanie”.
  - Dwa fragmenty kodu technicznego pochodzą z przykładów kursu:
    - funkcja `mesh()` (budowa siatki z trójkątów) z przykładu [„Liście na strumieniu”](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream);
    - obrót wektora kwaternionem i odczyt kontrolerów z przykładu [„Portal sztuki”](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/art_portal).
  - Własny wkład: scena vaporwave, kokpit, droga z zakrętami, model jazdy, power-upy, combo, TURBO, neonowe auta, efekty, dźwięki i muzyka (generowane skryptami `tools/make_sounds.py` i `tools/make_music.py`), kierownica chwytana w VR, dopasowanie fotela i teksty.

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Cel i mechanizm psychologiczny
**Cel:** krótkotrwałe podniesienie pobudzenia (ang. *arousal*) uczestnika – poczucia energii i aktywizacji. Pobudzenie rozumiem jako jeden z dwóch podstawowych wymiarów stanu afektywnego, obok przyjemności (Russell, 1980).

**Mechanizm:** pętla nagrody z natychmiastową informacją zwrotną, zbudowana z elementów znanych z gier arcade.
1. **Stały ruch i proste zadanie.** Auto jedzie samo z prędkością bazową ok. 86 km/h. Uczestnik nie dodaje gazu, tylko kieruje. Kryształy pojawiają się co 60 m na jednym z czterech szerokich pasów, często o dwa pasy dalej niż poprzedni, więc trzeba stale zmieniać tor jazdy i dobrze trafić. Między nimi leży szlak kulek, który pokazuje drogę do następnego.
2. **Natychmiastowa nagroda.** Zebranie kryształu daje w tej samej chwili kilka sygnałów: dźwięk, którego wysokość rośnie z długością serii, rozbłysk kryształu z pierścieniami, iskry, napis z długością serii, wibrację kontrolera i podskakujący licznik „COMBO xN” w rogu deski rozdzielczej. Część iskier wpada do licznika, więc widać, skąd biorą się punkty. Co piąte combo daje większą nagrodę: akord, więcej iskier, falę światła po ziemi, fajerwerki nad miastem i napis (np. „SUPER!”, „MEGA!”, „KOSMOS!”). Kulki dają krótkie, coraz wyższe tony, więc między kryształami też stale coś się dzieje.
3. **Eskalacja.** Każdy kryształ przyspiesza auto o 4 m/s, aż do ok. 202 km/h po ośmiu z rzędu. Rosną też ton dźwięku, jasność neonowych bram, smugi światła obok drogi i gęstość muzyki, a na monitorze rozszerza się kadr. Wyższa prędkość oznacza mniej czasu na reakcję, więc zadanie samo staje się trudniejsze.
4. **Kulminacja: TURBO.** Kryształy, kulki i bliskie przejazdy ładują świecący pasek na desce. Pełny pasek włącza na 8 s TURBO: prędkość do ok. 252 km/h, neonowy tunel, dodatkowa warstwa muzyki, nieco łatwiejsze zbieranie i brak kary za ominięcie. Auta zmieniają wtedy kolor z czerwonego na cyjanowy i można je rozbijać (combo +2), ale trzeba w nie wcelować.
5. **Ryzyko utraty.** Ominięcie kryształu zeruje combo i obniża prędkość o dwa poziomy. Zderzenie z czerwonym autem zeruje combo i pasek TURBO oraz obniża prędkość o cztery poziomy. Hamowanie też zeruje combo. Auta jadą własną, stałą prędkością, zmieniają pasy i czasem blokują szlak kulek, więc trzeba je wyprzedzić i wrócić na tor. Przejazd tuż obok auta daje za to bonus („BLISKO!”), więc opłaca się ryzykować.

Podstawy: zdarzenia nagradzające w grach wideo wywołują fazowe reakcje fizjologiczne, m.in. wzrost przewodnictwa skóry (Ravaja i in., 2006; przegląd metod: Kivikangas i in., 2011). Granie w grę wideo wiąże się z uwalnianiem dopaminy w prążkowiu (Koepp i in., 1998), a neurony dopaminowe reagują na nagrody nie w pełni przewidywalne (Schultz, Dayan i Montague, 1997). Dlatego układ kryształów na pasach jest zmienny (choć dla każdego uczestnika taki sam), a nagroda rośnie z serią. Doświadczenie nie mierzy dopaminy. Pobudzenie sprawdzamy pośrednio przez EDA i HRV (zob. hipotezę).

## Źródła naukowe
- Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology, 39*(6), 1161–1178. https://doi.org/10.1037/h0077714 – pobudzenie jako wymiar afektu.
- Schultz, W., Dayan, P., Montague, P. R. (1997). A neural substrate of prediction and reward. *Science, 275*(5306), 1593–1599. https://doi.org/10.1126/science.275.5306.1593 – sygnał dopaminowy a nieprzewidywalność nagrody.
- Koepp, M. J. i in. (1998). Evidence for striatal dopamine release during a video game. *Nature, 393*, 266–268. https://doi.org/10.1038/30498 – dopamina podczas gry wideo.
- Ravaja, N., Saari, T., Salminen, M., Laarni, J., Kallinen, K. (2006). Phasic emotional reactions to video game events: A psychophysiological investigation. *Media Psychology, 8*(4), 343–367. https://doi.org/10.1207/s1532785xmep0804_2 – reakcje fazowe (m.in. EDA) na zdarzenia w grze.
- Kivikangas, J. M. i in. (2011). A review of the use of psychophysiological methods in game research. *Journal of Gaming & Virtual Worlds, 3*(3), 181–199. https://doi.org/10.1386/jgvw.3.3.181_1 – EDA i HRV w badaniach gier.
- Boucsein, W. (2012). *Electrodermal Activity* (2nd ed.). Springer. https://doi.org/10.1007/978-1-4614-1126-0 – EDA jako wskaźnik pobudzenia, artefakty ruchowe.
- Shaffer, F., Ginsberg, J. P. (2017). An overview of heart rate variability metrics and norms. *Frontiers in Public Health, 5*, 258. https://doi.org/10.3389/fpubh.2017.00258 – RMSSD.
- Keshavarz, B., Riecke, B. E., Hettinger, L. J., Campos, J. L. (2015). Vection and visually induced motion sickness: how are they related? *Frontiers in Psychology, 6*, 472. https://doi.org/10.3389/fpsyg.2015.00472 – złudzenie ruchu i komfort.

## Element artystyczny i jego funkcja
Scena łączy estetykę vaporwave z formą retro gry arcade. Wszystko powstaje proceduralnie w kodzie: neonowa siatka podłoża, czteropasmowa droga z zakrętami, słońce w poziome pasy, siatkowe góry, sylwetka miasta, fioletowe palmy i gwiaździste niebo.

Sztuka jest tu materiałem nagrody, a nie tylko tłem:
- **Kryształy i kulki** mają barwy palety vaporwave. Wyłaniają się z koloru horyzontu, więc nie wyskakują nagle. Z bliska kryształ lekko wychyla się w stronę auta. To tylko efekt wizualny: o zebraniu decyduje pas, na którym kryształ leży.
- **Iskry, pierścienie i odłamki** mają te same barwy neonów, a ich światło sumuje się z obrazem jak prawdziwa poświata.
- **Neonowe bramy** nad drogą świecą tym mocniej, im wyższe doładowanie. Zmiana jasności z doładowaniem trwa co najmniej 2 s. Bramy i łuki tunelu przygasają, zanim przelecą obok oczu.
- **Tunel TURBO** to neonowe łuki i strzałki na drodze, które zapalają się falą od auta w dal.
- **Neonowe auta** mają ogólny, klinowaty kształt bez cech konkretnej marki. Kolor mówi, co robić: czerwone omijaj, cyjanowe rozbijaj.
- **Fajerwerki** rozkwitają daleko nad miastem, a fala światła biegnie po siatce podłoża.
- **Licznik combo** co pięć punktów zmienia kolor na kolejną barwę sceny: cyjan, magentę, róż, brzoskwinię słońca i złoto.
- **Muzyka** to własny, szybki synthwave (140 uderzeń na minutę, d-moll) z trzech warstw. Podstawa gra od startu, werbel i arpeggio dochodzą wraz z prędkością, a melodia tylko w TURBO. Dźwięki kryształów są w tej samej tonacji, więc zbieranie brzmi jak część utworu.
- **Słońce, niebo i miasto** stoją w miejscu, nawet gdy droga skręca, i są stałym punktem odniesienia.

Referencją była grafika w stylu vaporwave od autora (moodboard). Obraz **nie jest częścią repozytorium**. Scenę odtworzyłem w kodzie, a z obrazu przejąłem tylko paletę kolorów. Kokpit i maska są ogólne, bez cech konkretnej marki auta. Projekt nawiązuje do gatunku gier, ale nie kopiuje żadnej konkretnej gry, jej grafiki, muzyki ani tras.

## Procedura i czas trwania
| Faza | Czas | Co się dzieje | Marker |
|---|---|---|---|
| Ekran powitalny | poza czasem | Auto stoi. Na tablicy za maską są zasady i sterowanie. W VR fotel dopasowuje się do pozycji głowy. | — |
| Orientacja | 0–6 s | ENTER lub A. Rusza muzyka, auto płynnie rozpędza się do prędkości bazowej. Tablica zostaje 6 s, potem chowa się za maskę. | 1 START |
| Gra | 6–280 s | Pojawiają się kryształy i kulki, a po czterech kryształach także auta. Pełny pasek włącza TURBO na 8 s. | 11 GAME_START, 21 POWERUP, 22 COMBO_LOST, 23 TURBO_START, 24 CRASH |
| Wyciszenie | 280–300 s | Nie pojawia się nic nowego. Auto wraca do prędkości bazowej, bramy gasną, a muzyka cichnie do samej podstawy. | 13 CLOSING_START |
| Koniec | 300 s albo E/B | Auto łagodnie hamuje do zatrzymania, muzyka milknie. Tablica: „Koniec przejażdżki. Najlepsze combo: xN. Rozbite auta: M. R – od nowa, ESC – wyjście.” | 2 END |

Układ kryształów, kulek i aut powstaje ze stałego ziarna losowania, więc każdy uczestnik dostaje tę samą trasę. Ułatwia to porównanie przebiegów. To, ile trasy uczestnik przejedzie, kiedy włączy TURBO i w którym miejscu dogoni auta, zależy od jego gry.

**Instrukcja dla uczestnika** (wyświetlana na tablicy przed startem):
> Zbieraj kryształy i kulki – auto przyspiesza. Omijaj czerwone auta. Zderzenie zeruje combo. Pełny pasek na desce = TURBO: rozbijaj auta! Skręt: strzałki w bok albo chwyć kierownicę (grip). Hamulec: strzałka w dół / lewy spust (zeruje combo). Dyskomfort? Hamuj, zamknij oczy lub zdejmij gogle. ENTER lub A – start.

**Przed startem operator pyta** o padaczkę lub napady w wywiadzie, wrażliwość na migające światło i skłonność do choroby lokomocyjnej (zob. „Bezpieczeństwo i ograniczenia”).

## Sterowanie w trybie desktop i VR
| Klawiatura | Kontroler Quest | Działanie |
|---|---|---|
| ENTER | A | Start sesji (marker START) |
| Strzałki w lewo i w prawo | Chwyt kierownicy przyciskiem grip (jedna lub dwie dłonie) albo gałka w bok | Skręt |
| Strzałka w dół | Lewy spust lub gałka do tyłu | Hamulec bezpieczeństwa (zeruje combo, doładowanie i TURBO) |
| SPACJA | — | Marker testowy TEST (operator) |
| E | B | Zakończenie (marker END), auto łagodnie hamuje |
| R | — | Przerwanie i reset do stanu początkowego (ABORT + RESET) |
| H | — | Ukrycie lub pokazanie tablicy (operator) |
| HOME | — | Desktop: przywrócenie widoku. VR: ponowne dopasowanie fotela (tylko na postoju). |
| ESC | — | Bezpieczne wyjście (ABORT) |

Do gry wystarczy jeden kontroler: dłoń trzyma kierownicę przyciskiem grip, a gałka do tyłu hamuje. W VR położenie dłoni pokazują małe kulki: cyjanowa to wolna dłoń, różowa to dłoń trzymająca kierownicę. Wibracja przy zebraniu kryształu trafia do dłoni, która trzyma kierownicę, a gdy kierownica jest wolna – do obu kontrolerów. Start TURBO, rozbicie auta i zderzenie czuć w obu kontrolerach.

**Odstępstwa od szablonu:**
- Strzałki na desktopie sterują autem zamiast obracać widok. Widok na monitorze jest stały, do przodu.
- Auto nie ma gazu: strzałka w górę i prawy spust nic nie robią. Marker TEST jest tylko pod SPACJĄ.
- HOME w VR dopasowuje fotel.

**Kąt widzenia (FOV):** na monitorze kadr rozszerza się płynnie z prędkością, od 66° do 86° w pionie (stałe `FOV_DRIVE` i `FOV_FAST`). Gdy widać tablicę z tekstem, jest węższy (50°), żeby dało się ją przeczytać. Kamera się przy tym nie przesuwa ani nie obraca. W goglach FOV wynika z soczewek i program go nie zmienia.

## Markery BIOPAC
| Kod | Nazwa | Kiedy |
|---|---|---|
| 1 | START | ENTER lub A |
| 2 | END | koniec 300 s albo E/B |
| 3 | TEST | SPACJA |
| 4 | ABORT | R lub ESC w trakcie sesji |
| 5 | RESET | po R |
| 11 | GAME_START | 6 s – pojawiają się kryształy |
| 13 | CLOSING_START | 280 s – koniec nowych kryształów, powrót do prędkości bazowej |
| 21 | POWERUP | każde zebranie kryształu |
| 22 | COMBO_LOST | utrata combo (ominięcie, zderzenie albo hamowanie), tylko gdy combo > 0 |
| 23 | TURBO_START | pełny pasek, początek TURBO (8 s) |
| 24 | CRASH | trafienie auta: rozbicie w TURBO (nagroda) albo zderzenie poza TURBO (strata) |

Kody 1–5 są ustalone przez protokół. Domyślny tryb to `MARKER_MODE = 'OFF'`: markery trafiają wtedy tylko do konsoli i nie jest potrzebny żaden sprzęt. Kod 24 ma dwa znaczenia. Rozbicie w TURBO przypada do ok. 9 s po kodzie 23. Przy zderzeniu poza TURBO zaraz po 24 przychodzi 22, o ile combo było większe od zera. W TURBO kryształy przychodzą co ok. 0,9 s, a auta najwyżej raz między dwoma kryształami. Daje to ok. 2 markery na sekundę. Impuls TTL z przerwą trwa 0,25 s, czyli mieszczą się 4 na sekundę, ale przy kilku zdarzeniach naraz marker może przyjść z opóźnieniem do ok. 0,5 s. Wpis w konsoli nie dowodzi odbioru. Odbiór potwierdza dopiero prowadzący w zapisie AcqKnowledge.

## Instalacja, wersja Vizarda i zależności
1. WorldViz Vizard 8.3.1 na Windows. Nie są potrzebne żadne pakiety z pip.
2. Otwórz `main.py` w Vizardzie i naciśnij F5. Wybierz „Desktop / Monitor” albo „VR / Gogle (OpenXR)”.
3. Dźwięki i muzyka leżą w `assets/audio` (pliki WAV, razem ok. 11 MB). Brak pliku nie przerywa doświadczenia: skrypt wypisze ostrzeżenie i zagra bez dźwięku. Pliki można odtworzyć dowolnym Pythonem 3: `python tools/make_sounds.py` i `python tools/make_music.py`.
4. VR: Meta Quest 2 lub 3 przez Quest Link albo Air Link, z Meta Horizon Link jako aktywnym środowiskiem OpenXR. Gdy OpenXR jest niedostępny, skrypt wypisze komunikat i przejdzie w tryb desktop.
5. Graj na siedząco, patrząc przed siebie. Fotel i kierownica ustawiają się względem głowy przy starcie skryptu, przy starcie sesji i po HOME na postoju.
6. Licencja Free kończy skrypt po 5 minutach od uruchomienia (F5). Pełne 300 s sesji trzeba więc testować na licencji pełnej lub Lite. Do krótkich testów można lokalnie zmniejszyć `SESSION_SECONDS`, ale w repozytorium musi zostać 300.

Parametry gry są na górze `main.py`, m.in. `BASE_SPEED`, `BOOST_STEP`, `MAX_LEVEL`, `TURBO_BOOST`, `TURBO_SECONDS`, `FOV_DRIVE`, `FOV_FAST`, `POWERUP_SPACING`, `LANE_JUMPS`, `PICKUP_RADIUS`, `TRAFFIC_CHANCE`, `CAR_SPEED`, `CURVE_MAX`, `MUSIC_VOLUME`. Trudność najłatwiej zmienić przez `PICKUP_RADIUS` (większy = łatwiej).

**Wariant łagodny:** `GENTLE = True` obniża prędkość bazową do ok. 43 km/h, a najwyższą do ok. 130 km/h w TURBO, przyspiesza najwyżej o 4 m/s², spowalnia inne auta, mniej rozszerza kadr oraz wyłącza smugi światła i tunel. Zasady gry zostają te same. Tego wariantu jeszcze nie testowano.

## Hipoteza dotycząca EDA i HRV
Porównanie z 5-minutową linią bazową z protokołu BIOPAC:
- **EDA (SCL):** średni poziom przewodnictwa skóry w fazie gry (marker 11 → 13) będzie wyższy niż w linii bazowej. W fazie wyciszenia (13 → 2) zacznie spadać.
- **EDA (SCR):** po zdarzeniach 21–24 wystąpią reakcje fazowe w typowym oknie 1–3 s. Hipoteza dodatkowa: reakcje po 22 (utrata combo) i 23 (start TURBO) będą większe niż po 21, bo te zdarzenia są rzadsze i mniej przewidywalne.
- **EDA w TURBO:** w ciągu 8 s po 23 poziom przewodnictwa będzie wyższy niż w 8 s przed nim.
- **HRV (RMSSD):** RMSSD w fazie gry będzie niższe niż w linii bazowej, co odpowiada wycofaniu aktywności przywspółczulnej przy zaangażowaniu w zadanie.

Ograniczenia:
- złudzenie ruchu, szybka muzyka i ewentualny dyskomfort mogą same podnosić pobudzenie, niezależnie od nagród;
- ruch dłoni na kierownicy może dawać artefakty EDA. Proponuję elektrody EDA na dłoni, która nie steruje (do gry wystarczy jeden kontroler), do uzgodnienia z prowadzącym;
- zdarzenia 21 następują gęsto (przy najwyższej prędkości co ok. 0,9–1,1 s), więc pojedyncze SCR się nałożą. Lepiej analizować uśrednione okna albo rzadsze zdarzenia 22 i 23.

## Testy i sprzęt
- Wersja 0.1 (stała prędkość, bez sterowania): autor uruchomił ją 09.12.2026. Uwagi: auto ruszało za wolno, a napisy powinny znikać. Na tej podstawie powstała jazda sterowana przez gracza.
- Wersja 0.5: autor uruchomił ją 17.12.2026. Uwagi: ogólnie dobrze, ale zbieranie było za łatwe, obiekty leżały za blisko siebie, jazda mogła być dynamiczniejsza, a auta zachowywały się nienaturalnie. Na tej podstawie powstała wersja 0.6.
- Wersja 0.6:
  - Desktop: NIE TESTOWANO
  - VR: NIE TESTOWANO (planowane: Meta Quest 2 przez Link)
  - BIOPAC: NIE TESTOWANO (`MARKER_MODE = 'OFF'`)
  - Pełne 300 s: NIE TESTOWANO (wymaga licencji pełnej lub Lite)
- Kontrola automatyczna bez Vizarda (17.12.2026):
  - wersja 0.6, kompilacja interpreterem z Vizarda 8 (Python 3.13) i składnia zgodna z Pythonem 3.8: ZALICZONO;
  - wersja 0.5, symulacja całej sesji na atrapach modułów `viz` i `openxr`, desktop i VR: ZALICZONO (przed końcowymi poprawkami jasności efektów i głośności). Objęła prędkości, combo, kulki, TURBO, rozbijanie i zderzenia, markery 1, 2, 4, 5, 11, 13 i 21–24, muzykę, koniec po 300 s, reset do stanu początkowego i tę samą trasę dla różnych graczy. Wersji 0.6 nie sprawdzono w symulacji;
  - wersja 0.5, migotanie w podglądzie komputerowym, próg 3 błysków na sekundę (WCAG 2.3.1): NIE ZALICZONO. Szczegóły są w sekcji „Bezpieczeństwo i ograniczenia”.

  Ta kontrola nie zastępuje testu w Vizardzie ani w goglach.

Do sprawdzenia w Vizardzie:
- czy auta jadą i zmieniają pasy naturalnie, a trafione odlatują na bok, nie w stronę gracza;
- czy rozszerzający się kadr na monitorze pomaga, a nie męczy;
- czy trzy warstwy muzyki grają równo i bez przerwy na końcu pętli (ok. 13,7 s);
- czy `viz.playSound` odtwarza nakładające się dźwięki bez przerywania (dokumentacja tego nie opisuje) i czy całość nie jest za głośna;
- czy efekty są wyraźne, ale nie zasłaniają drogi i nie rażą w goglach;
- płynność klatek w VR, zwłaszcza w TURBO;
- trudność: czy przy najwyższej prędkości da się zbierać kryształy i omijać auta;
- czytelność polskich znaków na tablicy i licznika combo w goglach;
- komfort przy 202–252 km/h i na zakrętach.

## Bezpieczeństwo i ograniczenia
- **Migające światło: ryzyko przy padaczce fotogennej.** W grze nakłada się wiele szybkich, jasnych efektów. W pomiarze wersji 0.5 na podglądzie komputerowym (17.12.2026) środek obrazu przekraczał zalecany próg 3 błysków na sekundę: zwykle było to 3,5–5, a w pojedynczych miejscach do 7,5. Dotyczyło to ok. 3–6% badanych pól obrazu. Po pomiarze ściszyłem pierścienie, odłamki i bramy, a w wersji 0.6 rozsunąłem kryształy, bramy i łuki, ale wzrosła też prędkość. Pomiaru nie powtórzyłem, więc nie wiadomo, czy wersja 0.6 mieści się w progu. Dlatego **osoby z padaczką, z napadami w wywiadzie lub wrażliwe na migające światło nie powinny brać udziału.** Migotanie ograniczają:
  - wspólny limit białych rozbłysków: najwyżej dwa na sekundę, kolejne zdarzenia sygnalizuje kolor, ruch i dźwięk;
  - bramy i łuki tunelu przygasają, zanim przelecą obok oczu;
  - iskry i odłamki jaśnieją dopiero, gdy się rozlecą, a kulki z bliska nie rosną w polu widzenia;
  - brak rozbłysków całego obrazu i stroboskopu.
- **Złudzenie ruchu (wekcja) jest tu bardzo silne**, bo auto przyspiesza do ok. 202 km/h, a w TURBO do ok. 252 km/h. Przyspieszenia sięgają 10 m/s² (16 m/s² w TURBO, 12 m/s² przy pełnym hamowaniu), więc choroba symulatorowa jest bardziej prawdopodobna niż przy spokojnej jeździe. Ryzyko ograniczają:
  - **brak programowego obrotu i przesuwania widoku**: na zakrętach droga wygina się przed autem i płynie w stronę gracza, a w VR o kierunku patrzenia decyduje wyłącznie głowa;
  - nieruchome niebo, słońce, góry i miasto jako stałe odniesienie oraz stały kokpit jako rama;
  - łagodne zakręty o promieniu co najmniej ok. 360 m, przedzielone prostymi;
  - płynne zmiany prędkości, bez skoków;
  - brak wstrząsów, drgań i przechyłów, także przy zderzeniu: trafione auto i odłamki lecą do przodu i na bok, a prędkość spada płynnie;
  - hamulec działa zawsze i zatrzymuje auto. Kosztuje combo, ale nigdy nie kończy sesji;
  - dopasowanie fotela tylko na postoju, nigdy w trakcie jazdy;
  - wariant `GENTLE` dla osób, którym pełna prędkość nie odpowiada.
- **Dźwięk:** muzyka narasta płynnie przez sekundę i cichnie po zatrzymaniu auta. Pojedyncze dźwięki są krótkie (szczyt ok. 30% skali) i zawsze wynikają z działania uczestnika. Głośność w goglach trzeba ustawić przed sesją.

W każdej chwili można zahamować, zamknąć oczy, zdjąć gogle lub nacisnąć ESC. Doświadczenie odbywa się na siedząco.

- Doświadczenie celowo podnosi pobudzenie. Nie jest przeznaczone dla osób, którym silne bodźce lub rywalizacja mogą szkodzić. Osoby wrażliwe na chorobę lokomocyjną powinny zacząć od trybu desktop i wariantu `GENTLE`.
- Prototyp dydaktyczny, nie zwalidowana interwencja kliniczna. Nie zapisuje żadnych danych uczestnika, także wyników combo.

## Zasoby i autorstwo
Zobacz [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego. Wygenerowane dźwięki i muzyka w `assets/audio`: CC BY-SA 4.0.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.

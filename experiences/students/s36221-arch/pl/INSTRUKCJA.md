[Wersja angielska](../en/README.md)

# Vaporwave Drive (tytuł roboczy)

> **Stan: wersja 0.4 (przygotowanie do zajęć 3).** Retro jazda w stylu gier arcade z lat 80., nastawiona na pobudzenie. Auto jedzie samo, a uczestnik kieruje nim tak, żeby zbierać świecące kryształy (power-upy). Każdy zebrany kryształ przyspiesza auto i podbija combo. Ominięty kryształ spowalnia auto i zeruje combo. Sesja trwa 300 s.

## Autorstwo i cytowanie
- Autor: s36221-arch (pseudonim)
- Rok powstania: 2026
- Tytuł projektu: Vaporwave Drive (tytuł roboczy)
- Adres oryginalnego projektu: https://github.com/s36221-arch/XR-LivingLab-OpenVR/tree/vaporwave-drive/experiences/students/s36221-arch
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: s36221-arch (2026). *Vaporwave Drive* [Doświadczenie VR, wersja 0.4]. XR Living Lab, IP PAN. https://github.com/s36221-arch/XR-LivingLab-OpenVR/tree/vaporwave-drive/experiences/students/s36221-arch
- Wkład własny i wcześniejsze prace:
  - Koncepcja doświadczenia jest własna. Cel (pobudzenie) został ustalony po prezentacji koncepcji u prowadzącego 11.12.2026.
  - Szkielet `main.py` pochodzi z [szablonu XR Living Lab](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/template): wybór trybu wyświetlania, obsługa przycisków kontrolera i stopka BIOPAC. Zmiany w nim opisałem w sekcji „Sterowanie”.
  - Dwa fragmenty kodu technicznego pochodzą z przykładów kursu:
    - funkcja `mesh()` (budowa siatki z trójkątów) z przykładu [„Liście na strumieniu”](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream);
    - obrót wektora kwaternionem i odczyt kontrolerów z przykładu [„Portal sztuki”](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/art_portal).
  - Własny wkład: scena vaporwave, kokpit, droga z zakrętami, model jazdy, power-upy, combo, efekty zebrania, neonowe bramy, dźwięki (generowane skryptem `tools/make_sounds.py`), kierownica chwytana w VR, dopasowanie fotela i teksty.

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Cel i mechanizm psychologiczny
**Cel:** krótkotrwałe podniesienie pobudzenia (ang. *arousal*) uczestnika – poczucia energii i aktywizacji. Pobudzenie rozumiem jako jeden z dwóch podstawowych wymiarów stanu afektywnego, obok przyjemności (Russell, 1980).

**Mechanizm:** pętla nagrody z natychmiastową informacją zwrotną, zbudowana z elementów znanych z gier arcade.
1. **Stały ruch i jedno zadanie.** Auto jedzie samo z prędkością bazową ok. 43 km/h. Uczestnik nie dodaje gazu, tylko kieruje i wyłapuje kryształy pojawiające się co ok. 42 m na jednym z czterech pasów.
2. **Natychmiastowa nagroda.** Zebranie kryształu daje w tej samej chwili kilka sygnałów: dźwięk, którego wysokość rośnie z długością serii, rozbłysk kryształu z rozchodzącymi się pierścieniami, iskry, napis z długością serii, wibrację kontrolera (silniejszą przy dłuższej serii) oraz podskakujący licznik „COMBO xN” w rogu deski rozdzielczej. Część iskier wpada do licznika, więc widać, skąd biorą się punkty. Co piąty kryształ w serii daje większą nagrodę: akord, więcej iskier i napis „SUPER!”, „MEGA!” lub „ULTRA!”. Do tego auto przyspiesza o 2,5 m/s, aż do ok. 115 km/h po ośmiu kryształach z rzędu.
3. **Eskalacja.** Każdy kolejny kryształ podnosi prędkość, ton dźwięku i jasność neonowych bram nad drogą. Wyższa prędkość oznacza mniej czasu na reakcję, więc zadanie samo staje się trudniejsze.
4. **Ryzyko utraty.** Ominięcie kryształu zeruje combo (cichy opadający dźwięk) i obniża prędkość o dwa poziomy. Hamowanie też zeruje combo. Uczestnik ma więc coś do stracenia, co podtrzymuje uwagę.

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
- **Kryształy** mają barwy palety vaporwave: cyjanowy rdzeń i magentową aureolę. Wyłaniają się z koloru horyzontu, więc nie wyskakują nagle. Z bliska kryształ lekko wychyla się w stronę auta. To tylko efekt wizualny: o zebraniu decyduje pas, na którym kryształ leży.
- **Iskry i pierścienie** po zebraniu mają te same barwy neonów, a ich światło sumuje się z obrazem jak prawdziwa poświata.
- **Neonowe bramy** nad drogą świecą tym mocniej, im wyższe doładowanie. Przy pustym combo są przygaszone, przy pełnym jarzą się magentą i cyjanem. Zmiana jasności trwa co najmniej 2 s.
- **Licznik combo** zmienia kolor wraz z serią, przechodząc przez barwy sceny: cyjan, magenta, róż i brzoskwinia słońca.
- **Słońce, niebo i miasto** stoją w miejscu, nawet gdy droga skręca, i są stałym punktem odniesienia.

Referencją była grafika w stylu vaporwave od autora (moodboard). Obraz **nie jest częścią repozytorium**. Scenę odtworzyłem w kodzie, a z obrazu przejąłem tylko paletę kolorów. Kokpit i maska są ogólne, bez cech konkretnej marki auta. Projekt nawiązuje do gatunku gier, ale nie kopiuje żadnej konkretnej gry, jej grafiki, muzyki ani tras.

## Procedura i czas trwania
| Faza | Czas | Co się dzieje | Marker |
|---|---|---|---|
| Ekran powitalny | poza czasem | Auto stoi. Na tablicy za maską są zasady i sterowanie. W VR fotel dopasowuje się do pozycji głowy. | — |
| Orientacja | 0–8 s | ENTER lub A. Auto płynnie rusza do prędkości bazowej. Tablica zostaje 8 s, potem chowa się za maskę. | 1 START |
| Gra | 8–280 s | Pojawiają się kryształy. Zbieranie przyspiesza auto i buduje combo, a ominięcie spowalnia auto i zeruje combo. | 11 GAME_START, 21 POWERUP, 22 COMBO_LOST |
| Wyciszenie | 280–300 s | Nie pojawiają się nowe kryształy. Auto wraca do prędkości bazowej, a bramy gasną. | 13 CLOSING_START |
| Koniec | 300 s albo E/B | Auto łagodnie hamuje do zatrzymania. Tablica: „Koniec przejażdżki. Najlepsze combo: xN. R – od nowa, ESC – wyjście”. | 2 END |

Układ kryształów powstaje ze stałego ziarna losowania, więc każdy uczestnik dostaje tę samą trasę. Ułatwia to porównanie przebiegów.

**Instrukcja dla uczestnika** (wyświetlana na tablicy przed startem):
> Auto jedzie samo. Zbieraj świecące kryształy. Każdy kryształ przyspiesza auto i podbija combo. Ominięty kryształ – auto zwalnia, combo spada. Skręt: strzałki w bok albo chwyć kierownicę (grip). Hamulec: strzałka w dół / lewy spust (zeruje combo). Dyskomfort? Hamuj, zamknij oczy lub zdejmij gogle. ENTER lub A – start.

## Sterowanie w trybie desktop i VR
| Klawiatura | Kontroler Quest | Działanie |
|---|---|---|
| ENTER | A | Start sesji (marker START) |
| Strzałki w lewo i w prawo | Chwyt kierownicy przyciskiem grip (jedna lub dwie dłonie) albo gałka w bok | Skręt |
| Strzałka w dół | Lewy spust lub gałka do tyłu | Hamulec bezpieczeństwa (zeruje combo i doładowanie) |
| SPACJA | — | Marker testowy TEST (operator) |
| E | B | Zakończenie (marker END), auto łagodnie hamuje |
| R | — | Przerwanie i reset do stanu początkowego (ABORT + RESET) |
| H | — | Ukrycie lub pokazanie tablicy (operator) |
| HOME | — | Desktop: przywrócenie widoku. VR: ponowne dopasowanie fotela (tylko na postoju). |
| ESC | — | Bezpieczne wyjście (ABORT) |

Do gry wystarczy jeden kontroler: dłoń trzyma kierownicę przyciskiem grip, a gałka do tyłu hamuje. W VR położenie dłoni pokazują małe kulki: cyjanowa to wolna dłoń, różowa to dłoń trzymająca kierownicę. Wibracja przy zebraniu kryształu trafia do dłoni, która trzyma kierownicę, a gdy kierownica jest wolna – do obu kontrolerów.

**Odstępstwa od szablonu:**
- Strzałki na desktopie sterują autem zamiast obracać widok. Widok na monitorze jest stały, do przodu.
- Auto nie ma gazu: strzałka w górę i prawy spust nic nie robią. Marker TEST jest tylko pod SPACJĄ.
- HOME w VR dopasowuje fotel.

## Markery BIOPAC
| Kod | Nazwa | Kiedy |
|---|---|---|
| 1 | START | ENTER lub A |
| 2 | END | koniec 300 s albo E/B |
| 3 | TEST | SPACJA |
| 4 | ABORT | R lub ESC w trakcie sesji |
| 5 | RESET | po R |
| 11 | GAME_START | 8 s – pojawiają się kryształy |
| 13 | CLOSING_START | 280 s – koniec nowych kryształów, powrót do prędkości bazowej |
| 21 | POWERUP | każde zebranie kryształu |
| 22 | COMBO_LOST | utrata combo (ominięcie albo hamowanie), tylko gdy combo > 0 |

Kody 1–5 są ustalone przez protokół. Domyślny tryb to `MARKER_MODE = 'OFF'`: markery trafiają wtedy tylko do konsoli i nie jest potrzebny żaden sprzęt. Przy najwyższej prędkości kryształy przychodzą co ok. 1,3 s, a impuls TTL trwa 0,25 s z przerwą, więc kolejka markerów nadąża. Wpis w konsoli nie dowodzi odbioru. Odbiór potwierdza dopiero prowadzący w zapisie AcqKnowledge.

## Instalacja, wersja Vizarda i zależności
1. WorldViz Vizard 8.3.1 na Windows. Nie są potrzebne żadne pakiety z pip.
2. Otwórz `main.py` w Vizardzie i naciśnij F5. Wybierz „Desktop / Monitor” albo „VR / Gogle (OpenXR)”.
3. Dźwięki leżą w `assets/audio` (pliki WAV). Brak pliku nie przerywa doświadczenia: skrypt wypisze ostrzeżenie i zagra bez dźwięku. Pliki można odtworzyć dowolnym Pythonem 3: `python tools/make_sounds.py`.
4. VR: Meta Quest 2 lub 3 przez Quest Link albo Air Link, z Meta Horizon Link jako aktywnym środowiskiem OpenXR. Gdy OpenXR jest niedostępny, skrypt wypisze komunikat i przejdzie w tryb desktop.
5. Graj na siedząco, patrząc przed siebie. Fotel i kierownica ustawiają się względem głowy przy starcie skryptu, przy starcie sesji i po HOME na postoju.
6. Licencja Free kończy skrypt po 5 minutach od uruchomienia (F5). Pełne 300 s sesji trzeba więc testować na licencji pełnej lub Lite. Do krótkich testów można lokalnie zmniejszyć `SESSION_SECONDS`, ale w repozytorium musi zostać 300.

Parametry gry są na górze `main.py`: `BASE_SPEED`, `BOOST_STEP`, `MAX_LEVEL`, `MISS_LEVEL_DROP`, `POWERUP_SPACING`, `PICKUP_RADIUS`, `POWERUPS_FROM`, `CLOSING_AT`, `CURVE_MAX`, `STEER_LATERAL`, `TEXT_SECONDS`. Najwyższą prędkość można obniżyć przez `MAX_LEVEL` albo `BOOST_STEP`, jeśli testy komfortu tego wymagają.

## Hipoteza dotycząca EDA i HRV
Porównanie z 5-minutową linią bazową z protokołu BIOPAC:
- **EDA (SCL):** średni poziom przewodnictwa skóry w fazie gry (marker 11 → 13) będzie wyższy niż w linii bazowej. W fazie wyciszenia (13 → 2) zacznie spadać.
- **EDA (SCR):** po zdarzeniach 21 (zebranie) i 22 (utrata combo) wystąpią reakcje fazowe w typowym oknie 1–3 s. Hipoteza dodatkowa: reakcje po 22 będą większe niż po 21, bo strata jest rzadsza i mniej przewidywalna.
- **HRV (RMSSD):** RMSSD w fazie gry będzie niższe niż w linii bazowej, co odpowiada wycofaniu aktywności przywspółczulnej przy zaangażowaniu w zadanie.

Ograniczenia:
- złudzenie ruchu i ewentualny dyskomfort mogą same podnosić pobudzenie, niezależnie od nagród;
- ruch dłoni na kierownicy może dawać artefakty EDA. Proponuję elektrody EDA na dłoni, która nie steruje (do gry wystarczy jeden kontroler), do uzgodnienia z prowadzącym;
- zdarzenia 21 następują gęsto (przy najwyższej prędkości co ok. 1,3 s), więc pojedyncze SCR mogą się nakładać. Lepiej analizować uśrednione okna albo zdarzenia 22.

## Testy i sprzęt
- Wersja 0.1 (stała prędkość, bez sterowania): autor uruchomił ją 09.12.2026. Uwagi: auto ruszało za wolno, a napisy powinny znikać. Na tej podstawie powstała jazda sterowana przez gracza.
- Wersja 0.4:
  - Desktop: NIE TESTOWANO
  - VR: NIE TESTOWANO (planowane: Meta Quest 2 przez Link)
  - BIOPAC: NIE TESTOWANO (`MARKER_MODE = 'OFF'`)
  - Pełne 300 s: NIE TESTOWANO (wymaga licencji pełnej lub Lite)
- Kontrola automatyczna bez Vizarda (17.12.2026), ZALICZONO:
  - kompilacja interpreterem z Vizarda 8 (Python 3.13) i składnia zgodna z Pythonem 3.8;
  - symulacja całej sesji na atrapach modułów `viz` i `openxr`, sprawdzone:
    - prędkość bazowa, przyspieszanie przy zbieraniu (do 32 m/s), zwalnianie przy ominięciu, hamulec zerujący combo, spowolnienie poza drogą;
    - licznik combo, dźwięki w kolejności wysokości, akord co piąty kryształ, markery 1, 2, 4, 5, 11, 13, 21 i 22 we właściwych chwilach;
    - faza wyciszenia, koniec po 300 s z najlepszym combo na tablicy, brak markerów po END;
    - reset do stanu początkowego (także efektów zebrania) i ta sama trasa kryształów po resecie;
    - jasność efektu zebrania i licznika przy 60, 72 i 90 klatkach na sekundę: najwyżej jedno rozjaśnienie na sekundę w każdym z nich;
    - w VR: chwyt kierownicy jedną dłonią, wibracja tylko w dłoni na kierownicy i rosnąca z combo, hamulec spustem, A i B.

  Ta kontrola nie zastępuje testu w Vizardzie ani w goglach.

Do sprawdzenia w Vizardzie:
- czy `viz.playSound` odtwarza nakładające się dźwięki bez przerywania (dokumentacja tego nie opisuje);
- czy efekt zebrania jest wyraźny, ale nie zasłania drogi i nie razi w goglach;
- czy wibracja jest wyczuwalna, ale nie przeszkadza;
- czytelność polskich znaków na tablicy i licznika combo w goglach;
- płynność klatek w VR;
- trudność: czy kryształy da się zebrać przy najwyższej prędkości;
- komfort przy prędkości ok. 115 km/h i na zakrętach.

## Bezpieczeństwo i ograniczenia
- **Złudzenie ruchu (wekcja) jest tu silne**, bo auto przyspiesza do ok. 115 km/h i jedzie po zakrętach. Ryzyko ograniczają:
  - **brak programowego obrotu i przesuwania widoku**: na zakrętach droga wygina się przed autem i płynie w stronę gracza, a w VR o kierunku patrzenia decyduje wyłącznie głowa;
  - nieruchome niebo, słońce, góry i miasto jako stałe odniesienie;
  - łagodne zakręty o promieniu co najmniej ok. 360 m, przedzielone prostymi;
  - umiarkowane przyspieszenia (do 4 m/s²) i płynne zmiany prędkości, bez skoków;
  - hamulec działa zawsze i zatrzymuje auto. Kosztuje combo, ale nigdy nie kończy sesji;
  - brak wstrząsów, drgań i przechyłów; wyjazd poza drogę tylko łagodnie spowalnia auto;
  - stały kokpit jako rama odniesienia;
  - dopasowanie fotela tylko na postoju, nigdy w trakcie jazdy.
- **Bodźce nagrody są krótkie, ale nie gwałtowne:**
  - efekt zebrania jest lokalny: rozbłysk kryształu trwa ok. 0,2 s, pierścienie ok. 0,4 s, a iskry i napis płynnie gasną w niecałą sekundę. Nie ma rozbłysku całego obrazu ani stroboskopu (najwyżej ok. 0,8 zebrania na sekundę);
  - poświata licznika rozjaśnia się łagodnie raz na kryształ, niezależnie od liczby wpadających iskier;
  - jasność bram zmienia się płynnie przez co najmniej 2 s;
  - dźwięki są krótkie i ciche (szczyt ok. 30% skali, dźwięk utraty combo jeszcze ciszej) i zawsze wynikają z działania uczestnika.

  W każdej chwili można zahamować, zamknąć oczy, zdjąć gogle lub nacisnąć ESC. Doświadczenie odbywa się na siedząco.
- Doświadczenie celowo podnosi pobudzenie. Nie jest przeznaczone dla osób, którym silne bodźce lub rywalizacja mogą szkodzić. Osoby wrażliwe na chorobę lokomocyjną powinny zacząć od trybu desktop.
- Prototyp dydaktyczny, nie zwalidowana interwencja kliniczna. Nie zapisuje żadnych danych uczestnika, także wyników combo.

## Zasoby i autorstwo
Zobacz [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego. Wygenerowane dźwięki w `assets/audio`: CC BY-SA 4.0.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.

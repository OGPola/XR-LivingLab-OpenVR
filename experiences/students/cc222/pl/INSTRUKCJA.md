[Wersja angielska](../en/README.md)

# Rzeka obrazów

## Autorstwo i cytowanie
- Autorzy: cc222
- Rok powstania: 2026
- Tytuł projektu: Rzeka obrazów
- Adres oryginalnego projektu: https://github.com/cc222/XR-LivingLab-OpenVR/tree/feature/newExperimetS35865/experiences/students/cc222
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: cc222 (2026). *Rzeka obrazów* [Doświadczenie VR, wersja robocza 0.1]. XR Living Lab, IP PAN. URL.
- Informacja o wkładzie własnym i wykorzystanych wcześniejszych pracach: kod oparty na przykładzie [„Liście na strumieniu” – alfa 0.1](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream) (XR Living Lab IP PAN, GPL-3.0). Wkład własny: proceduralne obrazy na tratwach zamiast liści, nieruchomy obraz-kotwica na sztaludze, mechanika „powrotu do kotwicy”, nowe komunikaty, paleta barw i koncepcja.

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Koncepcja
Uczestnik stoi na pomoście nad spokojnym strumieniem. Nurtem powoli odpływają małe, abstrakcyjne obrazy na tratwach. Na lewym brzegu stoi jeden większy, nieruchomy obraz na sztaludze: **kotwica**. Płynące obrazy przyciągają uwagę tak jak myśli i bodźce w codziennym życiu. Ćwiczenie polega na zauważaniu, że uwaga odpłynęła, i łagodnym powrocie do kotwicy.

Środowisko: „Rzeka jako ruchoma galeria” (katalog środowisk, przestrzenie przekraczające realizm, nr 7).
Ćwiczenie: „Powrót do kotwicy” (katalog ćwiczeń CBT i MBCT, nr 5).

## Cel i mechanizm psychologiczny
- **Cel:** trening łagodnego kierowania uwagą i zmniejszenie samokrytyki przy rozproszeniu.
- **Mechanizm:** uważność w duchu MBCT. Uczestnik zauważa moment rozproszenia (metapoznawcza świadomość) i świadomie wraca do wybranej kotwicy wizualnej. Każdy powrót jest traktowany jako sukces, a nie porażka. Nie oceniamy czasu patrzenia ani liczby rozproszeń.
- Ćwiczenie nie wymaga skupienia na oddechu ani ujawniania osobistych treści.

## Źródła naukowe
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression*, 2nd ed. Guilford Press.
- Katalog ćwiczeń psychologicznych CBT i MBCT, XR Living Lab IP PAN (ćwiczenie nr 5).

## Element artystyczny i jego funkcja
- **Obraz-kotwica** to stabilny punkt uwagi. Uczestnik wybiera w nim jeden kolor lub kształt i do niego wraca. Sztuka jest tu materiałem ćwiczenia, a nie tylko tłem.
- **Płynące obrazy** to metafora rozpraszaczy (myśli, bodźców). Są ciekawe, więc naturalnie przyciągają wzrok, ale odpływają same, bez wysiłku uczestnika.
- Wszystkie obrazy są abstrakcyjnymi kompozycjami generowanymi w kodzie (bloki, koła, pola barwne), więc nie wymagają zewnętrznych plików.

## Procedura i czas trwania
Obecna wersja (zajęcia 1–2) zawiera działającą scenę i roboczy 5-minutowy zegar z komunikatami:
1. Ekran startowy, ENTER.
2. Wybór koloru lub kształtu w kotwicy.
3. Swobodne oglądanie. SPACJA po zauważeniu rozproszenia sprawia, że kotwica łagodnie rozbłyskuje i pojawia się komunikat wspierający.
4. Zakończenie i pytanie refleksyjne.

Pełna, dopracowana sekwencja zostanie przygotowana na zajęciach 3.

## Sterowanie w trybie desktop i VR
| Desktop | Kontroler Quest | Działanie |
|---|---|---|
| ENTER | A | Rozpoczęcie |
| SPACJA | Prawy spust | „Zauważyłem rozproszenie”: powrót do kotwicy |
| P | B | Pauza i wznowienie |
| R | — | Reset sesji |
| H | — | Przełączenie napisów |
| Klik w okno, potem ruch myszą (prawy przycisk lub TAB oddaje kursor); strzałki lub WASD; HOME | Śledzenie głowy | Rozglądanie, przywrócenie widoku |
| ESC | — | Wyjście |

## Instalacja, wersja Vizarda i zależności
Vizard 8.3.1, Windows. Otwórz `main.py`, naciśnij F5 i wybierz Desktop lub VR (OpenXR). Brak zewnętrznych modeli, tekstur i bibliotek.

## Hipoteza dotycząca EDA i HRV
Robocza: w trakcie ćwiczenia oczekujemy stabilizacji lub spadku EDA oraz wzrostu HRV względem fazy startowej. Do weryfikacji na późniejszych zajęciach.

## Testy i sprzęt
- Desktop: NIE TESTOWANO
- VR: NIE TESTOWANO
- BIOPAC: NIE TESTOWANO

## Bezpieczeństwo i ograniczenia
- Brak wymuszonego ruchu kamery: uczestnik stoi w miejscu, ruszają się tylko obrazy.
- Możliwość pauzy i przerwania w każdej chwili.
- Brak nagłych bodźców i dźwięku. Brak zapisu danych uczestnika.
- Wersja robocza: komunikaty i czasy wymagają dopracowania, a działanie nie zostało jeszcze sprawdzone w Vizardzie.

## Zasoby i autorstwo
Zobacz [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.

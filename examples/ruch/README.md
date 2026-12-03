# RUCH: rozgrzewka

Test z opisu skilla [RUCH](../../skills/ruch/SKILL.md): pomarańczowa kulka spada, odbija się trzy razy coraz niżej i zmienia w kropkę napisu „Gotowe.”, 6 s, 9:16.

Otwórz `index.html` (z katalogu głównego repozytorium: `python3 -m http.server 8000`, potem `/examples/ruch/`). Suwak i `window.seek(sekundy)` rysują dowolną klatkę; `?t=2.4` otwiera konkretny moment. Nic nie odtwarza się samo.

Na co patrzeć:

- odbicia: każde niższe (× 0,5) i krótsze (× √0,5), wyliczone z fizyki; kulka ugina się tylko przy podłodze, w szybkim spadku lekko się wydłuża;
- tor po łuku: x hamuje krzywą `RUCH.land`, y wynika z grawitacji;
- kulka osiada w kropkę (`RUCH.settle`), a litery wchodzą z rozmycia od lidera „G” w nierównych odstępach (`leaderOffsets`, `overlap`);
- kamera przez cały czas lekko się przybliża i nie zawraca (`cameraDrift`);
- wszystkie czasy są w obiekcie `T`, a moment ostatniego styku w `window.__ruch.landed`.

Proponowane dźwięki (nie są wmiksowane w przykład): `pop` / `pop-2` / `sfx-pop` na kolejnych stykach z gain 0,45 → 0,35 → 0,25 i cichy `dsgnwhsh-quick-whoosh-soft` pod wejściem napisu. To syntetyczny przykład techniki, nie zatwierdzona produkcja.

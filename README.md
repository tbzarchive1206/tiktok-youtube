## Odtwarzanie

Filmy są osadzane z YouTube. Skrypt rozpoznaje m.in.:

- `https://www.youtube.com/shorts/2Fcq2g-CEIc`
- `https://www.youtube.com/watch?v=2Fcq2g-CEIc`
- `https://youtu.be/2Fcq2g-CEIc`
- `https://www.youtube.com/embed/2Fcq2g-CEIc`

Do iframe używany jest `youtube-nocookie.com/embed/VIDEO_ID`. Niepubliczne (unlisted) filmy YouTube działają w embedzie, o ile osadzanie nie zostało wyłączone przez właściciela filmu.

## Arkusz Google

Źródło: `https://docs.google.com/spreadsheets/d/1C0DP7DKN5QCO5GXdNDWYmvuK8RtGEkYp/edit`

## Filtrowanie według członków

Filtr korzysta wyłącznie z kolumny `Członkowie THE BOYZ`, importowanej do pola `members` w `data.js`. Opisy i hashtagi nie wpływają na dopasowanie. Wartości `THE BOYZ` i `All members` oznaczają cały zespół i pasują do każdego członka. Puste pole nie pasuje do konkretnego członka.

Po zmianie arkusza uruchom synchronizację GitHub Actions lub poczekaj na harmonogram (co 6 godzin). Import przerywa działanie bez nadpisania danych, jeśli brakuje kolumny członków.

Testy: `node scripts/test_member_filter.cjs` oraz `python scripts/test_update_tiktok_data.py` (wymagane openpyxl).

## Zmiany i wdrożenie (styczeń 2027)

1. Rozpakuj paczkę i skopiuj jej zawartość do głównego katalogu istniejącego repozytorium. Zachowaj katalog .github/workflows (może być ukryty). Nie dodawaj dodatkowego katalogu nadrzędnego.
2. Zatwierdź i wyślij pliki na GitHub.
3. W Actions wybierz Update TikTok archive → Run workflow, aby pobrać kolejne zmiany arkusza. Harmonogram nadal działa co sześć godzin. Workflow potrzebuje uprawnienia zapisu zawartości repozytorium.

Paczka zawiera data.js pobrane podczas przygotowania: 1188 wpisów. Daty 13 filmów @officl_theboyz pochodzą z kolumny Data (YYMMDD). Importer obsługuje także daty liczbowe eksportowane jako np. 260917.0, tekst YYMMDD oraz daty Excela. Data dla tego konta nie jest odtwarzana z adresu Instagrama.

Filtry ACCOUNT, MEMBER, CATEGORY i YEAR pozwalają zaznaczyć wiele pól bez klawisza Ctrl. Opcje w jednej grupie są łączone przez LUB, a różne grupy przez ORAZ. Brak zaznaczeń oznacza brak ograniczenia. RESET usuwa wszystkie zaznaczenia. Konta, kategorie i lata są budowane z aktualnych danych, bez ręcznego aktualizowania kodu.

Kategorie są odczytywane z kolumny Kategoria. Kilka kategorii w jednej komórce rozdziel przecinkiem, średnikiem, ukośnikiem, pionową kreską lub nową linią. W eksporcie użytym do paczki kolumna była pusta, więc filtr pokazuje No options yet. Po uzupełnieniu i synchronizacji opcje pojawią się automatycznie.

Nowe konta nie wymagają dopisywania do listy ani obecności @officl_theboyz lub @leesangyeon_hq w każdym imporcie. Konto odczytywane jest najpierw z kolumny Konto, a przy jej braku z adresu TikToka. Dla gościnnych kont z linkiem Instagram wpisz konto w kolumnie Konto; sam link do rolki nie identyfikuje autora. Wiersz musi mieć identyfikator filmu TikTok lub prawidłowy link YouTube. Brak kolumny członków, pusty wynik importu albo błąd pobrania nadal chronią istniejące data.js przed nadpisaniem.

Daty zmieniają tytuły wyświetlane na stronie. Strona nadal udostępnia link pobierania Google Drive; nie zmienia nazw plików zapisanych w Drive.

Weryfikacja: sześć testów importera Python oraz testy aliasów członków i połączonego wielokrotnego wyboru JavaScript. Te same testy są wykonywane w workflow przed synchronizacją.

# Wykład 8 – kody ze slajdów jako projekt PyCharm

Przykłady z wykładu 8 (testowanie przejść między stanami) jako uporządkowany projekt testów:
modele maszyn stanów w czystym Pythonie w `src/statemachine/`, pomocnicze funkcje Selenium i bazy
danych w `src/webtests/`, testy w `tests/`, przykłady do uruchamiania ręcznie w `examples/`.
Kod (nazwy, komentarze) jest po angielsku, jak w ćwiczeniach. Nazwy stanów i zdarzeń z diagramów
(`Otwarte`, `zarygluj`, `P1`, `zły`) oraz identyfikatory SklepTO (`#zam-1`, `akcja.php`, komunikaty)
są **danymi** modelu i aplikacji – zostają po polsku.

Część testów nie potrzebuje przeglądarki (drzwi, bankomat, liczenie pokrycia, drzewo przejść),
część steruje SklepTO przez Selenium (znacznik `ui`), a część dodatkowo czyta bazę MySQL przez
PyMySQL – testy szarej skrzynki (znacznik `db`).

## Struktura

```text
w8_case/
├── pyproject.toml          # pytest: testpaths, pythonpath = src, znaczniki ui i db, xfail_strict
├── requirements.txt        # przypięte wersje: selenium, pytest, pytest-html, PyMySQL
├── .gitignore              # .venv, cache, reports/, .idea
├── src/
│   ├── statemachine/             # modele jako dane – bez przeglądarki
│   │   ├── door.py               # drzwi: 3 stany, 4 zdarzenia; InvalidTransition
│   │   ├── atm.py                # bankomat: tablica przejść + model z licznikiem (stan ukryty)
│   │   ├── coverage.py           # stany, przejścia (0-switch), pary (1-switch), coverage() → "3/4"
│   │   └── tree.py               # transition_tree() – drzewo przejść (rekurencja)
│   └── webtests/                 # Selenium, SklepTO i baza danych
│       ├── config.py             # SKLEPTO_URL, INTERNET_URL, SKLEPTO_DB_*, headless(), TIMEOUT
│       ├── browser.py            # create_driver() – te same opcje dla wszystkich testów
│       ├── pages.py              # reset_database, click_and_wait, flash, logged_in_as
│       ├── orders.py             # model zamówienia (TRANSITIONS), status, buttons, action_get …
│       ├── account.py            # konto: log_in, log_out, unlock, account_state, EVENTS, walk_path
│       └── db.py                 # PyMySQL: connect, account, set_failed_attempts, history
├── tests/
│   ├── conftest.py               # --headless, driver (session), sklep, jan, db, zrzut przy porażce
│   ├── test_door.py              # ścieżki i 8 przejść niepoprawnych drzwi
│   ├── test_coverage.py          # pokrycie stanów, przejść i par; drzewo przejść
│   ├── test_atm.py               # bankomat T1–T7, stan końcowy, brak resetu licznika (xfail)
│   ├── test_dynamic_controls.py  # the-internet /dynamic_controls jako maszyna stanów            (ui)
│   ├── test_orders.py            # zamówienia: UI, adres URL, przyciski, ścieżki                 (ui)
│   ├── test_account.py           # blokada konta: komunikaty licznika, odblokowanie               (ui)
│   ├── test_account_db.py        # szara skrzynka: licznik w bazie, stan ustawiony w bazie    (ui, db)
│   ├── test_order_history_db.py  # szara skrzynka: tabela order_history                       (ui, db)
│   └── test_session_cookies.py   # PHPSESSID: wylogowanie, przejęcie sesji, nowy identyfikator   (ui)
└── examples/                     # uruchamiane ręcznie, nie są zbierane przez python -m pytest
    ├── state_tables.py           # tablice stanów drukowane z modelu (drzwi, bankomat, zamówienie)
    ├── coverage_report.py        # co pokrywają ścieżki ze slajdu; drzewo przejść drzwi i bankomatu
    ├── missing_reset_demo.py     # ten sam ciąg zdarzeń: bankomat poprawny i z defektem
    └── db_peek.py                # stan ukryty z bazy: users, orders, order_history
```

## Przygotowanie SklepTO

1. XAMPP: **Start** przy **Apache** i **MySQL** (baza jest potrzebna – zamówienia i konta są w MySQL).
2. Folder aplikacji `sklepto` (z materiałów do zajęć) skopiowany do `xampp\htdocs\sklepto`.
3. `http://localhost/sklepto/install.php` – utworzenie bazy `sklepto` i danych startowych
   (wystarczy raz; testy same przywracają dane adresem `install.php?reset=1`).
4. Konta testowe: `jan / Haslo123`, `anna / Tajne456`, `zablokowany / Haslo123` (konto zablokowane).

Testy dynamicznych kontrolek korzystają ze strony `https://the-internet.herokuapp.com/dynamic_controls`,
więc wymagają internetu (inny adres: zmienna `INTERNET_URL`).

## Otwarcie w PyCharm

1. **File ▸ Open…** → folder `w8_case` → *Trust Project*.
2. **Settings ▸ Python ▸ Interpreter ▸ Add Interpreter ▸ Add Local Interpreter**:
   *Virtualenv*, nowe `.venv` w folderze projektu, Python 3.14.
3. Terminal PyCharm (PowerShell): `pip install -r requirements.txt`
4. **Settings ▸ Tools ▸ Python Integrated Tools**: *Default test runner* = **pytest**.
5. Prawy klik na `src` ▸ **Mark Directory as ▸ Sources Root**,
   na `tests` ▸ **Mark Directory as ▸ Test Sources Root**.

Sterownika nie trzeba instalować – pobiera go Selenium Manager.

## Uruchomienie

Polecenia dla terminala PyCharm (PowerShell), z folderu `w8_case`. Kopiuj je z bloku poniżej:
podgląd Markdown w tabelach potrafi zamienić cudzysłów na `&quot;`.

```powershell
# wszystkie testy (64 testy, ok. 1 min)
python -m pytest

# tylko modele bez przeglądarki (drzwi, bankomat, pokrycie, drzewo) – ułamek sekundy
python -m pytest -m "not ui"

# tylko testy z przeglądarką
python -m pytest -m ui

# tylko testy szarej skrzynki (baza danych)
python -m pytest -m db -v

# bez okna przeglądarki – w nagłówku wyniku: "headless: yes"
python -m pytest --headless

# jeden plik, jeden test
python -m pytest tests/test_orders.py -v
python -m pytest tests/test_door.py::test_invalid_transition -v

# test bankomatu z defektem – XFAIL (oczekiwana porażka)
python -m pytest tests/test_atm.py -v

# raport HTML (wtyczka pytest-html) – plik report.html w folderze projektu
python -m pytest --html=report.html --self-contained-html

# inny port XAMPP albo inna nazwa bazy
$env:SKLEPTO_URL = "http://localhost:8080/sklepto"
$env:SKLEPTO_DB_NAME = "sklepto"
python -m pytest
```

Przykłady z `examples/` uruchamia się ręcznie, każdy osobno:

```powershell
python examples/state_tables.py
python examples/coverage_report.py
python examples/missing_reset_demo.py
python examples/db_peek.py
```

Zmienna ustawiona w terminalu działa **tylko** dla poleceń wpisanych w tym terminalu.
Testy uruchamiane zieloną strzałką PyCharm jej nie widzą – tam:

- **Run ▸ Edit Configurations…** ▸ konfiguracja pytest ▸ *Additional Arguments*: `--headless`
  albo *Environment variables*: `HEADLESS=1`
- dla wszystkich nowych konfiguracji: **Edit configuration templates…** ▸ *Python tests* ▸ *pytest* – to samo

Zmienne środowiskowe projektu: `SKLEPTO_URL`, `INTERNET_URL`, `HEADLESS` (`1` = bez okna),
`WINDOW_SIZE`, `TIMEOUT`, `SKLEPTO_DB_HOST`, `SKLEPTO_DB_PORT`, `SKLEPTO_DB_NAME`,
`SKLEPTO_DB_USER`, `SKLEPTO_DB_PASS` (domyślnie: `127.0.0.1`, `3306`, `sklepto`, `root`, puste hasło – jak w XAMPP).

## Kolejność omawiania plików (zgodnie z wykładem)

Na wykładzie warto mieć otwarte obok siebie slajdy i PyCharm. Kolejność kroków = kolejność slajdów.

### Blok 1 – Model przejść i reprezentacje

| Krok | Slajdy | Plik / test | Co pokazać |
|---|---|---|---|
| 1 | Przykład: drzwi | `src/statemachine/door.py` | diagram = słownik `(stan, zdarzenie) → stan`; brak klucza = przejście niepoprawne |
| 2 | Stan czy zmienna?, pojęcie: stan widoczny i stan ukryty | `src/statemachine/atm.py` (`Atm.state`, `screen`, `attempts`) | ekran „PIN” + licznik = stany P1/P2/P3 modelu rozwiniętego |
| 3 | Tablica stanów, bankomat – tablica stanów | `examples/state_tables.py` | uruchomić: te same modele jako tablice; „—” = pusta komórka |

### Blok 2 – Kryteria pokrycia

| Krok | Slajdy | Plik / test | Co pokazać |
|---|---|---|---|
| 4 | Liczenie pokrycia w praktyce, pojęcie: zbiory w Pythonie | `src/statemachine/coverage.py` (`transitions_of`, `coverage`), `tests/test_coverage.py` | `set().union(*…)`, `keys() - covered` → 3/4 i brakujące przejście |
| 5 | Liczenie par – drzwi, pary przejść w kodzie | `coverage.py` (`pairs_of`, `all_pairs`), `test_coverage.py::test_door_has_6_pairs`, `test_0_switch_does_not_imply_1_switch` | `zip(t, t[1:])`; 4/4 przejść, ale tylko 3/6 par |
| 6 | Hierarchia kryteriów | `examples/coverage_report.py` | uruchomić: stany 3/3, przejścia 3/4, pary 2/6 i lista brakujących par |

### Blok 3 – Sekwencje testowe i przykłady

| Krok | Slajdy | Plik / test | Co pokazać |
|---|---|---|---|
| 7 | Drzewo przejść, drzewo w kodzie, pojęcie: rekurencja | `src/statemachine/tree.py`, `test_coverage.py::test_transition_tree_door` | reguły 1–5 ze slajdu jako komentarze w kodzie; 2 ścieżki drzwi, 7 ścieżek bankomatu |
| 8 | Bankomat – testy | `tests/test_atm.py` (`test_valid_transitions`, `test_final_state_accepts_no_event`) | T1–T7 jako `pytest.param` z id; stan końcowy nie przyjmuje zdarzeń |
| 9 | Zamówienie w SklepTO – model | `src/webtests/orders.py` (`TRANSITIONS`, `ORDER_IN_STATE`, `NAMES`) | model ze specyfikacji jako dane; #1–#5 po resecie bazy |
| 10 | Blokada konta – model z dozorem, co testować? | `tests/test_account.py` | komunikaty „Pozostało prób: 2/1”, konto `zablokowany`, odblokowanie |
| 11 | Dynamiczne kontrolki, testy, konsola | `tests/test_dynamic_controls.py` | stan sprawdzany po każdym zdarzeniu; klik w stanie *Włączanie* |

### Blok 4 – Typowe defekty

| Krok | Slajdy | Plik / test | Co pokazać |
|---|---|---|---|
| 12 | Przykład: brak resetu licznika | `examples/missing_reset_demo.py`, `test_atm.py` (`test_0_switch_paths_do_not_reveal_the_defect`, `test_pair_reveals_missing_reset`) | uruchomić: ekran ten sam, licznik inny; ścieżki 0-switch przechodzą, para – XFAIL |

### Blok 5 – Implementacja w pytest

| Krok | Slajdy | Plik / test | Co pokazać |
|---|---|---|---|
| 13 | Model jako dane, pojęcie: własny wyjątek i `pytest.raises` | `src/statemachine/door.py`, `tests/test_door.py::test_invalid_transition` | `raise InvalidTransition`; `with pytest.raises(…)` + stan bez zmian |
| 14 | Test jako sekwencja zdarzeń | `test_door.py::test_path` | komunikat asercji = kroki do miejsca porażki |
| 15 | Przejścia niepoprawne – parametryzacja | `test_door.py` (`REACH`, `ALL_PAIRS`, `INVALID`) | 8 testów = 8 pustych komórek; `list(product(…))` |
| 16 | Zdarzenie = żądanie HTTP, zdarzenie w DevTools – Network | `src/webtests/orders.py` (`click_action`) | POST `akcja.php` → 302 → GET `zamowienia.php` |
| 17 | Zdarzenie przez adres URL, pojęcie: GET jak kliknięcie, konsola | `orders.py` (`action_get`), `tests/test_orders.py` (`test_delivered_cannot_be_cancelled`, `test_invalid_transition_get`, `test_buttons_of_allowed_actions_only`) | serwer odrzuca zdarzenie; widoczne są **dokładnie** dozwolone przyciski |
| 18 | Oczekiwanie po zdarzeniu | `src/webtests/pages.py` (`click_and_wait`) | `staleness_of` + `ignored_exceptions` |
| 19 | Weryfikacja stanu przez UI | `orders.py` (`status`, `buttons`), `test_orders.py` (`test_valid_transition_ui`, `test_path_of_a_new_order`) | `data-status`, zbiór przycisków, stan końcowy bez akcji |
| 20 | Ścieżka modelu w aplikacji, pojęcie: słownik funkcji i `lambda` | `src/webtests/account.py` (`EVENTS`, `walk_path`, `account_state`), `test_account.py::test_all_states` | ścieżka `"A0 P L W A0 B A1 B A2 B Z"` jako tekst |
| 21 | Weryfikacja stanu przez bazę, PyMySQL, transakcja, zapytanie parametryzowane | `src/webtests/db.py`, fixture `db` w `tests/conftest.py`, `tests/test_account_db.py`, `tests/test_order_history_db.py`, `examples/db_peek.py` | `autocommit=True`, `%s`, `SKIPPED` bez MySQL |
| 22 | Ustawianie stanu przez bazę | `test_account_db.py::test_state_set_through_database` | skrót A0 → A2 jednym `UPDATE` |
| 23 | Sesje i ciasteczka, pojęcie: sesja, DevTools, przykład | `tests/test_session_cookies.py` | `delete_all_cookies`, druga przeglądarka z tym samym `PHPSESSID`, nowy identyfikator po logowaniu |
| 24 | Reset stanu przed testem, pojęcie: łańcuch fixture | `tests/conftest.py` (`driver`, `sklep`, `jan`, `db`) | reset bazy **i** ciasteczek – przeglądarka jest wspólna |
| 25 | Typowe błędy testera | `reports/screenshots/` (po nieudanym teście UI) | zrzut ekranu przy porażce |

## Dobre praktyki zastosowane w projekcie

| Praktyka | Gdzie |
|---|---|
| Układ `src/` + `tests/`; przykłady poza zbieranymi testami | struktura, `pyproject.toml` |
| Model (specyfikacja) jako **dane**: słownik `(stan, zdarzenie) → stan` | `door.py`, `atm.py`, `orders.py` |
| Przejścia niepoprawne wyliczone z modelu (iloczyn stanów i zdarzeń minus przejścia poprawne) | `test_door.py` |
| **Jedno** przejście niepoprawne na test; po nim sprawdzenie, że stan się nie zmienił | `test_door.py`, `test_orders.py` |
| Stan sprawdzany **po każdym** zdarzeniu; komunikat asercji pokazuje krok | `test_door.py::test_path`, `account.walk_path` |
| Pokrycie liczone kodem, a nie „na oko” | `coverage.py`, `test_coverage.py` |
| Każdy test zaczyna w stanie początkowym: reset bazy + nowa sesja | fixture `sklep` |
| Zdarzenie niedostępne w UI wywoływane adresem – sprawdzamy serwer, nie przycisk | `orders.action_get` |
| Stan ukryty sprawdzany w bazie; zapytania parametryzowane (`%s`), `autocommit=True` | `db.py` |
| Testy bazy pomijane (`SKIPPED`), gdy MySQL nie działa – reszta przebiegu zostaje | fixture `db` |
| Ustawienia (adresy, baza, tryb przeglądarki) w zmiennych środowiskowych | `config.py` |
| Jedna przeglądarka na przebieg; druga tworzona tylko do przejęcia sesji i zawsze zamykana (`finally`) | `conftest.py`, `test_session_cookies.py` |
| Defekt pokazany na modelu: `xfail` z powodem, `xfail_strict` | `test_atm.py`, `pyproject.toml` |
| Zrzut przy porażce testu UI: `reports/screenshots/<test>.png` | `tests/conftest.py` |

## Pojęcia nowe względem wcześniejszych wykładów – gdzie są w kodzie

| Pojęcie | Slajd | W projekcie |
|---|---|---|
| stan widoczny i stan ukryty | Pojęcie: stan widoczny i stan ukryty | `atm.py` (`screen`, `attempts`), `account.account_state` |
| zbiory: suma, różnica, część wspólna, `*` przy wywołaniu | Pojęcie: zbiory w Pythonie | `coverage.py`, `test_coverage.py` |
| `zip(t, t[1:])`, dwa `for` w jednym wyrażeniu | Pary przejść w kodzie | `coverage.pairs_of`, `all_pairs` |
| rekurencja, funkcja zagnieżdżona | Pojęcie: rekurencja | `tree.transition_tree` |
| własny wyjątek, `raise`, `pytest.raises` | Pojęcie: własny wyjątek i `pytest.raises` | `door.py`, `test_door.py`, `test_atm.py` |
| `$_REQUEST`, GET zmieniający stan, CSRF | Pojęcie: dlaczego adres GET działa jak kliknięcie? | `orders.action_get` |
| `ignored_exceptions` w `WebDriverWait` | Oczekiwanie po zdarzeniu | `pages.click_and_wait` |
| funkcja jako wartość, słownik funkcji, `lambda` | Pojęcie: słownik funkcji i `lambda` | `account.EVENTS` |
| kursor, `fetchone`, krotka jednoelementowa | PyMySQL – połączenie i zapytanie | `db.py` |
| transakcja, migawka, `autocommit` | Pojęcie: transakcja i `autocommit` | `db.connect` |
| zapytanie parametryzowane, SQL injection | Pojęcie: zapytanie parametryzowane | `db.py` (`%s`) |
| sesja, `PHPSESSID`, `Path`, `HttpOnly`, `session_regenerate_id` | Pojęcie: sesja i ciasteczko sesji | `test_session_cookies.py` |
| łańcuch fixture, zakres `session` | Pojęcie: łańcuch fixture | `tests/conftest.py` |

## Uwagi

- **`-m "not ui"`** – tu cudzysłów jest potrzebny (wyrażenie ze spacją). Kopiuj polecenie z bloku
  kodu, nie z tabeli.
- **Testy zmieniają dane w bazie** (zamówienia, licznik prób). Każdy test zaczyna od
  `install.php?reset=1`, więc po przebiegu baza jest w stanie po ostatnim teście – przed ręcznym
  klikaniem wejdź na `http://localhost/sklepto/install.php?reset=1`.
- **`SKIPPED: No connection to MySQL`** – MySQL w XAMPP nie jest uruchomiony albo ma inne
  ustawienia (`SKLEPTO_DB_*`). Testy UI bez bazy i tak nie zadziałają – aplikacja potrzebuje MySQL.
- **`XFAIL test_pair_reveals_missing_reset[defect]`** – zamierzone: model bankomatu z defektem,
  który wykrywa dopiero para przejść. Gdyby ten test **przeszedł**, `xfail_strict` zgłosi porażkę.
- **the-internet** jest stroną publiczną – bez internetu `test_dynamic_controls.py` nie przejdzie;
  inny adres: zmienna `INTERNET_URL`.
- **`-k` dopasowuje też znaczniki i id parametrów** – do wyboru jednego testu lepiej podać ścieżkę:
  `tests/test_door.py::test_invalid_transition`.
- **Przykłady z `examples/`** dopisują `src` do ścieżki importu same – działają z terminala
  (`python examples/…`) i z zielonej strzałki PyCharm.

Sprawdzone na: Python 3.13, Selenium 4.49.0, pytest 9.1.1, PyMySQL 1.2.3, Chrome 153,
SklepTO 1.0 (PHP 8.3 + MariaDB 10.11).

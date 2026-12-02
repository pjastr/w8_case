"""Account locking in SklepTO (logowanie.php, wyloguj.php, admin.php).

Model with a guard (slide "Blokada konta – model z dozorem"), here unfolded
into states: A0, A1, A2 – active with 0/1/2 failed attempts, Z – locked,
L – logged in. Events: P – correct password, B – wrong password,
W – log out, O – unlock by the administrator.
"""
from selenium.webdriver.common.by import By

from webtests.config import SKLEPTO_URL
from webtests.pages import click_and_wait, flash, logged_in_as

LOGIN, PASSWORD = "jan", "Haslo123"
WRONG_PASSWORD = "zle-haslo"


def log_in(driver, password: str, login: str = LOGIN) -> str:
    """Submits the login form and returns the flash message."""
    driver.get(f"{SKLEPTO_URL}/logowanie.php")
    driver.find_element(By.ID, "login").send_keys(login)
    driver.find_element(By.ID, "haslo").send_keys(password)
    click_and_wait(driver, driver.find_element(By.ID, "zaloguj"))
    return flash(driver)


def log_out(driver) -> str:
    driver.get(f"{SKLEPTO_URL}/wyloguj.php")   # the same as the "Wyloguj" link
    return flash(driver)


def account_row(driver, login: str = LOGIN) -> tuple[int, str, bool]:
    """Row in admin.php: (failed attempts, status, is there an "Odblokuj" button?)."""
    driver.get(f"{SKLEPTO_URL}/admin.php")
    row = driver.find_element(By.CSS_SELECTOR,
                              f"#uzytkownicy tr[data-login='{login}']")
    attempts = row.find_element(By.CSS_SELECTOR, "td.proby").text
    status = row.find_element(By.CSS_SELECTOR, "td.status").text
    button = row.find_elements(By.CSS_SELECTOR, "button.odblokuj")
    return int(attempts), status, len(button) == 1


def unlock(driver, login: str = LOGIN) -> str:
    driver.get(f"{SKLEPTO_URL}/admin.php")
    button = driver.find_element(By.CSS_SELECTOR,
                                 f"tr[data-login='{login}'] button.odblokuj")
    click_and_wait(driver, button)
    return flash(driver)


def account_state(driver, login: str = LOGIN) -> str:
    """Name of the model state: A0, A1, A2, Z (locked) or L (logged in).

    admin.php has no login (a training app) – opening it changes neither
    the session nor the account, so it is a safe way to READ the state.
    """
    attempts, status, _ = account_row(driver, login)
    if logged_in_as(driver) == f"Zalogowano: {login}":
        return "L"
    return "Z" if status == "LOCKED" else f"A{attempts}"


# events of the model: a dictionary  letter -> function(driver)
EVENTS = {
    "P": lambda driver: log_in(driver, PASSWORD),
    "B": lambda driver: log_in(driver, WRONG_PASSWORD),
    "W": log_out,
    "O": unlock,
}


def walk_path(driver, path: str) -> None:
    """Path "A0 B A1 P L": state, event, state, … – the state is checked after EVERY step."""
    steps = path.split()
    state = account_state(driver)
    assert state == steps[0], f"start: is {state}"
    for i in range(1, len(steps), 2):
        EVENTS[steps[i]](driver)
        state = account_state(driver)
        so_far = " ".join(steps[:i + 2])     # shows which step failed
        assert state == steps[i + 1], f"{so_far}: is {state}"

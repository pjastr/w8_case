"""Shared helpers for every SklepTO page: reset, click + wait, flash message."""
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from webtests.config import SKLEPTO_URL, TIMEOUT

FLASH = (By.ID, "flash")
LOGGED_IN = (By.ID, "zalogowany")          # header "Zalogowano: jan"


def reset_database(driver) -> None:
    """Initial state of the model: install.php?reset=1 restores the sample data."""
    driver.get(f"{SKLEPTO_URL}/install.php?reset=1")
    assert driver.find_element(By.ID, "install-status").text == "OK"


def click_and_wait(driver, element) -> None:
    """A click after which the browser loads a NEW page (form submit, PRG)."""
    element.click()
    # while the page reloads Chrome sometimes raises a general
    # WebDriverException instead of "stale element" – we ignore it
    wait = WebDriverWait(driver, TIMEOUT,
                         ignored_exceptions=[WebDriverException])
    wait.until(EC.staleness_of(element))


def flash(driver) -> str:
    """Text of the #flash message, or "" when there is none."""
    elements = driver.find_elements(*FLASH)
    return elements[0].text if elements else ""


def logged_in_as(driver) -> str:
    """Header text, e.g. "Zalogowano: jan", or "" for a guest."""
    elements = driver.find_elements(*LOGGED_IN)
    return elements[0].text if elements else ""

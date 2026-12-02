"""Order life cycle in SklepTO (zamowienia.php, akcja.php).

The model (specification from przejscia.php) is kept here as data;
the helpers trigger events through the UI or directly through the URL.
"""
import re

from selenium.webdriver.common.by import By

from webtests.config import SKLEPTO_URL
from webtests.pages import click_and_wait, flash

STATES = ["NEW", "PAID", "SHIPPED", "DELIVERED", "CANCELLED"]
ACTIONS = ["oplac", "wyslij", "dostarcz", "anuluj"]
# model (specification): (state, action) -> target state
TRANSITIONS = {
    ("NEW", "oplac"): "PAID",
    ("NEW", "anuluj"): "CANCELLED",
    ("PAID", "wyslij"): "SHIPPED",
    ("PAID", "anuluj"): "CANCELLED",
    ("SHIPPED", "dostarcz"): "DELIVERED",
}
# jan's orders after a database reset: state -> order number
ORDER_IN_STATE = {"NEW": 1, "PAID": 2, "SHIPPED": 3, "DELIVERED": 4,
                  "CANCELLED": 5}
# names shown to the user (td.status, flash messages)
NAMES = {"NEW": "Nowe", "PAID": "Opłacone", "SHIPPED": "Wysłane",
         "DELIVERED": "Dostarczone", "CANCELLED": "Anulowane"}


def order_row(driver, order_id: int):
    driver.get(f"{SKLEPTO_URL}/zamowienia.php")
    return driver.find_element(By.ID, f"zam-{order_id}")


def status(driver, order_id: int) -> str:
    """State code from the data-status attribute, e.g. "SHIPPED"."""
    return order_row(driver, order_id).get_attribute("data-status")


def buttons(driver, order_id: int) -> set[str]:
    """Set of actions whose buttons are visible in the row."""
    elements = order_row(driver, order_id).find_elements(
        By.CSS_SELECTOR, "td.akcje button")
    return {e.get_attribute("value") for e in elements}


def click_action(driver, order_id: int, action: str) -> str:
    """Event through the UI: a click on the button in the order row."""
    button = order_row(driver, order_id).find_element(
        By.CSS_SELECTOR, f"button.akcja-{action}")
    click_and_wait(driver, button)
    return flash(driver)


def action_get(driver, order_id: int, action: str) -> str:
    """Event triggered directly by the URL – bypassing the UI."""
    driver.get(f"{SKLEPTO_URL}/akcja.php?id={order_id}&akcja={action}")
    return flash(driver)


def new_order(driver, amount: str) -> int:
    """Creates an order in the NEW state and returns its number."""
    driver.get(f"{SKLEPTO_URL}/zamowienia.php")
    field = driver.find_element(By.ID, "kwota")
    field.clear()
    field.send_keys(amount)
    click_and_wait(driver, driver.find_element(By.ID, "nowe-zamowienie"))
    # message: "Utworzono zamówienie #7."
    return int(re.search(r"#(\d+)", flash(driver)).group(1))

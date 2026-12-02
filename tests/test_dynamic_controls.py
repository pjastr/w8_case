"""Slides "Dynamiczne kontrolki" – the-internet /dynamic_controls as a state machine.

States: Disabled –Enable→ Enabling –after 3 s→ Enabled –Disable→ Disabling –after 3 s→ Disabled.
"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from webtests.config import INTERNET_URL, TIMEOUT

pytestmark = pytest.mark.ui

FIELD = (By.CSS_SELECTOR, "#input-example input")
BUTTON = (By.CSS_SELECTOR, "#input-example button")
MESSAGE = (By.ID, "message")


def test_field_disabled_enabled_disabled(driver):
    driver.get(f"{INTERNET_URL}/dynamic_controls")
    wait = WebDriverWait(driver, TIMEOUT)
    field = driver.find_element(*FIELD)
    button = driver.find_element(*BUTTON)
    assert not field.is_enabled()                 # state: Disabled
    button.click()                                # event: Enable
    assert not button.is_enabled()                # state: Enabling
    wait.until(EC.text_to_be_present_in_element(MESSAGE, "It's enabled!"))
    assert field.is_enabled() and button.text == "Disable"
    field.send_keys("Selenium")                   # state: Enabled
    button.click()                                # event: Disable
    wait.until(EC.text_to_be_present_in_element(MESSAGE, "It's disabled!"))
    assert not field.is_enabled() and button.text == "Enable"
    assert field.get_attribute("value") == "Selenium"


def test_click_while_enabling_changes_nothing(driver):
    """Invalid transition: the button is disabled in the transient state."""
    driver.get(f"{INTERNET_URL}/dynamic_controls")
    button = driver.find_element(*BUTTON)
    button.click()                                # Enable -> Enabling
    assert not button.is_enabled()
    button.click()                                # a click on a disabled button
    WebDriverWait(driver, TIMEOUT).until(
        EC.text_to_be_present_in_element(MESSAGE, "It's enabled!"))
    assert driver.find_element(*FIELD).is_enabled()   # still only ONE change


def test_checkbox_remove_and_add(driver):
    driver.get(f"{INTERNET_URL}/dynamic_controls")
    wait = WebDriverWait(driver, TIMEOUT)
    checkbox = (By.CSS_SELECTOR, "#checkbox-example input")
    button = driver.find_element(By.CSS_SELECTOR, "#checkbox-example button")
    button.click()                                # Remove
    wait.until(EC.invisibility_of_element_located(checkbox))
    assert button.text == "Add"
    button.click()                                # Add
    wait.until(EC.visibility_of_element_located(checkbox))
    assert button.text == "Remove"

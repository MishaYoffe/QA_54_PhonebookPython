from datetime import datetime
import re
from pathlib import Path

import allure
import pytest
import logging
from selenium import webdriver
#from selenium.webdriver.chrome import options
from selenium.webdriver.support.event_firing_webdriver import EventFiringWebDriver

from pages.add_contact_page import ContactPage
from pages.contacts_page import ContactsPage
from pages.login_page import LoginPage
#from tests.test_edit_contact import create_contact
#from tests.test_login import VALID_EMAIL, VALID_PASSWORD
from utils.test_data import VALID_EMAIL, VALID_PASSWORD
from utils.logger_config import configure_logger
from utils.selenium_listener import EventSeleniumListener

configure_logger()
logger = logging.getLogger(__name__)
SCREENSHOTS_DIR = Path(__file__).parent / "screenshots"

def pytest_addoption(parser):

    parser.addoption(

    "--browser",

    action="store",

    default="chrome",

    choices=["chrome", "firefox"],

    help="browser to run tests on Chrome or Firefox"

    )

    parser.addoption(

    "--headless",

    action="store_true",

    help="run browser in headless mode"

    )



#@pytest.fixture
# def driver(request, item=None, report=None):
#     browser_name = request.config.getoption("--browser").lower()
#
#     headless = request.config.getoption("--headless")
#
#     logger.info("Start browser")
#
#     if browser_name == "chrome":
#
#         options = webdriver.ChromeOptions()
#
#         if headless:
#             options.add_argument("--headless=new")
#
#         driver = webdriver.Chrome(options=options)
#
#     elif browser_name == "firefox":
#
#         options = webdriver.FirefoxOptions()
#
#         if headless:
#             options.add_argument("--headless")
#
#         driver = webdriver.Firefox(options=options)
#
#     else:
#
#         raise Exception(f"Browser_name:{browser_name}")
#
#
#
#     driver = webdriver.Chrome()
#     driver.implicitly_wait(10)
#     driver.maximize_window()
#
#     driver.get("https://telranedu.pages.dev")
#
#     yield EventFiringWebDriver(driver, EventSeleniumListener())
#     logger.info("End browser")
#
#     driver.quit()
#     #setattr(item,"report"+report.when,report)



@pytest.fixture
def driver(request):
    browser_name = request.config.getoption("--browser").lower()
    headless = request.config.getoption("--headless")
    logger.info("Start browser")

    if browser_name == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")
        drv = webdriver.Chrome(options=options)
    elif browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        drv = webdriver.Firefox(options=options)
    else:
        raise Exception(f"Browser_name: {browser_name}")

    drv.implicitly_wait(10)
    drv.maximize_window()
    drv.get("https://telranedu.pages.dev")

    yield EventFiringWebDriver(drv, EventSeleniumListener())

    logger.info("End browser")
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "report_" + rep.when, rep)





@pytest.fixture(autouse=True)
def save_screenshot(request, driver):
    yield

    setup_report = getattr(request.node, "report_setup", None)

    call_report = getattr(request.node, "report_call", None)

    failed = (setup_report and setup_report.failed) or (call_report and call_report.failed)

    if not failed:
        return

    SCREENSHOTS_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    safe_test_name = re.sub(r'[<>:"/\\|?*]', "_", request.node.name)

    filename = f"{safe_test_name}_{timestamp}.png"

    screenshot_path = SCREENSHOTS_DIR / filename

    logger.error("Test failed: %s", request.node.nodeid)

    if driver.save_screenshot(str(screenshot_path)):
        logger.info("Screenshot saved: %s", screenshot_path)
        allure.attach.file(
            str(screenshot_path),
            name="screenshot",
            attachment_type=allure.attachment_type.PNG
        )



@pytest.fixture
def authenticated(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.fill_email_field(VALID_EMAIL)
    login_page.fill_password_field(VALID_PASSWORD)
    login_page.click_on_login_button()

    return driver


@pytest.fixture
def ensure_min_contacts(authenticated):
    contacts_page = ContactsPage(authenticated)

    contact_page = ContactPage(authenticated)

    contacts_page.open_contacts_list()


    while contacts_page.get_contact_cards_number() < 1:
        contact_page.create_contact_steps(create_contact())

        contacts_page.open_contacts_list()

    count = contacts_page.get_contact_cards_number()

    if count < 1:
        logger.warning(f"Contact list has {count} contacts (<1), creating new contact")

    return authenticated










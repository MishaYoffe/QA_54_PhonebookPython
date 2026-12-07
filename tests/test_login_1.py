import allure

from pages.login_page import LoginPage
from pages.registration_page import RegistrationPage
from utils.test_data import VALID_EMAIL, VALID_PASSWORD

#VALID_EMAIL = "manuel@gmail.com"
#VALID_PASSWORD = "Manuel12345$"
INVALID_EMAIL = "manuelgmail.com"
INVALID_PASSWORD = "Manuel12345"


@allure.title("LOGIN TEST")

@allure.description("User with valid data login SUCCESS")

@allure.feature("LOGIN")

@allure.story("LOGIN STORY")

def test_valid_login_success(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.fill_email_field(VALID_EMAIL)
    login_page.fill_password_field(VALID_PASSWORD)
    login_page.click_on_login_button()
    assert login_page.is_sign_out_displayed()

def test_with_wrong_email(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.fill_email_field(INVALID_EMAIL)
    login_page.fill_password_field(VALID_PASSWORD)
    login_page.click_on_login_button()
    assert login_page.get_alert_text() == "Wrong email or password"
    login_page.accept_alert()

def test_with_valid_email_and_invalid_password(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.fill_email_field(VALID_EMAIL)
    login_page.fill_password_field(INVALID_PASSWORD)
    login_page.click_on_login_button()
    assert login_page.get_alert_text() == "Wrong email or password"
    login_page.accept_alert()


def test_login_unregistered_user(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.fill_email_field("manuel987@gmail.com")
    login_page.fill_password_field(VALID_PASSWORD)
    login_page.click_on_login_button()
    assert "Wrong email or password" in login_page.get_alert_text()

    login_page.accept_alert()


def test_registration_with_invalid_password(driver):
    registration_page = RegistrationPage(driver)

    registration_page.open_registration_page()

    registration_page.fill_email_field(VALID_EMAIL)

    registration_page.fill_password_field(INVALID_PASSWORD)

    registration_page.click_on_registration_button()

    assert "Wrong email or password format" in registration_page.get_alert_text()

    registration_page.accept_alert()
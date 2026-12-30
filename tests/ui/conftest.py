"""SauceDemo page fixtures and shared BDD steps."""
import pytest
from pytest_bdd import given, parsers, when

from tests.ui.pages.cart_page import CartPage
from tests.ui.pages.checkout_page import CheckoutPage
from tests.ui.pages.inventory_page import InventoryPage
from tests.ui.pages.login_page import LoginPage


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page)

@pytest.fixture
def inventory_page(page) -> InventoryPage:
    return InventoryPage(page)

@pytest.fixture
def cart_page(page) -> CartPage:
    return CartPage(page)

@pytest.fixture
def checkout_page(page) -> CheckoutPage:
    return CheckoutPage(page)


# SHARED LOGIN STEPS
@given(parsers.parse('the user is logged in to SauceDemo using test case "{test_case_id}"'))
def login_to_saucedemo(login_page: LoginPage, settings, test_case_id):
    login_page.login_using_test_case(settings["base_url"], test_case_id)


# SHARED SHOPPING CART STEPS
@when("the user opens the shopping cart")
def open_shopping_cart(inventory_page: InventoryPage):
    inventory_page.open_cart()

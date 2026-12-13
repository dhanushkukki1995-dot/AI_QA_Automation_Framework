from playwright.sync_api import Page, expect

from core.exceptions.exception_handler import ExceptionHandler
from core.logging.logger_utils import LoggerUtils


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self._execution_depth = 0

        self.logger = LoggerUtils.get_logger(self.__class__.__name__)

    # ==========================================
    # COMMON ACTION EXECUTION
    # ==========================================

    def _execute(self, action_name, operation):
        self.logger.info(action_name)

        # Nested operations are handled by the outermost guard.
        if self._execution_depth:
            return operation()

        self._execution_depth += 1
        try:
            with ExceptionHandler.guard(
                operation=action_name,
                module=self.__class__.__name__,
            ):
                return operation()
        finally:
            self._execution_depth -= 1

    # ==========================================
    # NAVIGATION METHODS
    # ==========================================

    def open_url(self, url):
        return self._execute("Opening application URL", lambda: self.page.goto(url))

    def refresh_page(self):
        return self._execute("Refreshing page", lambda: self.page.reload())

    def go_back(self):
        return self._execute("Navigating to previous page", lambda: self.page.go_back())

    def go_forward(self):
        return self._execute("Navigating to next page", lambda: self.page.go_forward())

    def get_current_url(self):
        return self._execute("Retrieving current URL", lambda: self.page.url)

    def get_page_title(self):
        return self._execute("Retrieving page title", lambda: self.page.title())

    # ==========================================
    # LOCATOR MANAGEMENT
    # ==========================================

    def get_element(self, locator):
        return self._execute("Creating element locator", lambda: self.page.locator(locator))

    # ==========================================
    # MOUSE ACTIONS
    # ==========================================

    def click(self, locator, element_name="Element"):
        return self._execute(f"Clicking {element_name}", lambda: self.get_element(locator).click())

    def double_click(self, locator, element_name="Element"):

        return self._execute(f"Double-clicking {element_name}", lambda: self.get_element(locator).dblclick())

    def right_click(self, locator, element_name="Element"):

        return self._execute(f"Right-clicking {element_name}", lambda: self.get_element(locator).click(button="right"))

    def hover(self, locator, element_name="Element"):
        return self._execute(f"Hovering over {element_name}", lambda: self.get_element(locator).hover())

    # ==========================================
    # TEXT OPERATIONS
    # ==========================================

    def enter_text(self, locator, value, element_name="Element"):

        return self._execute(f"Entering text into {element_name}", lambda: self.get_element(locator).fill(value))

    def clear_text(self, locator, element_name="Element"):

        return self._execute(f"Clearing text from {element_name}", lambda: self.get_element(locator).clear())

    def get_text(self, locator, element_name="Element"):

        return self._execute(f"Retrieving text from {element_name}", lambda: self.get_element(locator).inner_text())

    def get_input_value(self, locator, element_name="Element"):

        return self._execute(
            f"Retrieving input value from {element_name}", lambda: self.get_element(locator).input_value()
        )

    def get_attribute(self, locator, attribute, element_name="Element"):

        return self._execute(
            f"Retrieving attribute from {element_name}", lambda: self.get_element(locator).get_attribute(attribute)
        )

    # ==========================================
    # DROPDOWN OPERATIONS
    # ==========================================

    def select_by_value(self, locator, value, element_name="Dropdown"):

        return self._execute(
            f"Selecting option by value in {element_name}", lambda: self.get_element(locator).select_option(value=value)
        )

    def select_by_label(self, locator, label, element_name="Dropdown"):

        return self._execute(
            f"Selecting option by label in {element_name}", lambda: self.get_element(locator).select_option(label=label)
        )

    def select_by_index(self, locator, index, element_name="Dropdown"):

        return self._execute(
            f"Selecting option by index in {element_name}", lambda: self.get_element(locator).select_option(index=index)
        )

    # ==========================================
    # CHECKBOX OPERATIONS
    # ==========================================

    def check(self, locator, element_name="Checkbox"):

        return self._execute(f"Checking {element_name}", lambda: self.get_element(locator).check())

    def uncheck(self, locator, element_name="Checkbox"):

        return self._execute(f"Unchecking {element_name}", lambda: self.get_element(locator).uncheck())

    def is_checked(self, locator, element_name="Checkbox"):

        return self._execute(
            f"Checking selection state of {element_name}", lambda: self.get_element(locator).is_checked()
        )

    # ==========================================
    # ELEMENT STATE VALIDATION
    # ==========================================

    def is_visible(self, locator, element_name="Element"):

        return self._execute(f"Checking visibility of {element_name}", lambda: self.get_element(locator).is_visible())

    def is_hidden(self, locator, element_name="Element"):

        return self._execute(f"Checking hidden state of {element_name}", lambda: self.get_element(locator).is_hidden())

    def is_enabled(self, locator, element_name="Element"):

        return self._execute(
            f"Checking enabled state of {element_name}", lambda: self.get_element(locator).is_enabled()
        )

    def is_disabled(self, locator, element_name="Element"):

        return self._execute(
            f"Checking disabled state of {element_name}", lambda: self.get_element(locator).is_disabled()
        )

    def get_element_count(self, locator):
        return self._execute("Retrieving element count", lambda: self.get_element(locator).count())

    # ==========================================
    # WAIT OPERATIONS
    # ==========================================

    def wait_for_element(self, locator, state="visible", timeout=None, element_name="Element"):

        return self._execute(
            f"Waiting for {element_name} to be {state}",
            lambda: self.get_element(locator).wait_for(state=state, timeout=timeout),
        )

    def wait_for_url(self, url, timeout=None):
        return self._execute("Waiting for expected URL", lambda: self.page.wait_for_url(url, timeout=timeout))

    def wait_for_page_load(self, state="load", timeout=None):

        return self._execute(
            f"Waiting for page load state: {state}", lambda: self.page.wait_for_load_state(state=state, timeout=timeout)
        )

    # ==========================================
    # KEYBOARD OPERATIONS
    # ==========================================

    def press_key(self, locator, key, element_name="Element"):

        return self._execute(
            f"Performing keyboard action on {element_name}", lambda: self.get_element(locator).press(key)
        )

    # ==========================================
    # SCROLL OPERATIONS
    # ==========================================

    def scroll_to_element(self, locator, element_name="Element"):

        return self._execute(
            f"Scrolling to {element_name}", lambda: self.get_element(locator).scroll_into_view_if_needed()
        )

    # ==========================================
    # FILE UPLOAD
    # ==========================================

    def upload_file(self, locator, file_path, element_name="File input"):

        return self._execute(
            f"Uploading file using {element_name}", lambda: self.get_element(locator).set_input_files(file_path)
        )

    # ==========================================
    # ASSERTION METHODS
    # ==========================================

    def assert_visible(self, locator, element_name="Element", timeout=None):

        return self._execute(
            f"Validating visibility of {element_name}",
            lambda: expect(self.get_element(locator)).to_be_visible(timeout=timeout),
        )

    def assert_hidden(self, locator, element_name="Element", timeout=None):

        return self._execute(
            f"Validating hidden state of {element_name}",
            lambda: expect(self.get_element(locator)).to_be_hidden(timeout=timeout),
        )

    def assert_text(self, locator, expected_text, element_name="Element", timeout=None):

        return self._execute(
            f"Validating text of {element_name}",
            lambda: expect(self.get_element(locator)).to_have_text(expected_text, timeout=timeout),
        )

    def assert_url(self, expected_url, timeout=None):
        return self._execute(
            "Validating current page URL", lambda: expect(self.page).to_have_url(expected_url, timeout=timeout)
        )

    def assert_title(self, expected_title, timeout=None):
        return self._execute(
            "Validating page title", lambda: expect(self.page).to_have_title(expected_title, timeout=timeout)
        )

    def assert_enabled(self, locator, element_name="Element", timeout=None):

        return self._execute(
            f"Validating enabled state of {element_name}",
            lambda: expect(self.get_element(locator)).to_be_enabled(timeout=timeout),
        )

    def assert_checked(self, locator, element_name="Checkbox", timeout=None):

        return self._execute(
            f"Validating selection of {element_name}",
            lambda: expect(self.get_element(locator)).to_be_checked(timeout=timeout),
        )

    # ==========================================
    # ADVANCED MOUSE OPERATIONS
    # ==========================================

    def drag_and_drop(self, source_locator, target_locator, element_name="Element"):

        return self._execute(
            f"Dragging and dropping {element_name}",
            lambda: self.get_element(source_locator).drag_to(self.get_element(target_locator)),
        )

    # ==========================================
    # ALERT MANAGEMENT
    # ==========================================

    def handle_dialog(self, trigger_action, accept=True, prompt_text=None):

        def operation():
            dialog_details = {}

            def dialog_handler(dialog):
                dialog_details["type"] = dialog.type
                dialog_details["message"] = dialog.message

                if accept:
                    if prompt_text is not None:
                        dialog.accept(prompt_text)
                    else:
                        dialog.accept()

                else:
                    dialog.dismiss()

            self.page.once("dialog", dialog_handler)

            try:
                trigger_action()

            finally:
                self.page.remove_listener("dialog", dialog_handler)

            if not dialog_details:
                raise AssertionError("Expected browser dialog did not appear")

            return dialog_details

        return self._execute("Handling browser dialog", operation)

    # ==========================================
    # IFRAME MANAGEMENT
    # ==========================================

    def get_frame(self, frame_locator):
        return self._execute("Locating iframe", lambda: self.page.frame_locator(frame_locator))

    def get_frame_element(self, frame_locator, element_locator):

        return self._execute(
            "Creating iframe element locator", lambda: self.get_frame(frame_locator).locator(element_locator)
        )

    def click_inside_frame(self, frame_locator, element_locator, element_name="Frame element"):

        return self._execute(
            f"Clicking {element_name} inside iframe",
            lambda: self.get_frame_element(frame_locator, element_locator).click(),
        )

    def enter_text_inside_frame(self, frame_locator, element_locator, value, element_name="Frame element"):

        return self._execute(
            f"Entering text into {element_name} inside iframe",
            lambda: self.get_frame_element(frame_locator, element_locator).fill(value),
        )

    # ==========================================
    # MULTIPLE TAB MANAGEMENT
    # ==========================================

    def open_new_tab(self):
        return self._execute("Opening new browser tab", lambda: self.page.context.new_page())

    def get_all_tabs(self):
        return self._execute("Retrieving browser tabs", lambda: self.page.context.pages)

    def get_tab_count(self):
        return self._execute("Retrieving browser tab count", lambda: len(self.get_all_tabs()))

    def switch_to_tab(self, index):
        def operation():
            tabs = self.get_all_tabs()

            if index < 0 or index >= len(tabs):
                raise IndexError(f"Invalid browser tab index: {index}")

            target_page = tabs[index]

            target_page.bring_to_front()

            self.page = target_page

            return target_page

        return self._execute(f"Switching to browser tab {index}", operation)

    def click_and_get_new_tab(self, locator, element_name="Element"):

        def operation():
            with self.page.expect_popup() as popup:
                self.get_element(locator).click()

            new_page = popup.value

            return new_page

        return self._execute(f"Opening popup using {element_name}", operation)

    def close_current_tab(self):
        return self._execute("Closing current browser tab", lambda: self.page.close())

    # ==========================================
    # FILE DOWNLOAD MANAGEMENT
    # ==========================================

    def download_file(self, locator, destination_path, element_name="Download button"):

        from pathlib import Path

        def operation():
            destination = Path(destination_path)

            destination.parent.mkdir(parents=True, exist_ok=True)

            with self.page.expect_download() as event:
                self.get_element(locator).click()

            download = event.value

            download.save_as(str(destination))

            return destination

        return self._execute(f"Downloading file using {element_name}", operation)

    # ==========================================
    # WEB TABLE OPERATIONS
    # ==========================================

    def get_table_row_count(self, table_locator):
        return self._execute(
            "Retrieving table row count", lambda: self.get_element(table_locator).locator("tbody tr").count()
        )

    def get_table_column_count(self, table_locator):
        return self._execute(
            "Retrieving table column count",
            lambda: self.get_element(table_locator).locator("tbody tr").first.locator("td").count(),
        )

    def get_table_cell_text(self, table_locator, row_index, column_index):

        return self._execute(
            "Retrieving table cell text",
            lambda: (
                self.get_element(table_locator)
                .locator("tbody tr")
                .nth(row_index)
                .locator("td")
                .nth(column_index)
                .inner_text()
            ),
        )

    def get_table_data(self, table_locator):
        def operation():
            table_data = []

            rows = self.get_element(table_locator).locator("tbody tr")

            for row_index in range(rows.count()):
                cells = rows.nth(row_index).locator("td")

                table_data.append(cells.all_inner_texts())

            return table_data

        return self._execute("Retrieving table data", operation)

    # ==========================================
    # JAVASCRIPT EXECUTION
    # ==========================================

    def execute_javascript(self, script, argument=None):

        return self._execute("Executing JavaScript", lambda: self.page.evaluate(script, argument))

    # ==========================================
    # BROWSER STORAGE
    # ==========================================

    def get_local_storage(self, key):
        return self._execute(
            "Retrieving local storage value", lambda: self.page.evaluate("(key) => localStorage.getItem(key)", key)
        )

    def get_session_storage(self, key):
        return self._execute(
            "Retrieving session storage value", lambda: self.page.evaluate("(key) => sessionStorage.getItem(key)", key)
        )

    def clear_local_storage(self):
        return self._execute("Clearing local storage", lambda: self.page.evaluate("() => localStorage.clear()"))

    def clear_session_storage(self):
        return self._execute("Clearing session storage", lambda: self.page.evaluate("() => sessionStorage.clear()"))

    def clear_cookies(self):
        return self._execute("Clearing browser cookies", lambda: self.page.context.clear_cookies())

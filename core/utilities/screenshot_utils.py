import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4


class ScreenshotUtils:
    @staticmethod
    def capture_screenshot(page, test_name, settings):
        # Check whether screenshot capture is enabled
        if not settings.get("screenshot_on_failure", False):
            return None

        # Check whether the browser page is available
        if page is None or page.is_closed():
            return None

        # Generate a unique timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        # Remove unsupported filename characters
        safe_test_name = re.sub(r"[^a-zA-Z0-9_-]", "_", test_name)[:100]

        # Organize screenshots by domain,
        # application and environment
        screenshot_folder = (
            Path(settings["screenshot_dir"]) / settings["domain"] / settings["application"] / settings["environment"]
        )

        # Create directories if they do not exist
        screenshot_folder.mkdir(parents=True, exist_ok=True)

        # Generate screenshot filename
        unique_id = uuid4().hex[:8]

        screenshot_path = screenshot_folder / (f"{safe_test_name}_{timestamp}_{unique_id}.png")

        # Capture the screenshot
        page.screenshot(
            path=str(screenshot_path),
            full_page=settings["screenshot_full_page"],
            timeout=settings["screenshot_timeout"],
        )

        return screenshot_path

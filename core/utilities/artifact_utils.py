import shutil
from pathlib import Path

from config.settings.framework_config import (
    LOG_DIR,
    PROJECT_ROOT,
    SCREENSHOT_DIR,
    VIDEO_DIR,
)


class ArtifactUtils:
    @staticmethod
    def clear_directory(directory):
        directory = Path(directory)

        allowed_directories = {
            SCREENSHOT_DIR.resolve(),
            VIDEO_DIR.resolve(),
            LOG_DIR.resolve(),
        }

        resolved_directory = directory.resolve()

        if (
            resolved_directory not in allowed_directories
            or resolved_directory.parent != PROJECT_ROOT.resolve()
            or directory.is_symlink()
            or directory.is_junction()
        ):
            raise ValueError(f"Unsafe artifact directory: {directory}")

        directory.mkdir(parents=True, exist_ok=True)

        for item in directory.iterdir():
            if item.is_symlink():
                item.unlink()

            elif item.is_junction():
                item.rmdir()

            elif item.is_dir():
                shutil.rmtree(item)

            else:
                item.unlink()

    @staticmethod
    def clear_execution_artifacts():
        ArtifactUtils.clear_directory(SCREENSHOT_DIR)

        ArtifactUtils.clear_directory(VIDEO_DIR)

        ArtifactUtils.clear_directory(LOG_DIR)

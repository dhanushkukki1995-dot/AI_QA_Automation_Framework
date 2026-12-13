import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4


class VideoUtils:
    @staticmethod
    def get_video_options(settings):
        if settings["video_mode"] == "off":
            return {}

        video_folder = (
            Path(settings["video_dir"]) / settings["domain"] / settings["application"] / settings["environment"]
        )

        video_folder.mkdir(parents=True, exist_ok=True)

        return {
            "record_video_dir": str(video_folder),
            "record_video_size": {
                "width": settings["video_width"],
                "height": settings["video_height"],
            },
        }

    @staticmethod
    def process_video(video, test_name, settings, failed):
        if video is None:
            return None

        video_mode = settings["video_mode"]

        if video_mode == "off":
            return None

        # Delete successful test recordings
        # when using retain-on-failure mode
        if video_mode == "retain-on-failure" and not failed:
            video.delete()
            return None

        original_path = Path(video.path())

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        safe_test_name = re.sub(r"[^a-zA-Z0-9_-]", "_", test_name)[:100]

        unique_id = uuid4().hex[:8]

        final_path = original_path.parent / (f"{safe_test_name}_{timestamp}_{unique_id}.webm")

        # Rename the generated recording
        original_path.rename(final_path)

        return final_path

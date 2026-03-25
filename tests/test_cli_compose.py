import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from video_prompt_system import main


class VideoPromptCliComposeTests(unittest.TestCase):
    def test_compose_interactively_outputs_prompt_text(self) -> None:
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()
        answers = [
            "a silver-haired woman",
            "walking",
            "through a neon alley at night",
            "close-up",
            "",
            "cinematic",
            "warm light",
            "",
        ]

        with (
            patch("builtins.input", side_effect=answers),
            redirect_stdout(stdout_buffer),
            redirect_stderr(stderr_buffer),
        ):
            exit_code = main(["compose", "--engine", "runway"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout_buffer.getvalue(),
            "Close-up of a silver-haired woman walking through a neon alley at night. Cinematic. Warm light.\n",
        )
        self.assertIn("Compose prompt for engine: runway", stderr_buffer.getvalue())

    def test_compose_pippit_can_emit_json(self) -> None:
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()
        answers = [
            "a skincare serum bottle",
            "rotating",
            "on a glass pedestal at dawn",
            "close-up",
            "",
            "",
            "sunlit",
            "",
            "Gen Z skincare shoppers",
            "new launch, 20% off",
            "female creator",
            "upbeat female voice",
            "Indonesian",
            "https://example.com/product",
        ]

        with (
            patch("builtins.input", side_effect=answers),
            redirect_stdout(stdout_buffer),
            redirect_stderr(stderr_buffer),
        ):
            exit_code = main(["compose", "--engine", "pippit", "--format", "json"])

        payload = json.loads(stdout_buffer.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            payload["prompt"],
            "Close-up of a skincare serum bottle rotating on a glass pedestal at dawn. Sunlit.",
        )
        self.assertEqual(payload["params"]["target_audience"], "Gen Z skincare shoppers")
        self.assertEqual(payload["params"]["promo_details"], "new launch, 20% off")
        self.assertEqual(payload["params"]["source_urls"], ["https://example.com/product"])
        self.assertEqual(payload["audit"]["status"], "needs_revision")


if __name__ == "__main__":
    unittest.main()

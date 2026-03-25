import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from video_prompt_system import main


class VideoPromptCliOutputTests(unittest.TestCase):
    def test_optimize_defaults_to_plain_prompt_output(self) -> None:
        buffer = io.StringIO()

        with redirect_stdout(buffer):
            exit_code = main(
                [
                    "optimize",
                    "--engine",
                    "runway",
                    "--prompt",
                    "A close-up of a woman smiling before sunrise.",
                ]
            )

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            buffer.getvalue(),
            "Close-up of a woman smiling before sunrise.\n",
        )

    def test_optimize_can_still_emit_json(self) -> None:
        buffer = io.StringIO()

        with redirect_stdout(buffer):
            exit_code = main(
                [
                    "optimize",
                    "--engine",
                    "veo",
                    "--prompt",
                    "A wide shot of a lone courier running through a rain-soaked market at dusk, no crowds, seed 42.",
                    "--format",
                    "json",
                ]
            )

        payload = json.loads(buffer.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            payload["optimized_prompt"],
            "Wide shot of a lone courier running through a rain-soaked market at dusk. Rain.",
        )
        self.assertEqual(payload["params"]["seed"], 42)
        self.assertIn("negative_prompt", payload["params"])

    def test_optimize_can_write_prompt_to_output_file(self) -> None:
        buffer = io.StringIO()
        output_path = Path(__file__).resolve().parent / "test-output-prompt.txt"

        try:
            with redirect_stdout(buffer):
                exit_code = main(
                    [
                        "optimize",
                        "--engine",
                        "runway",
                        "--prompt",
                        "A close-up of a woman smiling before sunrise.",
                        "--output",
                        str(output_path),
                    ]
                )

            self.assertEqual(exit_code, 0)
            self.assertEqual(buffer.getvalue(), "")
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                "Close-up of a woman smiling before sunrise.\n",
            )
        finally:
            output_path.unlink(missing_ok=True)

    def test_flow_can_write_json_to_output_file(self) -> None:
        buffer = io.StringIO()
        output_path = Path(__file__).resolve().parent / "test-output-flow.json"

        try:
            with redirect_stdout(buffer):
                exit_code = main(
                    [
                        "flow",
                        "--engine",
                        "runway",
                        "--output",
                        str(output_path),
                    ]
                )

            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 0)
            self.assertEqual(buffer.getvalue(), "")
            self.assertEqual(payload["engine"], "runway")
            self.assertIn("actors", payload)
            self.assertIn("stages", payload)
        finally:
            output_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()

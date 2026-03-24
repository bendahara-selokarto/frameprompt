import unittest
from pathlib import Path

from video_prompt_system import VideoPromptSystem


class VideoPromptSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        root = Path(__file__).resolve().parents[1]
        cls.system = VideoPromptSystem(
            root / "video-prompt-auditor-optimizer-ruleset.yaml"
        )

    def test_audit_extracts_params_and_penalties_for_runway(self) -> None:
        prompt = (
            "Please generate a close-up of a silver-haired woman walking through a neon "
            "alley at night for 8 seconds in 16:9 without text."
        )
        result = self.system.audit(prompt, "runway")

        self.assertEqual(result["engine"], "runway")
        self.assertEqual(result["param_candidates"]["duration_seconds"], 8)
        self.assertEqual(result["param_candidates"]["aspect_ratio"], "16:9")

        penalty_rules = {item["rule"] for item in result["penalties"]}
        self.assertIn("runway_conversational", penalty_rules)
        self.assertIn("unsupported_negative_phrasing", penalty_rules)

    def test_optimize_runway_strips_request_style_and_params(self) -> None:
        prompt = (
            "Please generate a close-up of a silver-haired woman walking through a neon "
            "alley at night for 8 seconds in 16:9 without text."
        )
        result = self.system.optimize(prompt, "runway")

        self.assertNotIn("Please", result["optimized_prompt"])
        self.assertNotIn("16:9", result["optimized_prompt"])
        self.assertEqual(result["params"]["duration_seconds"], 8)
        self.assertEqual(result["params"]["aspect_ratio"], "16:9")
        self.assertIn("remove_politeness", result["applied_rules"])
        self.assertIn("externalize_params", result["applied_rules"])

    def test_optimize_veo_moves_negative_constraints_to_params(self) -> None:
        prompt = (
            "A wide shot of a lone courier running through a rain-soaked market at dusk, "
            "no crowds, seed 42."
        )
        result = self.system.optimize(prompt, "veo")

        self.assertEqual(result["engine"], "google_veo")
        self.assertEqual(result["params"]["seed"], 42)
        self.assertIn("negative_prompt", result["params"])
        self.assertIn("crowds", " ".join(result["params"]["negative_prompt"]))

    def test_firefly_subject_overload_penalty(self) -> None:
        prompt = (
            "Wide shot of a boy, a girl, a dog, a robot, and an astronaut dancing in a "
            "park at sunset, cinematic, warm light."
        )
        result = self.system.audit(prompt, "firefly")

        penalty_rules = {item["rule"] for item in result["penalties"]}
        self.assertIn("firefly_subject_overload", penalty_rules)


if __name__ == "__main__":
    unittest.main()

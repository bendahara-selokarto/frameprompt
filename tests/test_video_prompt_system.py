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

    def test_audit_pippit_plain_prompt_has_no_false_parameter_leakage(self) -> None:
        result = self.system.audit(
            "A skincare serum glowing on a glass pedestal at dawn.", "pippit"
        )

        penalty_rules = {item["rule"] for item in result["penalties"]}
        self.assertEqual(result["param_candidates"], {})
        self.assertNotIn("parameter_leakage", penalty_rules)

    def test_optimize_pippit_audit_after_uses_externalized_params(self) -> None:
        prompt = (
            "Create a product promo for a skincare serum glowing on a glass pedestal at dawn. "
            "Target audience: Gen Z skincare shoppers. Promo details: new launch, 20% off. "
            "Avatar: female creator. Voice: upbeat female voice. Language: Indonesian. "
            "https://example.com/product"
        )
        result = self.system.optimize(prompt, "pippit")
        audited = self.system.audit(
            result["optimized_prompt"], "pippit", external_params=result["params"]
        )

        penalty_rules = {item["rule"] for item in audited["penalties"]}
        self.assertEqual(result["audit_after"]["score"], audited["score"])
        self.assertEqual(result["audit_after"]["status"], audited["status"])
        self.assertGreater(result["audit_after"]["score"], result["audit_before"]["score"])
        self.assertNotIn("parameter_leakage", penalty_rules)
        self.assertNotIn("pippit_metadata_missing", penalty_rules)

    def test_optimize_runway_keeps_before_sunrise_as_environment(self) -> None:
        result = self.system.optimize(
            "A close-up of a woman smiling before sunrise.", "runway"
        )

        self.assertEqual(
            result["optimized_prompt"], "Close-up of a woman smiling before sunrise."
        )
        self.assertEqual(result["candidate_shots"], [])

    def test_optimize_runway_deduplicates_tracking_camera_terms(self) -> None:
        result = self.system.optimize(
            "A tracking shot of a woman running through a market.", "runway"
        )

        self.assertEqual(
            result["optimized_prompt"],
            "Tracking shot of a woman running through a market.",
        )
        self.assertEqual(result["retained_core"]["camera_shot"], "tracking shot")
        self.assertNotIn("camera_motion", result["retained_core"])

    def test_optimize_does_not_claim_unapplied_runway_repairs(self) -> None:
        result = self.system.optimize(
            "A woman standing by a window looking at the city at night.", "runway"
        )

        self.assertEqual(result["applied_rules"], [])
        self.assertIn(
            "Camera framing remains unspecified after optimization.",
            result["warnings"],
        )

    def test_optimize_pippit_applied_rules_only_report_actual_rewrites(self) -> None:
        prompt = (
            "Create a product promo for a skincare serum glowing on a glass pedestal at dawn. "
            "Target audience: Gen Z skincare shoppers. Promo details: new launch, 20% off. "
            "Avatar: female creator. Voice: upbeat female voice. Language: Indonesian. "
            "https://example.com/product"
        )
        result = self.system.optimize(prompt, "pippit")

        self.assertEqual(
            result["applied_rules"],
            [
                "remove_politeness",
                "externalize_params",
                "externalize_pippit_controls",
            ],
        )
        self.assertNotIn("strengthen_action", result["applied_rules"])
        self.assertNotIn("add_camera", result["applied_rules"])

    def test_unknown_engine_raises_value_error(self) -> None:
        with self.assertRaisesRegex(ValueError, "Unknown engine"):
            self.system.audit("A close-up of a woman smiling.", "badalias")


if __name__ == "__main__":
    unittest.main()

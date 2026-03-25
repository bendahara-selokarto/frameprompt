from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, TextIO

import yaml


CAMERA_SHOT_TERMS = [
    "extreme close-up",
    "medium close-up",
    "establishing shot",
    "over-the-shoulder",
    "bird's-eye view",
    "point of view",
    "close-up",
    "medium shot",
    "wide shot",
    "long shot",
    "aerial shot",
    "drone shot",
    "macro shot",
    "low-angle",
    "high-angle",
    "tracking shot",
    "handheld shot",
    "pov",
    "close shot",
]

CAMERA_MOTION_TERMS = [
    "locked-off camera",
    "static camera",
    "slow push in",
    "slow push-in",
    "push in",
    "push-in",
    "pull out",
    "pull-out",
    "dolly in",
    "dolly out",
    "zoom in",
    "zoom out",
    "pan left",
    "pan right",
    "tilt up",
    "tilt down",
    "crane up",
    "crane down",
    "truck left",
    "truck right",
    "arc left",
    "arc right",
    "orbit",
    "tracking",
    "handheld",
]

STYLE_TERMS = [
    "photorealistic",
    "photo-realistic",
    "realistic",
    "hyperreal",
    "hyper-real",
    "cinematic",
    "anime",
    "animated",
    "surreal",
    "documentary",
    "film noir",
    "watercolor",
    "oil painting",
    "3d render",
    "3d-rendered",
    "stop motion",
    "retro",
    "vintage",
    "cyberpunk",
    "minimalist",
    "dreamlike",
    "gritty",
    "commercial",
    "editorial",
]

LIGHTING_TERMS = [
    "golden hour",
    "blue hour",
    "backlit",
    "soft light",
    "hard light",
    "rim light",
    "neon lit",
    "neon-lit",
    "moonlit",
    "sunlit",
    "warm light",
    "cool light",
    "volumetric light",
    "dramatic lighting",
    "studio lighting",
    "high contrast",
    "low key",
    "high key",
    "overcast",
    "dappled light",
]

TIME_ENVIRONMENT_TERMS = [
    "at night",
    "at dawn",
    "at dusk",
    "in the rain",
    "in heavy rain",
    "in fog",
    "in snow",
    "during sunset",
    "during sunrise",
    "stormy",
    "windy",
    "foggy",
    "sunset",
    "sunrise",
    "midnight",
    "noon",
]

ACTION_VERBS = [
    "walk",
    "walks",
    "walking",
    "run",
    "runs",
    "running",
    "turn",
    "turns",
    "turning",
    "look",
    "looks",
    "looking",
    "reach",
    "reaches",
    "reaching",
    "smile",
    "smiles",
    "smiling",
    "speak",
    "speaks",
    "speaking",
    "dance",
    "dances",
    "dancing",
    "fly",
    "flies",
    "flying",
    "drift",
    "drifts",
    "drifting",
    "open",
    "opens",
    "opening",
    "close",
    "closes",
    "closing",
    "drive",
    "drives",
    "driving",
    "ride",
    "rides",
    "riding",
    "fall",
    "falls",
    "falling",
    "rise",
    "rises",
    "rising",
    "move",
    "moves",
    "moving",
    "glide",
    "glides",
    "gliding",
    "sit",
    "sits",
    "sitting",
    "stand",
    "stands",
    "standing",
    "stare",
    "stares",
    "staring",
    "hold",
    "holds",
    "holding",
    "swing",
    "swings",
    "swinging",
    "jump",
    "jumps",
    "jumping",
    "lean",
    "leans",
    "leaning",
    "spin",
    "spins",
    "spinning",
    "crawl",
    "crawls",
    "crawling",
    "float",
    "floats",
    "floating",
]

ABSTRACT_ACTION_WORDS = [
    "feel",
    "feels",
    "feeling",
    "exist",
    "exists",
    "existing",
    "dream",
    "dreams",
    "dreaming",
    "think",
    "thinks",
    "thinking",
    "represent",
    "represents",
    "representing",
]

DESCRIPTOR_WORDS = [
    "silver-haired",
    "golden",
    "red",
    "blue",
    "green",
    "aged",
    "young",
    "elderly",
    "tall",
    "small",
    "tiny",
    "massive",
    "armored",
    "leather",
    "neon",
    "rain-soaked",
    "foggy",
    "dusty",
    "worn",
    "glowing",
    "scarred",
]

GENERIC_SUBJECT_WORDS = {
    "person",
    "people",
    "man",
    "woman",
    "character",
    "someone",
    "thing",
    "object",
    "scene",
    "shot",
}

CONTRADICTION_GROUPS = [
    {"day", "night"},
    {"sunrise", "midnight"},
    {"sunset", "noon"},
    {"static camera", "handheld"},
    {"locked-off camera", "handheld"},
    {"photorealistic", "watercolor"},
    {"documentary", "surreal"},
]

KNOWN_NEGATIVE_POSITIVE_REWRITES = {
    "camera movement": "locked-off camera",
    "camera motion": "locked-off camera",
    "people": "empty setting",
    "crowd": "sparse, nearly empty setting",
    "crowds": "sparse, nearly empty setting",
}

PARAM_PATTERNS = {
    "duration_seconds": re.compile(r"\b(\d+)\s*(?:s|sec|secs|second|seconds)\b", re.IGNORECASE),
    "resolution": re.compile(r"\b(540p|720p|1080p|1440p|2160p|4k|8k)\b", re.IGNORECASE),
    "aspect_ratio": re.compile(r"\b(?:aspect ratio\s*)?(\d{1,2}:\d{1,2})\b", re.IGNORECASE),
    "seed": re.compile(r"\bseed\s*(?:=|:)?\s*(\d+)\b", re.IGNORECASE),
    "sample_count": re.compile(
        r"\b(?:sample count|samples?)\s*(?:=|:)?\s*(\d+)\b",
        re.IGNORECASE,
    ),
}

URL_PATTERN = re.compile(r"https?://[^\s,;]+", re.IGNORECASE)

PIPPIT_CONTROL_PATTERNS = {
    "target_audience": [
        re.compile(r"\btarget audience\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
        re.compile(r"\baudience\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
    ],
    "promo_details": [
        re.compile(r"\bpromo details?\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
        re.compile(r"\bpromotion details?\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
        re.compile(r"\bcampaign\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
    ],
    "avatar": [
        re.compile(r"\bavatar\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
    ],
    "voice": [
        re.compile(r"\bvoice(?:over)?\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
    ],
    "language": [
        re.compile(r"\blanguage\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
    ],
    "video_style": [
        re.compile(r"\bvideo style\s*(?:=|:)\s*([^.;\n]+)", re.IGNORECASE),
    ],
}

PIPPIT_MODE_PATTERNS = {
    "agent": re.compile(r"\bagent mode\b", re.IGNORECASE),
    "lite": re.compile(r"\blite mode\b", re.IGNORECASE),
    "sora_2": re.compile(r"\bsora\s*2\b", re.IGNORECASE),
    "veo_3_1": re.compile(r"\bveo\s*3\.?1\b", re.IGNORECASE),
}

LANGUAGE_NAMES = [
    "english",
    "indonesian",
    "bahasa indonesia",
    "spanish",
    "french",
    "german",
    "italian",
    "portuguese",
    "japanese",
    "korean",
    "chinese",
    "arabic",
    "hindi",
]

PIPPIT_SLOT_KEYS = [
    "target_audience",
    "promo_details",
    "avatar",
    "voice",
    "language",
    "input_source",
]

COMPOSE_BASE_FIELDS = [
    "subject",
    "action",
    "environment",
    "camera_shot",
    "camera_motion",
    "style",
    "lighting",
    "environment_motion",
]

COMPOSE_VEO_FIELDS = [
    "temporal",
    "audio",
]

COMPOSE_PIPPIT_FIELDS = [
    "target_audience",
    "promo_details",
    "avatar",
    "voice",
    "language",
]

COMPOSE_REQUIRED_FIELDS = {"subject", "action"}

COMPOSE_FIELD_LABELS = {
    "subject": "Subject",
    "action": "Action",
    "environment": "Environment",
    "camera_shot": "Camera shot",
    "camera_motion": "Camera motion",
    "style": "Style",
    "lighting": "Lighting",
    "environment_motion": "Ambient motion",
    "temporal": "Temporal beats",
    "audio": "Audio",
    "target_audience": "Target audience",
    "promo_details": "Promo details",
    "avatar": "Avatar",
    "voice": "Voice",
    "language": "Language",
    "source_url": "Source URL",
}

TEMPORAL_ENVIRONMENT_PATTERN = re.compile(
    r"\b(?:before|after)\s+(?:sunrise|sunset|dawn|dusk|noon|midnight)\b",
    re.IGNORECASE,
)
BEFORE_EVENT_PATTERN = re.compile(
    r"\bbefore\b(?!\s+(?:sunrise|sunset|dawn|dusk|noon|midnight)\b)",
    re.IGNORECASE,
)
ENVIRONMENT_START_PATTERN = re.compile(
    r"\b(?:in|at|inside|on|under|beside|near|through|across|against|within|by|along|during|beneath)\b|\b(?:before|after)\s+(?:sunrise|sunset|dawn|dusk|noon|midnight)\b",
    re.IGNORECASE,
)


def normalize_text(text: str) -> str:
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [part.strip(" ,;") for part in parts if part.strip(" ,;")]


def unique_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        key = value.lower()
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def find_terms(text: str, terms: list[str]) -> list[str]:
    lower = text.lower()
    matches: list[str] = []
    for term in sorted(terms, key=len, reverse=True):
        if term.lower() in lower:
            matches.append(term)
    return unique_preserve_order(matches)


def strip_phrases(text: str, phrases: list[str]) -> str:
    cleaned = text
    for phrase in sorted(phrases, key=len, reverse=True):
        cleaned = re.sub(re.escape(phrase), "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+,", ",", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip(" ,.;")


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def list_to_text(values: list[str]) -> str:
    return ", ".join(unique_preserve_order([value for value in values if value]))


def sentence_case(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    return text[0].upper() + text[1:]


def clean_fragment(text: str) -> str:
    cleaned = normalize_text(text).strip(" ,.;:")
    cleaned = re.sub(r"\b(?:with|and|for|to|of|in|on|at)\b$", "", cleaned, flags=re.IGNORECASE)
    cleaned = normalize_text(cleaned).strip(" ,.;:")
    return cleaned


def compose_field_names(engine: str) -> list[str]:
    fields = list(COMPOSE_BASE_FIELDS)
    if engine == "google_veo":
        fields.extend(COMPOSE_VEO_FIELDS)
    if engine.startswith("pippit"):
        fields.extend(COMPOSE_PIPPIT_FIELDS)
    return fields


def prompt_for_compose_value(
    field: str,
    current_value: str,
    stream: TextIO,
) -> str:
    label = COMPOSE_FIELD_LABELS[field]
    required = field in COMPOSE_REQUIRED_FIELDS

    while True:
        suffix = " (required)" if required else ""
        default = f" [{current_value}]" if current_value else ""
        print(f"{label}{suffix}{default}: ", end="", file=stream, flush=True)
        response = normalize_text(input())
        if response == "-":
            response = ""
        elif not response:
            response = current_value
        if required and not response:
            print(f"{label} is required.", file=stream)
            continue
        return response


def prune_overlapping_phrases(values: list[str]) -> list[str]:
    unique_values = unique_preserve_order(values)
    pruned: list[str] = []
    for value in unique_values:
        value_lower = value.lower()
        if any(
            value_lower != other.lower() and value_lower in other.lower()
            for other in unique_values
        ):
            continue
        pruned.append(value)
    return pruned


class VideoPromptSystem:
    def __init__(self, ruleset_path: Path | None = None) -> None:
        self.ruleset_path = ruleset_path or Path(__file__).with_name(
            "video-prompt-auditor-optimizer-ruleset.yaml"
        )
        self.ruleset = yaml.safe_load(self.ruleset_path.read_text(encoding="utf-8"))
        self.default_weights = {
            name: data["weight"]
            for name, data in self.ruleset["auditor"]["dimensions"].items()
        }
        self.engine_aliases = self._build_engine_aliases()

    def _build_engine_aliases(self) -> dict[str, str]:
        aliases: dict[str, str] = {"generic": "generic"}
        for engine_key, engine_data in self.ruleset["engines"].items():
            aliases[engine_key.lower()] = engine_key
            for alias in engine_data.get("aliases", []):
                aliases[alias.lower()] = engine_key
        return aliases

    def canonical_engine(self, engine: str | None) -> str:
        if not engine:
            return "generic"
        normalized = engine.strip().lower()
        if not normalized:
            return "generic"
        canonical = self.engine_aliases.get(normalized)
        if canonical:
            return canonical
        valid = ", ".join(sorted(self.engine_aliases))
        raise ValueError(f"Unknown engine '{engine}'. Valid engines: {valid}")

    def get_engine_config(self, engine: str) -> dict[str, Any]:
        return self.ruleset["engines"][engine]

    def _extract_param_candidates(self, prompt: str) -> tuple[dict[str, Any], str]:
        params: dict[str, Any] = {}
        matches_to_remove: list[tuple[int, int]] = []
        for key, pattern in PARAM_PATTERNS.items():
            match = pattern.search(prompt)
            if not match:
                continue
            value = match.group(1)
            if key in {"duration_seconds", "seed", "sample_count"}:
                params[key] = int(value)
            else:
                params[key] = value.lower()
            matches_to_remove.append(match.span())

        if not matches_to_remove:
            return params, normalize_text(prompt)

        chars = list(prompt)
        for start, end in matches_to_remove:
            for idx in range(start, end):
                chars[idx] = " "
        cleaned = "".join(chars)
        cleaned = re.sub(r"\bfor\s+in\b", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b(?:for|in|at)\b\s*(?=[,.;]|$)", " ", cleaned, flags=re.IGNORECASE)
        cleaned = normalize_text(cleaned)
        return params, cleaned

    def _extract_pippit_controls(self, prompt: str) -> tuple[dict[str, Any], str]:
        params: dict[str, Any] = {}
        chars = list(prompt)

        urls = URL_PATTERN.findall(prompt)
        if urls:
            params["input_source"] = "link"
            params["source_urls"] = urls
            for match in URL_PATTERN.finditer(prompt):
                start, end = match.span()
                for idx in range(start, end):
                    chars[idx] = " "

        for key, patterns in PIPPIT_CONTROL_PATTERNS.items():
            for pattern in patterns:
                match = pattern.search(prompt)
                if not match:
                    continue
                params[key] = normalize_text(match.group(1).strip(" ,.;"))
                start, end = match.span()
                for idx in range(start, end):
                    chars[idx] = " "
                break

        lower = prompt.lower()
        for mode_name, pattern in PIPPIT_MODE_PATTERNS.items():
            if pattern.search(prompt):
                params["platform_mode"] = mode_name
                break

        if "input_source" not in params:
            if re.search(r"\b(?:upload|image|photo|photos|media)\b", lower):
                params["input_source"] = "media"
            elif re.search(r"\b(?:document|pdf|doc|script)\b", lower):
                params["input_source"] = "document"

        if "language" not in params:
            for language in LANGUAGE_NAMES:
                pattern = re.compile(rf"\bin\s+{re.escape(language)}\b", re.IGNORECASE)
                if pattern.search(prompt):
                    params["language"] = language
                    break

        cleaned = normalize_text("".join(chars))
        return params, cleaned

    @staticmethod
    def _merge_params(base: dict[str, Any], extra: dict[str, Any]) -> dict[str, Any]:
        merged = dict(base)
        for key, value in extra.items():
            if value is None or value == "":
                continue
            if key in merged and isinstance(merged[key], list) and isinstance(value, list):
                merged[key] = unique_preserve_order(merged[key] + value)
            else:
                merged[key] = value
        return merged

    def _seed_compose_state(
        self,
        prompt: str | None,
        canonical_engine: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        slots = self.extract_slots("")
        params: dict[str, Any] = {}
        if not prompt:
            return slots, params

        normalized_prompt = normalize_text(prompt)
        extracted_params, prompt_wo_params = self._extract_param_candidates(
            normalized_prompt
        )
        params = dict(extracted_params)
        if canonical_engine.startswith("pippit"):
            extracted_pippit_params, prompt_wo_params = self._extract_pippit_controls(
                prompt_wo_params
            )
            params = self._merge_params(params, extracted_pippit_params)
        prompt_no_lead, _ = self._remove_conversational_lead(prompt_wo_params)
        negatives, prompt_wo_negatives = self._extract_negative_requests(prompt_no_lead)
        slots = self.extract_slots(prompt_wo_negatives)

        if canonical_engine.startswith("pippit"):
            for key in PIPPIT_SLOT_KEYS:
                if key in params:
                    slots[key] = params[key]

        if negatives and self._supports_negative_prompt(
            self.get_engine_config(canonical_engine)
        ):
            params["negative_prompt"] = negatives
        return slots, params

    @staticmethod
    def _apply_platform_mode_defaults(
        canonical_engine: str,
        params: dict[str, Any],
    ) -> None:
        if canonical_engine == "pippit_agent" and "platform_mode" not in params:
            params["platform_mode"] = "agent"
        elif canonical_engine == "pippit_lite" and "platform_mode" not in params:
            params["platform_mode"] = "lite"
        elif canonical_engine == "pippit_sora2" and "platform_mode" not in params:
            params["platform_mode"] = "sora_2"
        elif canonical_engine == "pippit_veo31" and "platform_mode" not in params:
            params["platform_mode"] = "veo_3_1"

    def _extract_negative_requests(self, prompt: str) -> tuple[list[str], str]:
        patterns = [
            re.compile(r"\bwithout\s+([^.;,]+)", re.IGNORECASE),
            re.compile(r"\bno\s+([^.;,]+)", re.IGNORECASE),
            re.compile(r"\bdo not show\s+([^.;,]+)", re.IGNORECASE),
            re.compile(r"\bdon't show\s+([^.;,]+)", re.IGNORECASE),
            re.compile(r"\bavoid\s+([^.;,]+)", re.IGNORECASE),
        ]
        negatives: list[str] = []
        chars = list(prompt)
        for pattern in patterns:
            for match in pattern.finditer(prompt):
                phrase = match.group(1).strip(" ,.")
                if phrase:
                    negatives.append(phrase)
                start, end = match.span()
                for idx in range(start, end):
                    chars[idx] = " "
        cleaned = normalize_text("".join(chars))
        return unique_preserve_order(negatives), cleaned

    def _extract_environment(self, text: str) -> str:
        matches: list[str] = []
        preposition_patterns = [
            r"\b(?:in|at|inside|on|under|beside|near|through|across|against|within|by|along)\b[^.]+",
            r"\b(?:during|beneath)\b[^.]+",
        ]
        for pattern in preposition_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                value = clean_fragment(match.group(0))
                if count_words(value) >= 2:
                    matches.append(value)
        for match in TEMPORAL_ENVIRONMENT_PATTERN.finditer(text):
            value = clean_fragment(match.group(0))
            if value:
                matches.append(value)
        matches.extend(find_terms(text, TIME_ENVIRONMENT_TERMS))
        return list_to_text(prune_overlapping_phrases(matches))

    def _first_action_match(self, text: str) -> re.Match[str] | None:
        verb_pattern = r"\b(" + "|".join(map(re.escape, ACTION_VERBS)) + r")\b"
        match = re.search(verb_pattern, text, re.IGNORECASE)
        if match:
            return match
        return re.search(r"\b\w+ing\b", text, re.IGNORECASE)

    def _extract_subject_action(self, text: str, environment: str) -> tuple[str, str]:
        working = text
        if environment:
            working = re.sub(re.escape(environment), "", working, flags=re.IGNORECASE)
            working = normalize_text(working)

        action_match = self._first_action_match(working)
        if not action_match:
            return clean_fragment(working), ""

        subject = clean_fragment(working[: action_match.start()])
        remainder = clean_fragment(working[action_match.start() :])
        subject = re.sub(r"^(?:a|an|the)\s+of\s+", "", subject, flags=re.IGNORECASE)
        subject = re.sub(r"^of\s+", "", subject, flags=re.IGNORECASE)
        if not subject and split_sentences(working):
            words = split_sentences(working)[0].split()
            subject = clean_fragment(" ".join(words[:4]))

        env_start = ENVIRONMENT_START_PATTERN.search(remainder)
        if env_start:
            action = clean_fragment(remainder[: env_start.start()])
        else:
            action = clean_fragment(remainder)
        return subject, action

    @staticmethod
    def _prune_camera_overlap(
        camera_shot: list[str], camera_motion: list[str]
    ) -> tuple[list[str], list[str]]:
        if not camera_shot or not camera_motion:
            return camera_shot, camera_motion

        pruned_motion: list[str] = []
        lowered_shots = [shot.lower() for shot in camera_shot]
        for motion in camera_motion:
            motion_pattern = re.compile(rf"\b{re.escape(motion.lower())}\b")
            if any(motion_pattern.search(shot) for shot in lowered_shots):
                continue
            pruned_motion.append(motion)
        return camera_shot, pruned_motion

    def _extract_temporal_markers(self, text: str) -> list[str]:
        lower = text.lower()
        temporal_markers: list[str] = []
        for term in self.ruleset["global_lexical_signals"]["multi_event_markers"]:
            if term == "before":
                if BEFORE_EVENT_PATTERN.search(lower):
                    temporal_markers.append(term)
                continue
            if term in lower:
                temporal_markers.append(term)
        return temporal_markers

    def _count_multi_event_markers(self, text: str) -> int:
        lower = text.lower()
        total = 0
        for term in self.ruleset["global_lexical_signals"]["multi_event_markers"]:
            if term == "before":
                total += len(BEFORE_EVENT_PATTERN.findall(lower))
                continue
            total += lower.count(term)
        return total

    def extract_slots(self, prompt: str) -> dict[str, Any]:
        normalized = normalize_text(prompt)
        camera_shot = find_terms(normalized, CAMERA_SHOT_TERMS)
        camera_motion = find_terms(normalized, CAMERA_MOTION_TERMS)
        camera_shot, camera_motion = self._prune_camera_overlap(
            camera_shot, camera_motion
        )
        style = find_terms(normalized, STYLE_TERMS)
        lighting = find_terms(normalized, LIGHTING_TERMS)
        stripped = strip_phrases(normalized, camera_shot + camera_motion + style + lighting)
        environment = self._extract_environment(stripped)
        subject, action = self._extract_subject_action(stripped, environment)

        subject_motion = action
        environment_motion_matches = []
        for term in ["wind", "rain", "fog", "smoke", "dust", "crowd movement", "waves"]:
            if re.search(rf"\b{re.escape(term)}\b", normalized, re.IGNORECASE):
                environment_motion_matches.append(term)

        temporal_markers = self._extract_temporal_markers(normalized)

        audio = ""
        if re.search(
            r"\b(?:says|voice|whisper|dialogue|sound effect|music|ambient sound)\b",
            normalized,
            re.IGNORECASE,
        ):
            audio = normalized

        return {
            "subject": clean_fragment(subject),
            "action": clean_fragment(action),
            "environment": clean_fragment(environment),
            "camera_shot": list_to_text(camera_shot),
            "camera_motion": list_to_text(camera_motion),
            "subject_motion": clean_fragment(subject_motion),
            "environment_motion": list_to_text(environment_motion_matches),
            "style": list_to_text(style),
            "lighting": list_to_text(lighting),
            "temporal": list_to_text(temporal_markers),
            "audio": audio,
            "target_audience": "",
            "promo_details": "",
            "avatar": "",
            "voice": "",
            "language": "",
            "input_source": "",
        }

    def _estimate_anchor_traits(self, subject: str) -> int:
        if not subject:
            return 0
        words = re.findall(r"\b[\w'-]+\b", subject.lower())
        count = 0
        count += sum(1 for word in words if word in DESCRIPTOR_WORDS)
        count += subject.count(",")
        count += subject.count("-")
        if len(words) >= 5:
            count += 1
        return count

    def _estimate_subject_count(self, subject: str) -> int:
        if not subject:
            return 0
        count = 1
        count += len(re.findall(r"\band\b", subject, re.IGNORECASE))
        if subject.count(",") >= 2:
            count += subject.count(",")
        return count

    def _is_conversational(self, prompt: str) -> bool:
        lower = prompt.lower()
        return any(
            marker in lower
            for marker in self.ruleset["global_lexical_signals"]["conversational_markers"]
        )

    def _supports_negative_prompt(self, engine_config: dict[str, Any]) -> bool:
        supported = engine_config.get("supported_features", [])
        return "negative_prompt" in supported

    def _score_subject_clarity(self, subject: str) -> int:
        if not subject:
            return 0
        words = re.findall(r"\b[\w'-]+\b", subject.lower())
        anchor_traits = self._estimate_anchor_traits(subject)
        generic_only = len(words) <= 2 and all(word in GENERIC_SUBJECT_WORDS for word in words)
        if generic_only:
            return 1
        if anchor_traits >= 3:
            return 5
        if anchor_traits >= 2:
            return 4
        if len(words) >= 3:
            return 3
        return 2

    def _score_action_clarity(self, action: str, prompt: str) -> int:
        if not action:
            return 0
        lower = action.lower()
        if any(word in lower for word in ABSTRACT_ACTION_WORDS):
            return 1
        event_markers = sum(
            1
            for term in self.ruleset["global_lexical_signals"]["multi_event_markers"]
            if term in prompt.lower()
        )
        beat_markers = len(
            re.findall(r"\b(?:slowly|suddenly|then|finally|first|second)\b", prompt, re.IGNORECASE)
        )
        if event_markers >= 2:
            return 2
        if beat_markers >= 2:
            return 4
        if count_words(action) >= 2:
            return 3
        return 2

    def _score_environment(self, environment: str) -> int:
        if not environment:
            return 0
        words = count_words(environment)
        if words <= 2:
            return 2
        if any(term in environment.lower() for term in TIME_ENVIRONMENT_TERMS):
            return 4
        return 3

    def _score_durational_fit(self, prompt: str, action: str, params: dict[str, Any]) -> int:
        event_markers = sum(
            prompt.lower().count(term)
            for term in self.ruleset["global_lexical_signals"]["multi_event_markers"]
        )
        verb_matches = re.findall(
            r"\b(?:"
            + "|".join(map(re.escape, ACTION_VERBS))
            + r")\b",
            prompt,
            re.IGNORECASE,
        )
        duration = params.get("duration_seconds")
        if event_markers >= 3 or len(verb_matches) >= 5:
            return 1
        if event_markers >= 2 or len(verb_matches) >= 4:
            return 2
        if duration and duration <= 5 and (event_markers >= 1 or len(verb_matches) >= 3):
            return 2
        if action and event_markers == 0 and len(verb_matches) <= 2:
            return 4 if duration and duration <= 12 else 3
        return 3

    def _score_camera(self, camera_shot: str, camera_motion: str) -> int:
        if not camera_shot and not camera_motion:
            return 0
        if camera_shot and camera_motion:
            return 4
        if camera_shot or camera_motion:
            return 3
        return 1

    def _score_motion(self, action: str, camera_motion: str, environment_motion: str) -> int:
        if not action and not camera_motion and not environment_motion:
            return 0
        if action and camera_motion and environment_motion:
            return 5
        if action and camera_motion:
            return 4
        if action:
            return 3
        if camera_motion:
            return 2
        return 1

    def _score_style(self, style: str, prompt: str) -> int:
        if not style:
            lower = prompt.lower()
            if any(
                marker in lower
                for marker in self.ruleset["global_lexical_signals"]["abstract_markers"]
            ):
                return 1
            return 0
        if style.lower() == "cinematic":
            return 2
        if "," in style or count_words(style) >= 2:
            return 4
        return 3

    def _score_lighting(self, lighting: str, environment: str) -> int:
        if not lighting:
            if any(
                term in environment.lower()
                for term in ["night", "sunset", "sunrise", "dawn", "dusk"]
            ):
                return 2
            return 0
        if "," in lighting or count_words(lighting) >= 2:
            return 4
        return 3

    def _score_internal_consistency(self, prompt: str, slots: dict[str, Any]) -> int:
        lower = prompt.lower()
        conflicts = 0
        for group in CONTRADICTION_GROUPS:
            if sum(1 for item in group if item in lower) >= 2:
                conflicts += 1
        if (
            slots["camera_motion"]
            and "locked-off camera" in slots["camera_motion"].lower()
            and "handheld" in lower
        ):
            conflicts += 1
        if conflicts >= 2:
            return 1
        if conflicts == 1:
            return 2
        word_count = count_words(prompt)
        if word_count > 90:
            return 3
        if word_count > 55:
            return 4
        return 5

    def _score_parameter_hygiene(self, leaked_params: dict[str, Any]) -> int:
        if not leaked_params:
            return 5
        if len(leaked_params) >= 4:
            return 1
        if len(leaked_params) >= 2:
            return 2
        return 3

    def _score_engine_fit(
        self,
        engine: str,
        engine_config: dict[str, Any],
        prompt: str,
        negatives: list[str],
        params: dict[str, Any],
    ) -> int:
        score = 4
        lower = prompt.lower()
        if engine == "runway" and self._is_conversational(prompt):
            score -= 2
        if engine == "google_veo" and '"' in prompt and re.search(r"\bsays\b", lower):
            score -= 1
        if engine == "openai_sora" and lower.count("shot") >= 2 and "\n" not in prompt:
            score -= 1
        if engine == "adobe_firefly" and count_words(prompt) < 8:
            score -= 2
        if engine == "luma_dream_machine" and "camera" in lower and not find_terms(lower, CAMERA_MOTION_TERMS):
            score -= 1
        if engine.startswith("pippit"):
            if URL_PATTERN.search(prompt):
                score -= 1
            marketing_signal = any(
                term in lower for term in ["product", "promo", "campaign", "shop", "launch", "sale"]
            )
            if marketing_signal and not (
                params.get("target_audience") or params.get("promo_details")
            ):
                score -= 1
        if negatives and not self._supports_negative_prompt(engine_config):
            score -= 1
        return max(0, min(5, score))

    def _dimension_scores(
        self,
        prompt: str,
        slots: dict[str, Any],
        leaked_params: dict[str, Any],
        effective_params: dict[str, Any],
        negatives: list[str],
        engine: str,
        engine_config: dict[str, Any],
    ) -> dict[str, int]:
        return {
            "subject_clarity": self._score_subject_clarity(slots["subject"]),
            "action_clarity": self._score_action_clarity(slots["action"], prompt),
            "environment_context": self._score_environment(slots["environment"]),
            "durational_fit": self._score_durational_fit(
                prompt, slots["action"], effective_params
            ),
            "camera_definition": self._score_camera(
                slots["camera_shot"], slots["camera_motion"]
            ),
            "motion_definition": self._score_motion(
                slots["subject_motion"],
                slots["camera_motion"],
                slots["environment_motion"],
            ),
            "style_definition": self._score_style(slots["style"], prompt),
            "lighting_definition": self._score_lighting(
                slots["lighting"], slots["environment"]
            ),
            "internal_consistency": self._score_internal_consistency(prompt, slots),
            "parameter_hygiene": self._score_parameter_hygiene(leaked_params),
            "engine_fit": self._score_engine_fit(
                engine, engine_config, prompt, negatives, effective_params
            ),
        }

    def _weights_for_engine(self, engine: str) -> dict[str, int]:
        weights = dict(self.default_weights)
        overrides = self.ruleset["engines"][engine].get("scoring_overrides", {})
        weights.update(overrides)
        return weights

    def _detect_penalties(
        self,
        prompt: str,
        slots: dict[str, Any],
        leaked_params: dict[str, Any],
        effective_params: dict[str, Any],
        negatives: list[str],
        engine: str,
        engine_config: dict[str, Any],
        dimension_scores: dict[str, int],
    ) -> list[dict[str, Any]]:
        penalties: list[dict[str, Any]] = []
        lower = prompt.lower()
        event_markers = self._count_multi_event_markers(prompt)
        action_count = len(
            re.findall(r"\b(?:" + "|".join(map(re.escape, ACTION_VERBS)) + r")\b", lower)
        )
        abstract_marker_count = sum(
            1
            for marker in self.ruleset["global_lexical_signals"]["abstract_markers"]
            if marker in lower
        )

        def add_penalty(rule_id: str, value: int, reason: str) -> None:
            penalties.append({"rule": rule_id, "value": -value, "reason": reason})

        if action_count >= 3 and event_markers >= 1:
            add_penalty(
                "multiple_primary_actions",
                8,
                "More than one primary action is implied without clear shot separation.",
            )
        if event_markers >= 2:
            add_penalty(
                "too_many_temporal_events",
                10,
                "The prompt packs too many temporal events into one clip.",
            )
        if abstract_marker_count >= 2 and dimension_scores["subject_clarity"] <= 2:
            add_penalty(
                "abstract_prompting",
                8,
                "Abstract wording dominates over concrete visuals.",
            )
        if self._score_internal_consistency(prompt, slots) <= 2:
            add_penalty(
                "style_lighting_conflict",
                6,
                "The prompt contains conflicting style, lighting, or scene constraints.",
            )
        if slots["camera_motion"] and dimension_scores["motion_definition"] <= 2:
            add_penalty(
                "motion_layers_not_separated",
                6,
                "Camera motion is present but motion layers are not clearly separated.",
            )
        subject_count = self._estimate_subject_count(slots["subject"])
        if subject_count >= 4:
            add_penalty(
                "too_many_primary_subjects",
                6,
                "Too many subjects compete for primary attention.",
            )
        if negatives and not self._supports_negative_prompt(engine_config):
            add_penalty(
                "unsupported_negative_phrasing",
                6,
                "Negative phrasing is used on an engine that does not support it.",
            )
        if count_words(prompt) > 80:
            add_penalty(
                "ornamental_overload",
                4,
                "The prompt is overly dense and likely over-constrained.",
            )
        if leaked_params:
            add_penalty(
                "parameter_leakage",
                4,
                "Technical parameters are mixed into the prose prompt.",
            )
        if self._is_conversational(prompt):
            add_penalty(
                "command_or_conversation_style",
                6,
                "The prompt reads like a request instead of a visual brief.",
            )

        if engine == "adobe_firefly" and subject_count > 4:
            add_penalty(
                "firefly_subject_overload",
                8,
                "Firefly is likely to struggle with more than four central subjects.",
            )
        if engine == "runway" and self._is_conversational(prompt):
            add_penalty(
                "runway_conversational",
                8,
                "Runway guidance discourages conversational or command-style prompting.",
            )
        if (
            engine == "google_veo"
            and negatives
            and any(marker in lower for marker in ["no ", "don't ", "do not "])
        ):
            add_penalty(
                "veo_negative_style_mismatch",
                4,
                "Veo negative prompts work better as explicit exclusion lists.",
            )
        if engine == "openai_sora" and lower.count("shot") >= 2 and "\n" not in prompt:
            add_penalty(
                "unblocked_multishot_sora",
                6,
                "Multiple shot ideas should be separated into shot blocks for Sora.",
            )
        if engine == "luma_dream_machine" and "camera" in lower and not slots["camera_motion"]:
            add_penalty(
                "luma_motion_phrase_mismatch",
                4,
                "Luma camera intent is present but motion phrasing is not precise.",
            )
        if engine.startswith("pippit"):
            marketing_signal = any(
                term in lower for term in ["product", "promo", "campaign", "shop", "launch", "sale"]
            )
            if marketing_signal and not (
                effective_params.get("target_audience")
                or effective_params.get("promo_details")
            ):
                add_penalty(
                    "pippit_metadata_missing",
                    4,
                    "Pippit marketing workflows work better when audience or promo context is explicit.",
                )
            if URL_PATTERN.search(prompt):
                add_penalty(
                    "pippit_link_left_in_prompt",
                    4,
                    "Pippit source URLs should be moved into params instead of staying in the prose prompt.",
                )

        return penalties

    def _detect_bonuses(
        self,
        slots: dict[str, Any],
        engine: str,
        params: dict[str, Any],
        negatives: list[str],
    ) -> list[dict[str, Any]]:
        bonuses: list[dict[str, Any]] = []

        def add_bonus(rule_id: str, value: int, reason: str) -> None:
            bonuses.append({"rule": rule_id, "value": value, "reason": reason})

        if self._estimate_anchor_traits(slots["subject"]) >= 2:
            add_bonus("subject_anchor_traits", 2, "The subject has clear anchor traits.")
        if re.search(
            r"\b(?:slowly|suddenly|first|then|finally)\b",
            slots["action"],
            re.IGNORECASE,
        ):
            add_bonus("action_beats", 2, "The action includes pacing or beat cues.")
        if slots["camera_shot"] and slots["camera_motion"]:
            add_bonus(
                "useful_camera_grammar", 2, "Shot and camera motion are both defined."
            )
        if slots["subject_motion"] and slots["camera_motion"]:
            add_bonus(
                "motion_layer_separation",
                2,
                "Subject motion and camera motion are both present.",
            )
        if engine == "google_veo" and negatives:
            add_bonus(
                "native_engine_feature_usage",
                2,
                "The prompt can leverage Veo negative prompts.",
            )
        if engine == "adobe_firefly" and params.get("seed") is not None:
            add_bonus(
                "native_engine_feature_usage",
                2,
                "The prompt can leverage Firefly seed control.",
            )

        total = 0
        capped: list[dict[str, Any]] = []
        for bonus in bonuses:
            if total >= 6:
                break
            remaining = 6 - total
            applied_value = min(remaining, bonus["value"])
            total += applied_value
            capped.append({**bonus, "value": applied_value})
        return capped

    def _priority_fixes(
        self,
        dimension_scores: dict[str, int],
        penalties: list[dict[str, Any]],
    ) -> list[str]:
        fixes: list[str] = []
        if any(
            dimension_scores[key] <= 2
            for key in [
                "subject_clarity",
                "action_clarity",
                "internal_consistency",
                "durational_fit",
            ]
        ):
            fixes.extend(
                [
                    "Rewrite the semantic core around one clear subject and one dominant action.",
                    "Reduce event density or split the idea into multiple shots.",
                ]
            )
        if any(
            dimension_scores[key] <= 2
            for key in ["camera_definition", "motion_definition", "environment_context"]
        ):
            fixes.extend(
                [
                    "Add framing and separate camera motion from subject motion.",
                    "Add location, time, weather, or ambience to ground the scene.",
                ]
            )
        if any(
            dimension_scores[key] <= 2
            for key in ["style_definition", "lighting_definition", "parameter_hygiene"]
        ):
            fixes.extend(
                [
                    "Clarify style and lighting with concrete visual cues.",
                    "Move duration, resolution, aspect ratio, or seed into parameters.",
                ]
            )
        if any(item["rule"] == "unsupported_negative_phrasing" for item in penalties):
            fixes.append(
                "Convert negative phrasing into positive visual constraints or use a supported negative prompt field."
            )
        return unique_preserve_order(fixes)

    def _rewrite_strategy(
        self,
        dimension_scores: dict[str, int],
        penalties: list[dict[str, Any]],
    ) -> str:
        penalty_rules = {item["rule"] for item in penalties}
        if (
            "multiple_primary_actions" in penalty_rules
            or "too_many_temporal_events" in penalty_rules
        ):
            return "split_into_shots"
        if dimension_scores["subject_clarity"] <= 2:
            return "rebuild_subject_first"
        if (
            dimension_scores["action_clarity"] <= 2
            or dimension_scores["durational_fit"] <= 2
        ):
            return "single_action_reduction"
        if dimension_scores["motion_definition"] <= 2:
            return "split_motion_layers"
        if dimension_scores["parameter_hygiene"] <= 2:
            return "move_params_out_of_prompt"
        return "polish_and_compress"

    def audit(
        self,
        prompt: str,
        engine: str | None = None,
        external_params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        canonical_engine = self.canonical_engine(engine)
        engine_config = self.get_engine_config(canonical_engine)
        normalized_prompt = normalize_text(prompt)
        leaked_params, prompt_wo_params = self._extract_param_candidates(
            normalized_prompt
        )
        if canonical_engine.startswith("pippit"):
            pippit_params, prompt_wo_params = self._extract_pippit_controls(prompt_wo_params)
            leaked_params = self._merge_params(leaked_params, pippit_params)
        negatives, prompt_wo_negatives = self._extract_negative_requests(prompt_wo_params)
        effective_params = self._merge_params(leaked_params, external_params or {})
        slots = self.extract_slots(prompt_wo_negatives)
        if canonical_engine.startswith("pippit"):
            for key in PIPPIT_SLOT_KEYS:
                if key in effective_params:
                    slots[key] = effective_params[key]
        dimension_scores = self._dimension_scores(
            prompt_wo_negatives,
            slots,
            leaked_params,
            effective_params,
            negatives,
            canonical_engine,
            engine_config,
        )
        penalties = self._detect_penalties(
            normalized_prompt,
            slots,
            leaked_params,
            effective_params,
            negatives,
            canonical_engine,
            engine_config,
            dimension_scores,
        )
        bonuses = self._detect_bonuses(
            slots, canonical_engine, effective_params, negatives
        )

        weights = self._weights_for_engine(canonical_engine)
        total_weight = sum(weights.values())
        weighted_score = sum(
            (dimension_scores[key] / 5) * weights[key] for key in weights
        )
        normalized_weighted_score = (
            round((weighted_score / total_weight) * 100, 2) if total_weight else 0.0
        )
        final_score = normalized_weighted_score
        final_score += sum(item["value"] for item in bonuses)
        final_score += sum(item["value"] for item in penalties)
        final_score = max(0.0, min(100.0, round(final_score, 2)))

        status = "fail"
        for name, bounds in self.ruleset["auditor"]["scoring"]["status_thresholds"].items():
            low, high = bounds
            if low <= final_score <= high:
                status = name
                break

        for rule in self.ruleset["auditor"]["scoring"]["gating_rules"]:
            expr = rule["if"]
            metric_name = expr.split("<=")[0].strip()
            threshold = int(expr.split("<=")[1].strip())
            if dimension_scores[metric_name] <= threshold:
                if "force_status" in rule:
                    status = rule["force_status"]
                elif "status_cap" in rule:
                    allowed = [
                        "fail",
                        "needs_revision",
                        "good",
                        "strong",
                        "production_ready",
                    ]
                    current_index = allowed.index(status)
                    cap_index = allowed.index(rule["status_cap"])
                    status = allowed[min(current_index, cap_index)]

        return {
            "engine": canonical_engine,
            "score": final_score,
            "status": status,
            "dimension_scores": dimension_scores,
            "penalties": penalties,
            "bonuses": bonuses,
            "priority_fixes": self._priority_fixes(dimension_scores, penalties),
            "rewrite_strategy": self._rewrite_strategy(dimension_scores, penalties),
            "normalized_prompt": prompt_wo_negatives,
            "param_candidates": leaked_params,
            "negative_candidates": negatives,
            "slots": slots,
        }

    def _remove_conversational_lead(self, prompt: str) -> tuple[str, list[str]]:
        patterns = [
            re.compile(
                r"^(please\s+)?(?:generate|create|make|show)\s+(?:me\s+)?",
                re.IGNORECASE,
            ),
            re.compile(r"^can you\s+", re.IGNORECASE),
            re.compile(r"^i want\s+", re.IGNORECASE),
        ]
        removed: list[str] = []
        cleaned = prompt
        for pattern in patterns:
            match = pattern.search(cleaned)
            if match:
                removed.append(match.group(0).strip())
                cleaned = cleaned[match.end() :]
        return normalize_text(cleaned), removed

    def _split_into_candidate_shots(self, prompt: str) -> list[str]:
        split_pattern = re.compile(
            r"\b(?:then|after that|meanwhile|finally|suddenly)\b",
            re.IGNORECASE,
        )
        parts = [
            normalize_text(part) for part in split_pattern.split(prompt) if normalize_text(part)
        ]
        return parts if len(parts) > 1 else [normalize_text(prompt)]

    def _apply_negative_rewrites(
        self,
        negatives: list[str],
        engine_config: dict[str, Any],
        params: dict[str, Any],
        slots: dict[str, Any],
        warnings: list[str],
    ) -> None:
        if not negatives:
            return
        if self._supports_negative_prompt(engine_config):
            params["negative_prompt"] = negatives
            return
        for negative in negatives:
            negative_lower = negative.lower()
            applied = False
            for pattern, replacement in KNOWN_NEGATIVE_POSITIVE_REWRITES.items():
                if pattern in negative_lower:
                    applied = True
                    if replacement == "locked-off camera":
                        slots["camera_motion"] = replacement
                    elif slots["environment"]:
                        slots["environment"] = normalize_text(
                            f"{replacement}, {slots['environment']}"
                        )
                    else:
                        slots["environment"] = replacement
                    break
            if not applied:
                warnings.append(
                    f"Removed unsupported negative constraint '{negative}' because the target engine does not support negative prompting."
                )

    def _generic_assemble(self, slots: dict[str, Any]) -> str:
        parts: list[str] = []
        primary = []
        if slots["camera_shot"]:
            primary.append(slots["camera_shot"])
            primary.append("of")
        if slots["subject"]:
            primary.append(slots["subject"])
        if slots["action"]:
            primary.append(slots["action"])
        sentence = " ".join(primary).strip()
        if slots["environment"]:
            environment = slots["environment"]
            if sentence:
                if ENVIRONMENT_START_PATTERN.match(environment):
                    sentence = f"{sentence} {environment}"
                else:
                    sentence = f"{sentence} in {environment}"
            else:
                sentence = environment
        if sentence:
            parts.append(sentence_case(sentence) + ".")
        for key in ["camera_motion", "style", "lighting", "environment_motion"]:
            value = slots.get(key, "")
            if value:
                parts.append(sentence_case(value) + ".")
        return " ".join(parts).strip()

    def _assemble_for_engine(
        self,
        engine: str,
        slots: dict[str, Any],
        candidate_shots: list[str],
    ) -> str:
        if engine == "openai_sora":
            scene = self._generic_assemble(slots)
            cinematography_bits = list_to_text(
                [
                    slots["camera_shot"],
                    slots["camera_motion"],
                    slots["style"],
                    slots["lighting"],
                ]
            )
            action_lines = []
            if candidate_shots and len(candidate_shots) > 1:
                for shot in candidate_shots:
                    action_lines.append(f"- {shot}")
            elif slots["action"]:
                action_lines.append(f"- {sentence_case(slots['action'])}")
            if slots["environment_motion"]:
                action_lines.append(f"- Ambient motion: {slots['environment_motion']}")
            blocks = [
                scene,
                "",
                "Cinematography:",
                sentence_case(cinematography_bits)
                if cinematography_bits
                else "Naturalistic framing.",
                "",
                "Actions:",
                *action_lines,
            ]
            return "\n".join(line for line in blocks if line is not None).strip()

        if engine == "google_veo":
            parts = [self._generic_assemble(slots)]
            if slots["temporal"]:
                parts.append(sentence_case(slots["temporal"]) + ".")
            if slots["audio"]:
                parts.append(sentence_case(slots["audio"]) + ".")
            return " ".join(part for part in parts if part).strip()

        if engine == "runway":
            return self._generic_assemble(slots)

        if engine == "adobe_firefly":
            ordered = [
                slots["camera_shot"],
                slots["subject"],
                slots["action"],
                slots["environment"],
                slots["style"],
                slots["lighting"],
            ]
            text = " ".join(value for value in ordered if value).strip()
            return sentence_case(text) + "." if text else ""

        if engine == "luma_dream_machine":
            ordered = [self._generic_assemble({**slots, "environment_motion": ""})]
            if slots["camera_motion"]:
                ordered.append(sentence_case(slots["camera_motion"]) + ".")
            return " ".join(item.strip() for item in ordered if item).strip()

        if engine.startswith("pippit"):
            return self._generic_assemble(slots)

        return self._generic_assemble(slots)

    def optimize(self, prompt: str, engine: str | None = None) -> dict[str, Any]:
        canonical_engine = self.canonical_engine(engine)
        engine_config = self.get_engine_config(canonical_engine)
        normalized_prompt = normalize_text(prompt)
        extracted_prompt_params, prompt_wo_params = self._extract_param_candidates(
            normalized_prompt
        )
        params = dict(extracted_prompt_params)
        extracted_pippit_params: dict[str, Any] = {}
        if canonical_engine.startswith("pippit"):
            extracted_pippit_params, prompt_wo_params = self._extract_pippit_controls(
                prompt_wo_params
            )
            params = self._merge_params(params, extracted_pippit_params)
        prompt_no_lead, removed_text = self._remove_conversational_lead(prompt_wo_params)
        negatives, prompt_wo_negatives = self._extract_negative_requests(prompt_no_lead)
        slots = self.extract_slots(prompt_wo_negatives)
        if canonical_engine.startswith("pippit"):
            for key in PIPPIT_SLOT_KEYS:
                if key in params:
                    slots[key] = params[key]
        warnings: list[str] = []
        applied_rules: list[str] = []

        if removed_text:
            applied_rules.append("remove_politeness")
        if extracted_prompt_params or extracted_pippit_params:
            applied_rules.append("externalize_params")
        if extracted_pippit_params:
            applied_rules.append("externalize_pippit_controls")
        if negatives:
            applied_rules.append("normalize_negatives")
        self._apply_negative_rewrites(negatives, engine_config, params, slots, warnings)

        if canonical_engine == "pippit_agent" and "platform_mode" not in params:
            params["platform_mode"] = "agent"
        elif canonical_engine == "pippit_lite" and "platform_mode" not in params:
            params["platform_mode"] = "lite"
        elif canonical_engine == "pippit_sora2" and "platform_mode" not in params:
            params["platform_mode"] = "sora_2"
        elif canonical_engine == "pippit_veo31" and "platform_mode" not in params:
            params["platform_mode"] = "veo_3_1"

        audit_before = self.audit(prompt, canonical_engine)
        strategy = audit_before["rewrite_strategy"]

        if audit_before["dimension_scores"]["subject_clarity"] <= 2:
            if slots["subject"]:
                warnings.append(
                    "Subject remains weakly anchored after optimization."
                )
        if audit_before["dimension_scores"]["action_clarity"] <= 2:
            if slots["action"]:
                warnings.append(
                    "Action remains generic or lightly specified after optimization."
                )
        if (
            audit_before["dimension_scores"]["environment_context"] <= 2
            and not slots["environment"]
        ):
            warnings.append("Environment remains under-specified after optimization.")
        if (
            audit_before["dimension_scores"]["camera_definition"] <= 2
            and not slots["camera_shot"]
        ):
            warnings.append("Camera framing remains unspecified after optimization.")
        if audit_before["dimension_scores"]["motion_definition"] <= 2:
            if not slots["camera_motion"]:
                warnings.append("Motion layering remains under-specified after optimization.")
        if (
            audit_before["dimension_scores"]["style_definition"] <= 2
            and slots["style"].lower() == "cinematic"
        ):
            warnings.append(
                "Generic style word 'cinematic' remains weak without a more concrete look reference."
            )
        if (
            audit_before["dimension_scores"]["lighting_definition"] <= 2
            and not slots["lighting"]
        ):
            warnings.append("Lighting remains under-specified after optimization.")

        candidate_shots = self._split_into_candidate_shots(prompt_wo_negatives)
        if len(candidate_shots) > 1:
            applied_rules.append("split_multievent_prompt")
            warnings.append(
                "The original prompt was split into candidate shot beats. Review the optimized prompt before final render."
            )

        if not slots["subject"]:
            warnings.append(
                "Subject could not be extracted reliably. The optimized prompt may need manual subject anchoring."
            )
        if not slots["action"]:
            warnings.append(
                "Action could not be extracted reliably. The optimized prompt may be too static."
            )

        optimized_prompt = self._assemble_for_engine(
            canonical_engine, slots, candidate_shots
        )
        if canonical_engine != "openai_sora":
            optimized_prompt = normalize_text(optimized_prompt)
        else:
            optimized_prompt = optimized_prompt.strip()
        audit_after = self.audit(optimized_prompt, canonical_engine, external_params=params)

        retained_core = {
            key: value
            for key, value in slots.items()
            if key
            in {
                "subject",
                "action",
                "environment",
                "camera_shot",
                "camera_motion",
                "style",
                "lighting",
            }
            and value
        }

        if canonical_engine.startswith("pippit"):
            lower_original = normalized_prompt.lower()
            marketing_signal = any(
                term in lower_original
                for term in ["product", "promo", "campaign", "shop", "launch", "sale"]
            )
            if marketing_signal and not (
                params.get("target_audience") or params.get("promo_details")
            ):
                warnings.append(
                    "Pippit workflows usually benefit from explicit target audience or promo details in separate platform controls."
                )
            if params.get("source_urls"):
                warnings.append(
                    "Source URLs were moved to params for Pippit. Keep the prompt body focused on visual intent."
                )

        if canonical_engine == "adobe_firefly":
            limits = engine_config.get("hard_or_safe_limits", {})
            min_words = limits.get("min_words")
            if min_words and count_words(optimized_prompt) < min_words:
                warnings.append(
                    f"Firefly guidance suggests at least {min_words} words. The optimized prompt is shorter and may need more detail."
                )

        if canonical_engine == "luma_dream_machine":
            limits = engine_config.get("hard_or_safe_limits", {})
            max_chars = limits.get("max_characters")
            if max_chars and len(optimized_prompt) > max_chars:
                warnings.append(
                    "The optimized prompt exceeds Luma's documented safe maximum length."
                )

        return {
            "optimized_prompt": optimized_prompt,
            "engine": canonical_engine,
            "params": params,
            "removed_text": removed_text,
            "retained_core": retained_core,
            "applied_rules": unique_preserve_order(applied_rules),
            "rewrite_strategy": strategy,
            "warnings": warnings,
            "candidate_shots": candidate_shots if len(candidate_shots) > 1 else [],
            "audit_before": {
                "score": audit_before["score"],
                "status": audit_before["status"],
            },
            "audit_after": {
                "score": audit_after["score"],
                "status": audit_after["status"],
            },
        }

    def compose(
        self,
        engine: str | None = None,
        prompt: str | None = None,
        slot_overrides: dict[str, str] | None = None,
        param_overrides: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        canonical_engine = self.canonical_engine(engine)
        slots, params = self._seed_compose_state(prompt, canonical_engine)

        for key, value in (slot_overrides or {}).items():
            if key not in slots:
                continue
            if key == "audio":
                slots[key] = normalize_text(value)
            else:
                slots[key] = clean_fragment(value)

        params = self._merge_params(params, param_overrides or {})

        if canonical_engine.startswith("pippit"):
            for key in PIPPIT_SLOT_KEYS:
                value = slots.get(key, "")
                if value:
                    params[key] = value
                else:
                    params.pop(key, None)
            if params.get("source_urls") and not params.get("input_source"):
                params["input_source"] = "link"
            if not params.get("source_urls") and params.get("input_source") == "link":
                params.pop("input_source", None)
            self._apply_platform_mode_defaults(canonical_engine, params)

        composed_prompt = self._assemble_for_engine(canonical_engine, slots, [])
        if canonical_engine != "openai_sora":
            composed_prompt = normalize_text(composed_prompt)
        else:
            composed_prompt = composed_prompt.strip()

        audit_result = self.audit(
            composed_prompt,
            canonical_engine,
            external_params=params,
        )
        retained_core = {key: value for key, value in slots.items() if value}

        return {
            "prompt": composed_prompt,
            "engine": canonical_engine,
            "slots": retained_core,
            "params": params,
            "audit": {
                "score": audit_result["score"],
                "status": audit_result["status"],
            },
        }

    def describe_flow(self, engine: str | None = None) -> dict[str, Any]:
        canonical_engine = self.canonical_engine(engine)
        engine_config = self.get_engine_config(canonical_engine)
        flow = self.ruleset["agentic_flow"]
        mcp = self.ruleset["mcp_integration"]

        return {
            "engine": canonical_engine,
            "codex_role": flow["actors"]["codex"]["role"],
            "actors": flow["actors"],
            "stages": flow["stages"],
            "mcp": {
                "enabled_by_default": mcp["enabled_by_default"],
                "purpose": mcp["purpose"],
                "recommended_servers": mcp["recommended_servers"],
                "codex_usage_policy": mcp["codex_usage_policy"],
                "runtime_status": "not_connected_in_local_cli",
            },
            "engine_adapter_summary": {
                "prompt_style": engine_config.get("prompt_style"),
                "preferred_format": engine_config.get("preferred_format"),
                "supported_features": engine_config.get("supported_features", []),
            },
        }


def read_prompt_arg(args: argparse.Namespace) -> str:
    if args.prompt:
        return args.prompt
    if args.prompt_file:
        return Path(args.prompt_file).read_text(encoding="utf-8")
    raise SystemExit("Provide either --prompt or --prompt-file.")


def read_optional_prompt_arg(args: argparse.Namespace) -> str | None:
    if args.prompt:
        return args.prompt
    if args.prompt_file:
        return Path(args.prompt_file).read_text(encoding="utf-8")
    return None


def run_compose_interaction(
    system: VideoPromptSystem,
    args: argparse.Namespace,
    stream: TextIO | None = None,
) -> dict[str, Any]:
    prompt_stream = stream or sys.stderr
    canonical_engine = system.canonical_engine(args.engine)
    seed_prompt = read_optional_prompt_arg(args)
    slots, params = system._seed_compose_state(seed_prompt, canonical_engine)

    print(
        f"Compose prompt for engine: {canonical_engine}",
        file=prompt_stream,
    )
    if seed_prompt:
        print(
            "Press Enter to keep a detected value. Type '-' to clear an optional field.",
            file=prompt_stream,
        )
    else:
        print(
            "Fill the prompt components below. Type '-' to clear an optional field.",
            file=prompt_stream,
        )

    for field in compose_field_names(canonical_engine):
        slots[field] = prompt_for_compose_value(
            field,
            str(slots.get(field, "")),
            prompt_stream,
        )

    if canonical_engine.startswith("pippit"):
        source_urls = params.get("source_urls", [])
        current_source = source_urls[0] if source_urls else ""
        source_url = prompt_for_compose_value(
            "source_url",
            current_source,
            prompt_stream,
        )
        if source_url:
            params["source_urls"] = [source_url]
            params["input_source"] = "link"
        else:
            params.pop("source_urls", None)
            if params.get("input_source") == "link":
                params.pop("input_source", None)

    return system.compose(
        engine=canonical_engine,
        slot_overrides={key: str(value) for key, value in slots.items()},
        param_overrides=params,
    )


def add_prompt_command_args(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("--prompt", help="Prompt text to analyze.")
    subparser.add_argument("--prompt-file", help="Path to a file containing the prompt.")
    subparser.add_argument(
        "--engine",
        default="generic",
        help="Target engine, for example runway, veo, sora, firefly, or luma.",
    )
    subparser.add_argument(
        "--ruleset",
        default=str(
            Path(__file__).with_name("video-prompt-auditor-optimizer-ruleset.yaml")
        ),
        help="Path to the YAML ruleset.",
    )
    subparser.add_argument("--indent", type=int, default=2, help="JSON indentation.")
    subparser.add_argument(
        "--output",
        help="Write the command output to a file instead of stdout.",
    )


def render_cli_output(args: argparse.Namespace, payload: dict[str, Any]) -> str:
    if args.command == "optimize" and args.format == "prompt":
        return f"{payload['optimized_prompt']}\n"
    if args.command == "compose" and args.format == "prompt":
        return f"{payload['prompt']}\n"

    return f"{json.dumps(payload, indent=args.indent)}\n"


def write_cli_output(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    output_text = render_cli_output(args, payload)
    if args.output:
        Path(args.output).write_text(output_text, encoding="utf-8")
        return
    sys.stdout.write(output_text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit and optimize AI video prompts.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser("audit")
    add_prompt_command_args(audit_parser)

    optimize_parser = subparsers.add_parser("optimize")
    add_prompt_command_args(optimize_parser)
    optimize_parser.add_argument(
        "--format",
        choices=("prompt", "json"),
        default="prompt",
        help="Output a ready-to-use prompt string or the full JSON payload.",
    )

    compose_parser = subparsers.add_parser("compose")
    add_prompt_command_args(compose_parser)
    compose_parser.add_argument(
        "--format",
        choices=("prompt", "json"),
        default="prompt",
        help="Output the composed prompt string or the full JSON payload.",
    )

    flow_parser = subparsers.add_parser("flow")
    flow_parser.add_argument(
        "--engine",
        default="generic",
        help="Target engine, for example runway, veo, sora, firefly, or luma.",
    )
    flow_parser.add_argument(
        "--ruleset",
        default=str(
            Path(__file__).with_name("video-prompt-auditor-optimizer-ruleset.yaml")
        ),
        help="Path to the YAML ruleset.",
    )
    flow_parser.add_argument("--indent", type=int, default=2, help="JSON indentation.")
    flow_parser.add_argument(
        "--output",
        help="Write the command output to a file instead of stdout.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    system = VideoPromptSystem(Path(args.ruleset))

    try:
        if args.command == "flow":
            payload = system.describe_flow(args.engine)
        elif args.command == "compose":
            payload = run_compose_interaction(system, args)
        else:
            prompt = read_prompt_arg(args)
            if args.command == "audit":
                payload = system.audit(prompt, args.engine)
            else:
                payload = system.optimize(prompt, args.engine)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")

    write_cli_output(args, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

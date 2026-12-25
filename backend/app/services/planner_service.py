"""Local, deterministic natural-language trip planner.

The planner deliberately uses only the Ghumantey database and simple rule-based
preference extraction. It never requires the external AI service or a tunnel,
so guest searches keep working when the optional AI service is offline.
"""
from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.orm import Session

from app.models.destination import Destination
from app.models.destination_image import DestinationImage
from app.models.recommendation_log import RecommendationLog

logger = logging.getLogger("ghumantey.planner")

MODEL_VERSION = "ghumantey-local-planner-v1"

# =====================================================
# VOCABULARY
# =====================================================

MONTH_NAMES = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}

MONTH_LOOKUP = {
    "january": 1,
    "jan": 1,
    "february": 2,
    "feb": 2,
    "march": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "june": 6,
    "jun": 6,
    "july": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sept": 9,
    "sep": 9,
    "october": 10,
    "oct": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dec": 12,
}

SEASON_MONTHS = {
    "winter": 12,
    "spring": 3,
    "summer": 6,
    "monsoon": 7,
    "autumn": 10,
    "fall": 10,
}

NUMBER_WORDS = {
    "a": 1,
    "an": 1,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
}

NUMBER_PATTERN = (
    r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
)

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "for", "of", "to", "from", "in",
    "on", "at", "by", "with", "without", "about", "around", "near", "into",
    "over", "under", "below", "within", "above", "between", "through",
    "during", "until", "till", "after", "before", "this", "that", "these",
    "those", "my", "our", "your", "their", "his", "her", "its", "me", "us",
    "you", "we", "they", "i", "am", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "can", "could",
    "would", "should", "will", "shall", "may", "might", "must", "want",
    "wants", "wanted", "looking", "look", "find", "show", "give", "suggest",
    "recommend", "recommendation", "recommendations", "need", "please",
    "trip", "trips", "travel", "traveling", "travelling", "tour", "tours",
    "plan", "plans", "planner", "planning", "visit", "visits", "visiting",
    "place", "places", "destination", "destinations", "spot", "spots",
    "nepal", "nepali", "nepalese", "holiday", "holidays", "vacation",
    "best", "good", "great", "nice", "top", "some", "any", "all", "very",
    "really", "also", "only", "more", "less", "than", "up", "upto", "max",
    "maximum", "minimum", "min", "approx", "approximately", "limit", "budget",
    "price", "cost", "npr", "rs", "rupee", "rupees", "person", "people",
    "per", "solo", "couple", "friends", "group", "family", "kids", "children",
    "day", "days", "night", "nights", "week", "weeks", "weekend", "long",
    "month", "months", "year", "years", "region", "area", "part",
    "one", "two", "three", "four",
    "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
    "kg", "km", "hours", "hour", "short", "full", "half", "first", "time",
    "like", "love", "prefer", "preferred", "preference", "preferences",
}

STYLE_KEYWORDS: dict[str, list[str]] = {
    "adventure": [
        "adventure", "adventurous", "thrill", "thrilling", "extreme sports",
        "exciting",
    ],
    "nature": [
        "nature", "natural", "scenic", "outdoor", "outdoors", "wilderness",
        "green",
    ],
    "relaxation": [
        "relaxing", "relax", "relaxation", "peaceful", "peace", "calm",
        "quiet", "serene", "chill",
    ],
    "cultural": [
        "cultural", "culture", "heritage", "historic", "historical",
        "history", "traditional", "tradition", "architecture", "museum",
        "newari",
    ],
    "religious": [
        "religious", "religion", "pilgrimage", "spiritual", "temple",
        "temples", "temple visit", "temple tour", "monastery", "monasteries",
        "meditation", "meditate", "worship",
    ],
    "trekking": ["trekking", "trek", "treks", "hiking", "hike", "trail", "trails"],
    "family": ["family", "families", "kids", "children", "child friendly", "family friendly"],
    "wildlife": [
        "wildlife", "safari", "jungle", "jungle safari", "wildlife safari",
        "animal", "animals", "bird watching", "birding",
    ],
    "city": ["city", "urban", "town", "shopping", "bazaar", "market"],
    "village": [
        "village", "villages", "rural", "countryside", "homestay",
        "farm stay", "farming", "agriculture",
    ],
    "lake": ["lake", "lakes", "lakeside"],
    "hill": ["hill station", "hill stations", "hill", "hills", "sunrise", "viewpoint"],
    "budget": [
        "budget friendly", "budget trip", "cheap", "affordable", "low budget",
        "low cost", "backpacking", "backpacker",
    ],
    "luxury": [
        "luxury", "luxurious", "premium", "high end", "comfortable", "comfort",
    ],
}

STYLE_MATCH_TERMS: dict[str, list[str]] = {
    "adventure": [
        "adventure", "trekking", "trek", "paragliding", "rafting", "camping",
        "hiking", "thrill",
    ],
    "nature": [
        "nature", "lake", "lakeside", "waterfall", "hill station", "viewpoint",
        "national park", "forest", "river", "wildlife", "scenic", "grassland",
        "cave",
    ],
    "relaxation": [
        "lake", "lakeside", "nature", "viewpoint", "village", "homestay",
        "peaceful", "serene", "calm", "picnic",
    ],
    "cultural": [
        "cultural", "culture", "heritage", "historic", "historical", "museum",
        "architecture", "temple", "monastery", "village", "newari",
    ],
    "religious": [
        "religious", "pilgrimage", "temple", "monastery", "meditation",
        "prayer", "spiritual",
    ],
    "trekking": ["trekking", "trek", "hiking", "mountain", "camping", "trail"],
    "family": ["family", "park", "lake", "wildlife", "safari", "easy"],
    "wildlife": ["wildlife", "safari", "jungle", "national park", "bird watching"],
    "city": ["urban", "city", "bazaar", "market", "shopping", "heritage", "cultural"],
    "village": ["village", "rural", "farm", "homestay", "cultural", "farming"],
    "lake": ["lake", "lakeside", "boating"],
    "hill": ["hill station", "viewpoint", "sunrise", "sunset", "hiking"],
}

ACTIVITY_KEYWORDS: dict[str, list[str]] = {
    "trekking": ["trekking", "trek", "treks"],
    "hiking": ["hiking", "hike", "hikes"],
    "paragliding": ["paragliding", "paraglide"],
    "boating": ["boating", "boat ride", "boat rides", "boat"],
    "rafting": ["rafting", "white water rafting"],
    "camping": ["camping", "camp"],
    "safari": ["jungle safari", "wildlife safari", "safari"],
    "wildlife viewing": ["wildlife viewing", "wildlife watching", "wildlife"],
    "bird watching": ["bird watching", "birdwatching", "birding"],
    "photography": [
        "photography", "photograph", "photographs", "photo", "photos",
        "photogenic",
    ],
    "sightseeing": ["sightseeing", "sight seeing"],
    "pilgrimage": ["pilgrimage", "yatra"],
    "temple visit": [
        "temple visits", "temple visit", "temple tour", "visit temples",
        "temples", "temple",
    ],
    "meditation": ["meditation", "meditate", "prayer", "praying"],
    "local food": [
        "local cuisine tasting", "local cuisine", "local food", "food tour",
        "culinary", "cuisine", "food", "momo",
    ],
    "shopping": ["shopping", "shop", "bazaar", "market"],
    "village walk": [
        "village walks", "village walk", "village tour", "village homestay",
        "homestay experience", "homestay",
    ],
    "farm tour": ["farm tour", "farming tour", "farm visit", "farming"],
    "cultural performance": [
        "cultural performances", "cultural performance", "cultural show",
        "cultural tour", "community dance",
    ],
    "museum": ["museum visits", "museum visit", "museums", "museum"],
    "sunrise viewing": ["sunrise viewing", "sunrise", "sunset viewing", "sunset"],
    "picnic": ["picnicking", "picnic"],
    "fishing": ["fishing", "fish"],
    "canoeing": ["canoeing", "canoe", "jeep ride", "jeep"],
    "monastery tour": ["monastery tour", "monasteries", "monastery"],
    "nature walk": ["nature walks", "nature walk", "walking"],
    "lakeside walk": ["lakeside walk", "lakeside"],
    "architecture viewing": ["architecture viewing", "architecture"],
    "campfire": ["campfire", "bonfire"],
}

ACTIVITY_MATCH_TERMS: dict[str, list[str]] = {
    "trekking": ["trekking", "trek"],
    "hiking": ["hiking", "hike", "short hikes"],
    "paragliding": ["paragliding"],
    "boating": ["boating", "boat"],
    "rafting": ["rafting"],
    "camping": ["camping"],
    "safari": ["safari"],
    "wildlife viewing": ["wildlife viewing", "wildlife watching", "wildlife"],
    "bird watching": ["bird watching"],
    "photography": ["photography", "photo"],
    "sightseeing": ["sightseeing"],
    "pilgrimage": ["pilgrimage"],
    "temple visit": ["temple"],
    "meditation": ["meditation", "prayer"],
    "local food": ["local cuisine", "local food", "food", "cuisine"],
    "shopping": ["shopping", "market", "bazaar"],
    "village walk": [
        "village walk", "village tour", "village homestay",
        "homestay experience", "homestay",
    ],
    "farm tour": ["farm tour", "farming tour", "farming"],
    "cultural performance": [
        "cultural performance", "cultural tour", "cultural exploration",
    ],
    "museum": ["museum"],
    "sunrise viewing": ["sunrise", "sunset"],
    "picnic": ["picnic"],
    "fishing": ["fishing"],
    "canoeing": ["canoeing", "canoe", "jeep"],
    "monastery tour": ["monastery"],
    "nature walk": ["nature walk", "walking"],
    "lakeside walk": ["lakeside walk"],
    "architecture viewing": ["architecture"],
    "campfire": ["camping", "campfire"],
}

# City/travel-region names that locals and visitors use in queries,
# mapped to the matching district/province/region stored in our database.
REGION_ALIASES: dict[str, str] = {
    "pokhara": "Kaski",
    "lekhnath": "Kaski",
    "everest": "Solukhumbu",
    "everest base camp": "Solukhumbu",
    "ebc": "Solukhumbu",
    "khumbu": "Solukhumbu",
    "patan": "Lalitpur",
    "bhaktapur": "Bhaktapur",
    "langtang": "Rasuwa",
    "rara": "Mugu",
    "rara lake": "Mugu",
    "dolpo": "Dolpa",
    "upper dolpo": "Dolpa",
    "shey phoksundo": "Dolpa",
    "janakpur": "Dhanusha",
    "biratnagar": "Morang",
    "butwal": "Rupandehi",
    "bhairahawa": "Rupandehi",
    "birgunj": "Parsa",
    "kosi": "Koshi",
    "sudurpaschim": "Sudurpashchim",
    "far western": "Sudurpashchim",
    "far west": "Sudurpashchim",
    "madhes": "Madhesh",
}

GENERIC_REGIONS = {"hill", "mountain"}

SEASON_ABBREVIATIONS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


# =====================================================
# TEXT HELPERS
# =====================================================

def normalize_text(value: Any) -> str:
    """Lowercase text and strip punctuation while keeping word boundaries."""
    text = str(value or "").lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[-_/]", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _has_phrase(text: str, phrase: str) -> bool:
    phrase = normalize_text(phrase)
    if not phrase:
        return False
    return re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text) is not None


def _contains_any(text: str, terms: list[str]) -> bool:
    return any(_has_phrase(text, term) for term in terms)


# =====================================================
# PREFERENCE EXTRACTION
# =====================================================

@dataclass
class ExtractedQuery:
    budget_npr: int | None = None
    duration_days: int | None = None
    style: list[str] = field(default_factory=list)
    region: str | None = None
    activities: list[str] = field(default_factory=list)
    month: int | None = None
    month_name: str | None = None
    lexical_tokens: list[str] = field(default_factory=list)

    @property
    def has_preferences(self) -> bool:
        return bool(
            self.budget_npr is not None
            or self.duration_days is not None
            or self.style
            or self.region
            or self.activities
            or self.month is not None
        )

    def public_dict(self) -> dict[str, Any]:
        return {
            "budget_npr": self.budget_npr,
            "duration_days": self.duration_days,
            "style": list(self.style),
            "region": self.region,
            "activities": list(self.activities),
            "month": self.month,
            "month_name": self.month_name,
        }


BUDGET_PATTERNS = [
    re.compile(
        r"(?:under|below|less than|less then|within|max(?:imum)?|up to|upto)"
        r"\s+(?:npr|rs\.?|rupees?|₹)?\s*(\d+(?:\.\d+)?)\s*(k|thousand|lakh)?\b"
    ),
    re.compile(
        r"\b(?:budget|price|cost)\s*(?:of|is|around|about|under|below|max|:)?"
        r"\s*(?:npr|rs\.?|rupees?|₹)?\s*(\d+(?:\.\d+)?)\s*(k|thousand|lakh)?\b"
    ),
    re.compile(
        r"(?:npr|rs\.?|rupees?|₹)\s*(\d+(?:\.\d+)?)\s*(k|thousand|lakh)?\b"
    ),
    re.compile(
        r"\b(\d+(?:\.\d+)?)\s*(k|thousand|lakh)?\s*"
        r"(?:npr|rs\.?|rupees?|budget|max|limit)\b"
    ),
]


def _amount_value(number_text: str, suffix: str | None) -> int:
    value = float(number_text)
    suffix = (suffix or "").lower()
    if suffix in {"k", "thousand"}:
        value *= 1000
    elif suffix == "lakh":
        value *= 100000
    return int(round(value))


def extract_budget(raw_query: str) -> int | None:
    text = (raw_query or "").lower().replace(",", "")
    for pattern in BUDGET_PATTERNS:
        for match in pattern.finditer(text):
            rest = text[match.end():].lstrip()
            if re.match(r"^(?:day|days|night|nights|week|weeks|month|months|year|years)\b", rest):
                continue
            amount = _amount_value(match.group(1), match.group(2))
            if amount > 0:
                return amount
    return None


def _word_number(token: str) -> int | None:
    token = token.lower()
    if token.isdigit():
        return int(token)
    return NUMBER_WORDS.get(token)


def extract_duration(normalized: str) -> tuple[int | None, str | None]:
    if _has_phrase(normalized, "long weekend"):
        return 3, "long weekend"
    if _has_phrase(normalized, "weekend"):
        return 2, "weekend"
    if _has_phrase(normalized, "fortnight"):
        return 14, "fortnight"

    week_match = re.search(
        rf"\b({NUMBER_PATTERN})\s*(?:week|weeks)\b", normalized
    )
    if week_match:
        value = _word_number(week_match.group(1))
        if value:
            return value * 7, week_match.group(0)

    day_match = re.search(
        rf"\b({NUMBER_PATTERN})\s*(?:day|days)\b", normalized
    )
    if day_match:
        value = _word_number(day_match.group(1))
        if value:
            return value, day_match.group(0)

    night_match = re.search(
        rf"\b({NUMBER_PATTERN})\s*(?:night|nights)\b", normalized
    )
    if night_match:
        value = _word_number(night_match.group(1))
        if value:
            return value, night_match.group(0)

    if re.search(
        r"\b(?:day trip|day tour|one day trip|single day)\b", normalized
    ):
        return 1, "day trip"

    return None, None


def _may_is_a_month(normalized: str) -> bool:
    return bool(
        re.search(
            r"\b(?:in|during|for|by|next|this|until|till|from|of|early|late|mid)"
            r"\s+may\b",
            normalized,
        )
        or re.search(
            r"\bmay\s+(?:trip|travel|visit|vacation|holiday|month|trek|tour|\d{4})\b",
            normalized,
        )
    )


def extract_month(normalized: str) -> tuple[int | None, str | None, str | None]:
    phrases = sorted(MONTH_LOOKUP.items(), key=lambda item: len(item[0]), reverse=True)
    for phrase, month in phrases:
        if phrase == "may":
            if _may_is_a_month(normalized):
                return month, MONTH_NAMES[month], phrase
            continue
        if _has_phrase(normalized, phrase):
            return month, MONTH_NAMES[month], phrase

    for phrase in sorted(SEASON_MONTHS, key=len, reverse=True):
        if _has_phrase(normalized, phrase):
            month = SEASON_MONTHS[phrase]
            return month, MONTH_NAMES[month], phrase

    return None, None, None


def _build_region_candidates(destinations: list[Destination]) -> dict[str, tuple[str, int]]:
    """Map every known place phrase to its canonical stored region value."""
    districts: set[str] = set()
    provinces: set[str] = set()
    regions: set[str] = set()

    for destination in destinations:
        if destination.district:
            districts.add(destination.district.strip())
        if destination.province:
            provinces.add(destination.province.strip())
        if destination.region and normalize_text(destination.region) not in GENERIC_REGIONS:
            regions.add(destination.region.strip())

    candidates: dict[str, tuple[str, int]] = {}

    def add(phrase: str, canonical: str, priority: int) -> None:
        normalized_phrase = normalize_text(phrase)
        if not normalized_phrase:
            return
        existing = candidates.get(normalized_phrase)
        if existing is None or priority < existing[1]:
            candidates[normalized_phrase] = (canonical, priority)

    for name in districts:
        add(name, name, 0)
    for name in regions:
        add(name, name, 1)
    for name in provinces:
        add(name, name, 2)

    known_values = {
        normalize_text(value)
        for value in districts | provinces | regions
    }
    for phrase, canonical in REGION_ALIASES.items():
        if normalize_text(canonical) not in known_values:
            continue
        add(phrase, canonical, 0)

    return candidates


def extract_region(
    normalized: str,
    destinations: list[Destination],
) -> tuple[str | None, str | None]:
    candidates = _build_region_candidates(destinations)
    for phrase in sorted(candidates, key=lambda item: (-len(item), item)):
        if _has_phrase(normalized, phrase):
            canonical, _priority = candidates[phrase]
            return canonical, phrase
    return None, None


def _extract_keywords(
    normalized: str,
    keyword_map: dict[str, list[str]],
) -> tuple[list[str], list[str]]:
    """Match longest non-overlapping phrases so e.g. 'wildlife safari'
    does not also trigger a second generic 'wildlife' activity."""
    candidates: list[tuple[str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for canonical, keywords in keyword_map.items():
        for keyword in keywords:
            normalized_keyword = normalize_text(keyword)
            if not normalized_keyword:
                continue
            pair = (normalized_keyword, canonical)
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                candidates.append(pair)

    candidates.sort(key=lambda item: (-len(item[0]), item[0]))

    used_spans: list[tuple[int, int]] = []
    matched_canonicals: set[str] = set()
    consumed: list[str] = []

    for normalized_keyword, canonical in candidates:
        pattern = re.compile(
            rf"(?<!\w){re.escape(normalized_keyword)}(?!\w)"
        )
        for match in pattern.finditer(normalized):
            start, end = match.span()
            overlaps = any(
                not (end <= used_start or start >= used_end)
                for used_start, used_end in used_spans
            )
            if overlaps:
                continue
            used_spans.append((start, end))
            matched_canonicals.add(canonical)
            consumed.append(normalized_keyword)
            break

    matches = [
        canonical
        for canonical in keyword_map
        if canonical in matched_canonicals
    ]
    return matches, consumed


def extract_query_preferences(
    query: str,
    destinations: list[Destination],
) -> ExtractedQuery:
    raw_query = query or ""
    normalized = normalize_text(raw_query)
    consumed: list[str] = []

    budget_npr = extract_budget(raw_query)

    duration_days, duration_phrase = extract_duration(normalized)
    if duration_phrase:
        consumed.append(duration_phrase)

    month, month_name, month_phrase = extract_month(normalized)
    if month_phrase:
        consumed.append(month_phrase)

    region, region_phrase = extract_region(normalized, destinations)
    if region_phrase:
        consumed.append(region_phrase)

    style, style_phrases = _extract_keywords(normalized, STYLE_KEYWORDS)
    activities, activity_phrases = _extract_keywords(normalized, ACTIVITY_KEYWORDS)
    consumed.extend(style_phrases)
    consumed.extend(activity_phrases)

    remaining = normalized
    for phrase in sorted(set(consumed), key=len, reverse=True):
        remaining = re.sub(
            rf"(?<!\w){re.escape(phrase)}(?!\w)", " ", remaining
        )

    lexical_tokens: list[str] = []
    for token in re.findall(r"[a-z]+", remaining):
        if (
            len(token) >= 3
            and token not in STOPWORDS
            and token not in MONTH_LOOKUP
            and token not in SEASON_MONTHS
            and token not in lexical_tokens
        ):
            lexical_tokens.append(token)

    return ExtractedQuery(
        budget_npr=budget_npr,
        duration_days=duration_days,
        style=style,
        region=region,
        activities=activities,
        month=month,
        month_name=month_name,
        lexical_tokens=lexical_tokens,
    )


# =====================================================
# SEASON AND MATCHING HELPERS
# =====================================================

def _parse_season_months(best_season: str | None) -> set[int]:
    if not best_season:
        return set()
    lowered = str(best_season).lower()
    if (
        "all year" in lowered
        or "year-round" in lowered
        or "year round" in lowered
        or "allyear" in lowered
    ):
        return set(range(1, 13))

    months: set[int] = set()
    for chunk in re.split(r"[,;/]", lowered):
        tokens = re.findall(r"[a-z]+", chunk)
        found = [
            SEASON_ABBREVIATIONS[token[:3]]
            for token in tokens
            if token[:3] in SEASON_ABBREVIATIONS
        ]
        if len(found) >= 2:
            start, end = found[0], found[1]
            if start <= end:
                months.update(range(start, end + 1))
            else:
                months.update(range(start, 13))
                months.update(range(1, end + 1))
        elif found:
            months.add(found[0])
    return months


def _matches_region(destination: Destination, region: str | None) -> bool:
    if not region:
        return True
    region_normalized = normalize_text(region)
    return region_normalized in {
        normalize_text(destination.district),
        normalize_text(destination.province),
        normalize_text(destination.region),
    }


def _split_activities(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in str(value).split(",") if part.strip()]


def _style_matched(
    style: str,
    destination: Destination,
    style_haystack: str,
    budget_npr: int | None,
) -> bool:
    if style == "budget":
        if destination.estimated_budget_npr is None:
            return False
        threshold = min(3000, budget_npr) if budget_npr else 3000
        return destination.estimated_budget_npr <= threshold
    if style == "luxury":
        return (
            float(destination.average_rating or 0) >= 4.3
            and int(destination.estimated_budget_npr or 0) >= 3000
        )
    terms = STYLE_MATCH_TERMS.get(style, [style])
    return _contains_any(style_haystack, terms)


def _lexical_score(
    query_normalized: str,
    tokens: list[str],
    destination: Destination,
    category_haystack: str,
    activity_haystack: str,
    location_haystack: str,
    description_normalized: str,
) -> float:
    name = normalize_text(destination.destination_name)
    if name and _has_phrase(query_normalized, name):
        return 1.0 if query_normalized == name else 0.9

    score = 0.0
    name_tokens = set(re.findall(r"[a-z]+", name))
    for token in tokens:
        if token in name_tokens:
            score += 0.30
        elif _has_phrase(category_haystack, token):
            score += 0.10
        elif _has_phrase(activity_haystack, token):
            score += 0.12
        elif _has_phrase(location_haystack, token):
            score += 0.10
        elif _has_phrase(description_normalized, token):
            score += 0.05
    return min(score, 0.85)


def _passes_hard_filters(
    destination: Destination,
    prefs: ExtractedQuery,
) -> bool:
    if (
        prefs.budget_npr is not None
        and destination.estimated_budget_npr is not None
        and destination.estimated_budget_npr > prefs.budget_npr
    ):
        return False
    if (
        prefs.duration_days is not None
        and destination.average_duration_days is not None
        and destination.average_duration_days > prefs.duration_days
    ):
        return False
    if not _matches_region(destination, prefs.region):
        return False
    return True


def _score_destination(
    destination: Destination,
    query_normalized: str,
    prefs: ExtractedQuery,
) -> dict[str, Any]:
    rating = float(destination.average_rating or 0)
    popularity = float(destination.popularity_score or 0)
    quality = (
        min(rating / 5, 1.0) * 0.5
        + min(popularity / 100, 1.0) * 0.5
    )

    fields = [
        destination.destination_name,
        destination.district,
        destination.province,
        destination.region,
        destination.category,
        destination.travel_type,
        destination.activities_text,
        destination.description,
    ]
    style_haystack = normalize_text(" ".join(str(item or "") for item in fields))
    activity_haystack = normalize_text(
        " ".join(
            str(item or "")
            for item in [
                destination.activities_text,
                destination.travel_type,
                destination.description,
            ]
        )
    )
    location_haystack = normalize_text(
        " ".join(
            str(item or "")
            for item in [
                destination.district,
                destination.province,
                destination.region,
            ]
        )
    )
    category_haystack = normalize_text(
        " ".join(
            str(item or "")
            for item in [destination.category, destination.travel_type]
        )
    )
    description_normalized = normalize_text(destination.description)

    reasons: list[str] = []

    # 1. General quality (0..1)
    score = 0.18 * quality

    # 2. Region match (hard filter already applied)
    if prefs.region:
        score += 0.08
        reasons.append(f"In {prefs.region}")

    # 3. Travel style (0..1 ratio across requested styles)
    if prefs.style:
        matched_styles = [
            style
            for style in prefs.style
            if _style_matched(style, destination, style_haystack, prefs.budget_npr)
        ]
        score += 0.18 * (len(matched_styles) / len(prefs.style))
        for style in matched_styles[:3]:
            if style == "budget":
                reasons.append("Budget-friendly option")
            elif style == "luxury":
                reasons.append("Comfortable, highly rated option")
            else:
                reasons.append(f"Matches style: {style}")

    # 4. Activities (0..1 ratio across requested activities)
    if prefs.activities:
        matched_activities = [
            activity
            for activity in prefs.activities
            if _contains_any(
                activity_haystack,
                ACTIVITY_MATCH_TERMS.get(activity, [activity]),
            )
        ]
        score += 0.18 * (len(matched_activities) / len(prefs.activities))
        for activity in matched_activities[:3]:
            reasons.append(f"Activity match: {activity}")

    # 5. Month / best season (soft preference)
    season_months = _parse_season_months(destination.best_season)
    if prefs.month is not None and prefs.month in season_months:
        score += 0.10
        reasons.append(f"Good season in {prefs.month_name or MONTH_NAMES[prefs.month]}")

    # 6. Specific query words / destination name (0..1)
    lexical = _lexical_score(
        query_normalized,
        prefs.lexical_tokens,
        destination,
        category_haystack,
        activity_haystack,
        location_haystack,
        description_normalized,
    )
    if lexical > 0:
        score += 0.28 * lexical
        if lexical >= 0.9:
            reasons.append("Matches destination name")

    # Helpful constraint reasons.
    if prefs.budget_npr is not None:
        reasons.insert(0, f"Within NPR {prefs.budget_npr:,} budget")
    if prefs.duration_days is not None:
        reasons.insert(0, f"Fits a {prefs.duration_days}-day trip")

    return {
        "destination": destination,
        "raw_score": score,
        "lexical": lexical,
        "reasons": reasons[:6],
    }


# =====================================================
# PUBLIC PLANNER
# =====================================================

def _response(
    *,
    query: str,
    preferences: dict[str, Any],
    results: list[dict[str, Any]],
    message: str,
    response_type: str,
    started: float,
) -> dict[str, Any]:
    return {
        "query": query,
        "preferences": preferences,
        "results": results,
        "message": message,
        "response_type": response_type,
        "model_version": MODEL_VERSION,
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
    }


def _load_image_map(db: Session, destination_ids: list[int]) -> dict[int, str]:
    if not destination_ids:
        return {}
    rows = (
        db.query(DestinationImage)
        .filter(DestinationImage.destination_id.in_(destination_ids))
        .order_by(DestinationImage.image_id.asc())
        .all()
    )
    image_map: dict[int, str] = {}
    for row in rows:
        if row.destination_id not in image_map and row.image_url:
            image_map[row.destination_id] = row.image_url
    return image_map


def _to_result(
    item: dict[str, Any],
    image_map: dict[int, str],
    popular_fallback: bool = False,
) -> dict[str, Any]:
    destination: Destination = item["destination"]
    reasons = list(item["reasons"])
    if popular_fallback and not reasons:
        reasons = ["Popular choice"]
    return {
        "destination_id": destination.destination_id,
        "destination_name": destination.destination_name,
        "province": destination.province,
        "district": destination.district,
        "region": destination.region,
        "category": destination.category,
        "travel_type": destination.travel_type,
        "activities": _split_activities(destination.activities_text),
        "best_season": destination.best_season,
        "estimated_budget_npr": destination.estimated_budget_npr,
        "average_duration_days": destination.average_duration_days,
        "difficulty_level": destination.difficulty_level,
        "family_friendly": destination.family_friendly,
        "average_rating": (
            float(destination.average_rating)
            if destination.average_rating is not None
            else None
        ),
        "review_count": destination.review_count,
        "popularity_score": (
            float(destination.popularity_score)
            if destination.popularity_score is not None
            else None
        ),
        "description": destination.description,
        "image_url": image_map.get(destination.destination_id),
        "score": round(float(item["raw_score"]), 4),
        "reasons": reasons,
    }


def _no_match_message(prefs: ExtractedQuery) -> str:
    constraints: list[str] = []
    if prefs.budget_npr is not None:
        constraints.append(f"budget NPR {prefs.budget_npr:,}")
    if prefs.duration_days is not None:
        constraints.append(f"{prefs.duration_days}-day duration")
    if prefs.region:
        constraints.append(f"region {prefs.region}")
    joined = ", ".join(constraints) if constraints else "your preferences"
    return (
        f"No destinations match all of these constraints: {joined}. "
        "Try increasing your budget or duration, choosing a wider region, "
        "or removing one filter."
    )


def plan_trip(
    db: Session,
    query: str,
    top_k: int = 5,
) -> dict[str, Any]:
    started = time.perf_counter()
    query_text = (query or "").strip()

    if not query_text:
        return _response(
            query="",
            preferences=ExtractedQuery().public_dict(),
            results=[],
            message=(
                "Please describe your trip, for example: "
                "'a 3-day cultural trip in Kathmandu Valley under NPR 10,000 in October'."
            ),
            response_type="empty_query",
            started=started,
        )

    destinations = db.query(Destination).all()
    if not destinations:
        return _response(
            query=query_text,
            preferences=ExtractedQuery().public_dict(),
            results=[],
            message="No destinations are available yet. Please check back soon.",
            response_type="no_data",
            started=started,
        )

    prefs = extract_query_preferences(query_text, destinations)
    query_normalized = normalize_text(query_text)

    scored: list[dict[str, Any]] = []
    for destination in destinations:
        if not _passes_hard_filters(destination, prefs):
            continue
        scored.append(
            _score_destination(destination, query_normalized, prefs)
        )

    if not scored:
        return _response(
            query=query_text,
            preferences=prefs.public_dict(),
            results=[],
            message=_no_match_message(prefs),
            response_type="no_matches",
            started=started,
        )

    scored.sort(
        key=lambda item: (
            -item["raw_score"],
            -float(item["destination"].average_rating or 0),
            -int(item["destination"].review_count or 0),
            -float(item["destination"].popularity_score or 0),
            int(item["destination"].destination_id),
        )
    )

    has_lexical_match = any(item["lexical"] > 0 for item in scored)
    popular_fallback = not prefs.has_preferences and not has_lexical_match

    selected = scored[:top_k]
    image_map = _load_image_map(
        db,
        [item["destination"].destination_id for item in selected],
    )
    results = [
        _to_result(item, image_map, popular_fallback=popular_fallback)
        for item in selected
    ]

    if popular_fallback:
        response_type = "popular_fallback"
        message = (
            "I could not find specific preferences in that request, so here "
            "are some popular destinations. Try adding a budget, month, region, "
            "activity, or travel style."
        )
    else:
        response_type = "recommendation"
        message = (
            f"Found {len(results)} destination"
            f"{'' if len(results) == 1 else 's'} matching your trip preferences."
        )

    return _response(
        query=query_text,
        preferences=prefs.public_dict(),
        results=results,
        message=message,
        response_type=response_type,
        started=started,
    )


# =====================================================
# LOGGING
# =====================================================

def log_planner_request(
    db: Session,
    *,
    query_text: str,
    preferences: dict[str, Any],
    destination_ids: list[int],
    model_version: str,
    response_type: str,
    latency_ms: float,
    user_id: int | None = None,
) -> int | None:
    """Store every planner call; logging failure never breaks the response."""
    log = RecommendationLog(
        user_id=user_id,
        query_text=(query_text or "")[:500],
        preferences=preferences,
        destination_ids=destination_ids,
        model_version=model_version,
        response_type=response_type,
        latency_ms=latency_ms,
    )
    db.add(log)
    try:
        db.commit()
        db.refresh(log)
        return log.log_id
    except Exception:
        db.rollback()
        logger.exception("planner_log_failed")
        return None

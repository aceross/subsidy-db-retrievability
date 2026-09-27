"""Dependency-free rules and checks for the subsidy retrieval audit.

The query rules (Q2 comparison, Q3 and S2 shortening), the strict date parser, the
mapping from recorded fields to analysis statuses, the completion logic, the Wilson
interval and the paired comparison all live here, so the register builder, the
sample draw, the outcome export and the tests share one implementation.
"""
from __future__ import annotations

import math
import re
import unicodedata
from datetime import date
from typing import Mapping, Sequence

Z95 = 1.959963984540054
STATUSES = {"Y", "N", "NA", "UNSUPPORTED", "ERROR", "AMBIGUOUS", "NOT_RUN"}
OUTCOMES = ("Found p1", "Found p2-5", "Not found in cap", "Technical error", "Ambiguous target")
APPLICABILITY = ("Applicable", "NA")
SUPPORT = ("Supported", "Unsupported", "Pending preflight")
CAPS = ("page1", "within5")


def normalised_name(value: str) -> str:
    """Q2 applicability only: preserve punctuation, legal suffixes and '&'."""
    if not isinstance(value, str):
        raise TypeError("A name must be a string")
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def same_query(left: str, right: str) -> bool:
    return normalised_name(left) == normalised_name(right)


def shorten_award_name(value: str) -> str:
    """Q3 composite transformation; not an identity-resolution function."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A non-empty recorded name is required")
    result = " ".join(value.split())
    result = re.sub(r"^\d+\s*-\s*", "", result)
    # Repeatedly strip only the declared terminal components; retain internal brackets.
    previous = None
    while previous != result:
        previous = result
        result = re.sub(r"\s+\(UK\)$", "", result, flags=re.IGNORECASE).strip()
        result = re.sub(r"\s+(?:LTD\.?|LIMITED|PLC\.?)$", "", result,
                        flags=re.IGNORECASE).strip()
    result = " ".join(result.replace("&", " and ").split())
    if not result:
        raise ValueError("Normalisation removed the whole name")
    return result


def shorten_scheme_name(value: str) -> str:
    """S2 rule: drop bracketed text, years and the words 'subsidy scheme' or 'scheme'.

    Everything else, including other punctuation, is kept.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A non-empty scheme name is required")
    result = " ".join(value.split())
    result = re.sub(r"\s*\([^()]*\)", "", result)
    result = re.sub(r"\s*\b(?:19|20)\d{2}(?:\s*[-/–]\s*(?:19|20)?\d{2,4})?\b", "", result)
    result = re.sub(r"\s*\bsubsidy\s+scheme\b", "", result, flags=re.IGNORECASE)
    result = re.sub(r"\s*\bscheme\b", "", result, flags=re.IGNORECASE)
    result = re.sub(r"\s+([,:;])", r"\1", " ".join(result.split())).strip(" -–:,;")
    if not result:
        raise ValueError("The S2 rule removed the whole name")
    return result


def is_contiguous_name_query(name: str, query: str) -> bool:
    """Literal partial-name rule; does not simulate the service's search engine."""
    q = normalised_name(query)
    return bool(q) and q in normalised_name(name)


def is_verbatim_phrase(text: str, phrase: str) -> bool:
    """Q5 source rule: the phrase appears in the source exactly as written."""
    return bool(phrase) and phrase in " ".join(text.split())


def wilson_interval(hits: int, n: int, z: float = Z95) -> tuple[float, float] | None:
    if type(hits) is not int or type(n) is not int:
        raise TypeError("Counts must be integers, not booleans or floats")
    if n < 0 or hits < 0 or hits > n:
        raise ValueError("Require 0 <= hits <= n")
    if not math.isfinite(z) or z <= 0:
        raise ValueError("z must be finite and positive")
    if n == 0:
        return None
    p = hits / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, centre - radius), min(1.0, centre + radius)


def checked_status(value: str | None) -> str:
    if value is None or value == "":
        return "NOT_RUN"
    if value not in STATUSES:
        raise ValueError(f"Unknown status: {value!r}")
    return value


def observation_status(applicability: str, support: str, outcome: str | None, cap: str = "page1") -> str:
    """Map the recorded applicability, route support and outcome to one analysis status.

    A technical error or ambiguous target never becomes a miss, and nothing unrun
    becomes negative. Invalid combinations raise instead of being coerced.
    """
    outcome = outcome or ""
    if applicability not in APPLICABILITY:
        raise ValueError(f"Unknown applicability: {applicability!r}")
    if support not in SUPPORT:
        raise ValueError(f"Unknown route support: {support!r}")
    if outcome and outcome not in OUTCOMES:
        raise ValueError(f"Unknown outcome: {outcome!r}")
    if cap not in CAPS:
        raise ValueError(f"Unknown cap: {cap!r}")
    if applicability == "NA" or support != "Supported":
        if outcome:
            raise ValueError("An outcome was recorded for a query that is not applicable or not supported")
        return "NA" if applicability == "NA" else ("UNSUPPORTED" if support == "Unsupported" else "NOT_RUN")
    if not outcome:
        return "NOT_RUN"
    if outcome == "Found p1" or (outcome == "Found p2-5" and cap == "within5"):
        return "Y"
    if outcome in ("Found p2-5", "Not found in cap"):
        return "N"
    return "ERROR" if outcome == "Technical error" else "AMBIGUOUS"


def observation_problems(obs: Mapping[str, object]) -> list[str]:
    """Evidence rules for one recorded observation; an empty list means it is complete.

    Keys: outcome, page_found, rank, total_results, pages_inspected, page_size,
    ordering, observed_at, evidence (a list of references).
    """
    outcome = obs.get("outcome") or ""
    if not outcome:
        return []
    problems = []
    if not obs.get("observed_at"):
        problems.append("no observation time")
    if not obs.get("evidence"):
        problems.append("no evidence reference")
    if outcome in ("Technical error", "Ambiguous target"):
        return problems
    if obs.get("page_size") in (None, "") or not obs.get("ordering"):
        problems.append("page size and ordering must be recorded")
    page, rank = obs.get("page_found"), obs.get("rank")
    if outcome == "Found p1" and page != 1:
        problems.append("a page-1 hit must record page 1")
    if outcome == "Found p2-5" and not (isinstance(page, int) and 2 <= page <= 5):
        problems.append("a hit on pages 2-5 must record a page from 2 to 5")
    if outcome.startswith("Found") and rank in (None, ""):
        problems.append("a hit must record its global rank")
    if outcome == "Not found in cap":
        pages, total, size = obs.get("pages_inspected"), obs.get("total_results"), obs.get("page_size")
        if not isinstance(pages, int) or not 1 <= pages <= 5:
            problems.append("a negative must record 1 to 5 pages inspected")
        elif pages < 5 and not (isinstance(total, int) and isinstance(size, int) and total <= pages * size):
            problems.append("fewer than five pages inspected, but the results did not end")
        if isinstance(pages, int) and len(obs.get("evidence") or []) < pages:
            problems.append("each inspected results page needs its own evidence reference")
    return problems


def found_by_any(statuses: Sequence[str | None]) -> str:
    """Final battery status. NOT_RUN must never become a negative observation.

    UNSUPPORTED counts as unsuccessful only for this operational any-task measure.
    It must be excluded from a conditional search-engine retrieval denominator.
    ERROR and AMBIGUOUS remain unresolved unless another query is a known success.
    """
    if not statuses:
        raise ValueError("The expected battery must be supplied")
    values = [checked_status(v) for v in statuses]
    if "NOT_RUN" in values:
        return "INCOMPLETE"
    if "Y" in values:
        return "Y"
    if "ERROR" in values or "AMBIGUOUS" in values:
        return "UNRESOLVED"
    if "N" in values or "UNSUPPORTED" in values:
        return "N"
    return "NA"


def query_summary(statuses: Sequence[str | None], *, final: bool = True) -> dict:
    """Counts and a conditional rate, never an unexplained changing denominator.

    The caller supplies main records only, separately for each stratum/query.
    'Applicable' excludes NA. Unsupported and unresolved counts remain visible.
    """
    values = [checked_status(v) for v in statuses]
    counts = {s: values.count(s) for s in sorted(STATUSES)}
    if final and counts["NOT_RUN"]:
        raise ValueError("Cannot issue a final summary with unrun observations")
    observed = counts["Y"] + counts["N"]
    applicable = len(values) - counts["NA"]
    unresolved = counts["ERROR"] + counts["AMBIGUOUS"]
    # UNSUPPORTED is a resolved route limitation. ERROR/AMBIGUOUS are not valid responses.
    supported = observed + unresolved
    return {
        "sampled": len(values), "applicable": applicable,
        "supported": supported, "observed": observed,
        "unsupported": counts["UNSUPPORTED"], "unresolved": unresolved,
        "not_run": counts["NOT_RUN"], "hits": counts["Y"],
        "conditional_rate": counts["Y"] / observed if observed else None,
        "wilson": wilson_interval(counts["Y"], observed),
        "support_coverage": supported / applicable if applicable and not counts["NOT_RUN"] else None,
    }


def paired_counts(exact: Mapping[str, str], alternative: Mapping[str, str]) -> dict:
    """Paired descriptive comparison: alternative minus exact, no hypothesis test.

    Apply the identity-link and role/stratum eligibility rules BEFORE calling.
    Neither this function nor normalised_name establishes that two names are aliases.
    """
    if set(exact) != set(alternative):
        raise ValueError("Both maps must contain the same expected record IDs")
    cells = {"both": 0, "exact_only": 0, "alternative_only": 0, "neither": 0}
    excluded = []
    for rid in sorted(exact):
        a, b = checked_status(exact[rid]), checked_status(alternative[rid])
        if "NOT_RUN" in (a, b):
            raise ValueError(f"Unrun paired observation: {rid}")
        if a not in {"Y", "N"} or b not in {"Y", "N"}:
            excluded.append(rid)
            continue
        key = {("Y", "Y"): "both", ("Y", "N"): "exact_only",
               ("N", "Y"): "alternative_only", ("N", "N"): "neither"}[(a, b)]
        cells[key] += 1
    n = sum(cells.values())
    return {**cells, "n": n, "excluded_ids": excluded,
            "difference": (cells["alternative_only"] - cells["exact_only"]) / n if n else None}


MONTHS = {name.casefold(): i for i, name in enumerate(
    ("January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"), start=1)}


def parse_frame_date(value: str) -> date:
    """Strict, locale-independent parser for observed export formats.

    The optional displayed time is validated then ignored for date-only eligibility.
    This deliberately does not infer timezones or legal deadline dates.
    """
    if not isinstance(value, str):
        raise TypeError("Preserve the original date as a string")
    s = " ".join(value.split())
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return date.fromisoformat(s)
    match = re.fullmatch(r"(\d{1,2}) ([A-Za-z]+) (\d{4})(?: (\d{2}):(\d{2}):(\d{2}))?", s)
    if not match:
        raise ValueError(f"Unrecognised or missing date: {value!r}")
    day, month, year, hh, mm, ss = match.groups()
    if hh is not None and not (0 <= int(hh) < 24 and 0 <= int(mm) < 60 and 0 <= int(ss) < 60):
        raise ValueError(f"Invalid displayed time: {value!r}")
    month_num = MONTHS.get(month.casefold())
    if month_num is None:
        raise ValueError(f"Unrecognised English month: {month!r}")
    return date(int(year), month_num, int(day))

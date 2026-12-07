"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

_TRACKING_KEYS = {"fbclid", "gclid"}
_TRACKING_PREFIXES = ("utm_",)


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip().casefold()
    return CITY_ALIASES.get(c, c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    query = [
        (k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k.casefold() not in _TRACKING_KEYS
        and not k.casefold().startswith(_TRACKING_PREFIXES)
    ]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(),
                       parts.path.rstrip("/") or "/", urlencode(query), ""))


def dedupe(jobs):
    """Remove duplicate posts by normalized company/title/city and canonical URL."""
    seen, out = set(), []
    for j in jobs:
        company = j.get("company", "").strip().casefold()
        title = j.get("title", "").strip().casefold()
        city = normalize_city(j.get("city", ""))
        # Identity fields define duplicate posts; URL tracking parameters are irrelevant.
        key = (company, title, city)
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"]))
            for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by normalized city and title substring; newest postings first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)
    ]
    if city and city.strip():
        wanted_city = normalize_city(city)
        results = [j for j in results if normalize_city(j.get("city", "")) == wanted_city]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().casefold()
        results = [j for j in results if needle in j.get("title", "").casefold()]
    return sorted(results, key=lambda j: j.get("posted_on", ""), reverse=True)

Fixed case-sensitive city aliases, range parsing, and duplicate detection.
City matching now normalizes case and known aliases.
Experience ranges use the minimum accepted years.
Duplicate keys normalize company/title/city and strip URL tracking parameters.
Added search() with city, title substring, fresher filter, and newest-first sorting.
Added a standard-library HTTP server at GET /jobs with city and q query parameters.
Kept the starter's data and tests unchanged; no external web framework added.

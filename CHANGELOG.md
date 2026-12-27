# Changelog
All notable changes to this project will be documented in this file.
=========

## [1.8.0] - 2026-12-27

- chore: Remove `psycopg2-binary` and `pytz` from runtime dependencies. The library does not use them; if your project does, add them to its own dependencies
- chore: Update locked dependencies and test against SQLAlchemy 2.1


## [1.7.0] - 2026-12-27

These fixes change the output of some existing calls.

- fix: Models in a mixed list or relationship no longer affect each other's `serialize_only` and `serialize_rules`. Fields hidden or exposed by a sibling's rules may appear or disappear
- fix: `serialize_collection` uses the options of each item's model (formats, `serialize_columns`, etc.) instead of the first item's
- fix: Apply a model's `serialize_columns` when it is nested, including to its JSON columns and to related models that do not define the same key
- fix: Passing `serialize_columns` to `to_dict()` or `serialize_collection()` overrides matching keys only and no longer drops the model's other serializers
- fix: Rules match keys that contain hyphens, e.g. `-meta.api-key`. Only the leading `-` marks a negative rule; hyphens elsewhere are no longer removed
- fix: `serialize_collection` applies `only` and `rules` to every item when they are passed as iterators
- fix: `serialize_collection` raises `TypeError` for unknown arguments and extra positional ones instead of ignoring them
- fix: `serialize_collection` skips items that cannot be serialized instead of returning an internal placeholder
- docs: Warn against passing user input to `only` and `rules`
- chore: Remove `setuptools` from runtime dependencies, require `setuptools>=84.1.0` for building
- chore: Update locked test dependencies with known vulnerabilities (`certifi`, `idna`, `urllib3`)


## [1.6.2] - 2026-01-13

- fix: Improve performance up to 50%


## [1.6.1] - 2026-01-01

- fix: Typos & codestyle
- test: Add comprehensive tests for complex cases
- chore: Publish patch built with sources.


## [1.6.0] - 2025-12-30

- Improve the test coverage. Add error handling tests
- Performance tests
- Include callables with default args in serialization
- Support of SQLAlchemy 2.0 syntax


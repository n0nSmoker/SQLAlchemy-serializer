import pytest

from sqlalchemy_serializer.lib.schema import Rule
from sqlalchemy_serializer.serializer import Serializer


@pytest.mark.parametrize(
    "text, keys, is_negative",
    [
        ("simple", ["simple"], False),
        ("double.rule", ["double", "rule"], False),
        ("-negative", ["negative"], True),
        ("-negative.rule", ["negative", "rule"], True),
        ("with-hyphen", ["with-hyphen"], False),
        ("some.with-hyphen.key", ["some", "with-hyphen", "key"], False),
        ("-with-hyphen", ["with-hyphen"], True),
        ("-some.with-two-hyphens", ["some", "with-two-hyphens"], True),
        ("--leading", ["-leading"], True),
    ],
)
def test_rule(text, keys, is_negative):
    rule = Rule(text)
    assert rule.keys == keys
    assert rule.is_negative == is_negative
    assert str(rule) == text


@pytest.mark.parametrize(
    "only, rules, expected",
    [
        ((), ("-meta.api-key",), {"id": 1, "meta": {"apikey": "B", "name": "C"}}),
        (("meta.api-key",), (), {"meta": {"api-key": "A"}}),
        ((), ("-meta.apikey",), {"id": 1, "meta": {"api-key": "A", "name": "C"}}),
    ],
)
def test_rules_match_keys_with_hyphens(only, rules, expected):
    data = {"id": 1, "meta": {"api-key": "A", "apikey": "B", "name": "C"}}
    assert Serializer()(data, only=only, extend=rules) == expected

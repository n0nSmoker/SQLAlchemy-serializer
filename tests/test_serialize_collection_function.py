import inspect

import pytest

from sqlalchemy_serializer.serializer import SerializerMixin, serialize_collection

from .models import FlatModel, RecursiveModel


def test_serialize_collection__success(get_instance):
    num = 3
    iterable = [get_instance(FlatModel) for _ in range(num)]
    result = serialize_collection(iterable, only=("id",))
    assert isinstance(result, list)
    assert len(result) == num
    assert all(list(item.keys()) == ["id"] for item in result)


@pytest.mark.parametrize("make", [tuple, list, iter])
def test_only_and_rules_apply_to_every_item(make):
    items = [RecursiveModel(id=i, name="raw") for i in range(3)]

    only = serialize_collection(items, only=make(["id"]))
    rules = serialize_collection(items, rules=make(["-name"]))

    assert only == [{"id": i} for i in range(3)]
    assert len(rules) == len(items)
    assert all("id" in item and "name" not in item for item in rules)


def test_only_and_rules_are_accepted_as_positional():
    items = [RecursiveModel(id=1, name="raw")]
    assert serialize_collection(items, ("id", "name"), ("-name",)) == [
        items[0].to_dict(("id", "name"), ("-name",))
    ]


@pytest.mark.parametrize("has_items", [True, False])
def test_unknown_arguments_are_rejected(has_items):
    items = [RecursiveModel(id=1, name="raw")] if has_items else []
    with pytest.raises(TypeError):
        serialize_collection(items, rule=("-name",))
    with pytest.raises(TypeError):
        serialize_collection(items, (), (), "%Y")


def test_accepts_same_options_as_to_dict():
    to_dict = set(inspect.signature(SerializerMixin.to_dict).parameters) - {"self"}
    collection = set(inspect.signature(serialize_collection).parameters) - {"iterable"}
    assert collection == to_dict


def test_unserializable_and_excluded_items_are_skipped():
    items = [RecursiveModel(id=1, name="raw"), object(), None]
    data = serialize_collection(items, only=("id",), exclude_values=(None,))
    assert data == [{"id": 1}]

from sqlalchemy_serializer.serializer import Serializer, serialize_collection

from .models import FlatModel, NestedModel


def test_mixed_list_keeps_each_model_serialize_only(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    flat.serialize_only = ("id", "string")
    nested.serialize_only = ("id",)

    data = Serializer()([flat, nested])

    assert data[0]["string"] == flat.string
    assert "string" not in data[1]
    assert data[1] == {"id": nested.id}


def test_mixed_list_order_does_not_hide_later_fields(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    nested.serialize_only = ("id",)
    flat.serialize_only = ("id", "string")

    data = Serializer()([nested, flat])

    assert data[0] == {"id": nested.id}
    assert data[1]["string"] == flat.string
    assert data[1]["id"] == flat.id


def test_mixed_list_keeps_each_model_serialize_rules(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    flat.serialize_rules = ("-string",)
    nested.serialize_rules = ()

    data = Serializer()([flat, nested])

    assert "string" not in data[0]
    assert data[1]["string"] == nested.string


def test_model_without_rules_keeps_fields_after_restricted_sibling(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    flat.serialize_only = ("id",)

    data = Serializer()([flat, nested])

    assert data[0] == {"id": flat.id}
    assert data[1]["string"] == nested.string


def test_nested_relation_uses_related_model_serialize_columns(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    nested.model = flat
    flat.serialize_columns = {"string": lambda v: "***" if v else None}

    data = nested.to_dict()

    assert data["model"]["string"] == "***"
    assert flat.to_dict()["string"] == "***"


def test_call_serialize_columns_override_related_model(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    nested.model = flat
    flat.serialize_columns = {"string": lambda v: "***" if v else None}

    data = nested.to_dict(serialize_columns={"string": lambda _: "CALL"})

    assert data["string"] == "CALL"
    assert data["model"]["string"] == "CALL"


def test_partial_call_keeps_root_model_serialize_columns(get_instance):
    flat = get_instance(FlatModel)
    flat.serialize_columns = {
        "id": lambda v: f"ID_{v}",
        "string": lambda _: "MASKED",
    }

    data = flat.to_dict(serialize_columns={"id": str})

    assert data["id"] == str(flat.id)
    assert data["string"] == "MASKED"


def test_partial_call_keeps_nested_model_serialize_columns(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel, model_id=flat.id)
    nested.model = flat
    flat.serialize_columns = {"string": lambda _: "MASKED"}

    data = nested.to_dict(serialize_columns={"id": str})

    assert data["id"] == str(nested.id)
    assert data["model"]["string"] == "MASKED"


def test_serialize_collection_uses_each_item_serialize_columns(get_instance):
    nested = get_instance(NestedModel)
    flat = get_instance(FlatModel)
    flat.serialize_columns = {"string": lambda _: "MASKED"}

    data = serialize_collection([nested, flat])

    assert data[0]["string"] == nested.string
    assert data[1]["string"] == "MASKED"


def test_serialize_collection_mixed_order_masks_when_model_is_first(get_instance):
    flat = get_instance(FlatModel)
    nested = get_instance(NestedModel)
    flat.serialize_columns = {"string": lambda _: "MASKED"}

    data = serialize_collection([flat, nested])

    assert data[0]["string"] == "MASKED"
    assert data[1]["string"] == nested.string


def test_serialize_collection_respects_instance_serialize_columns(get_instance):
    first = get_instance(FlatModel)
    second = get_instance(FlatModel)
    second.serialize_columns = {"string": lambda _: "INSTANCE"}

    data = serialize_collection([first, second])

    assert data[0]["string"] == first.string
    assert data[1]["string"] == "INSTANCE"
    assert data[1] == second.to_dict()


def test_one_class_collection_output_unchanged(get_instance):
    items = [get_instance(FlatModel) for _ in range(3)]
    expected = [item.to_dict(only=("id", "string")) for item in items]

    assert serialize_collection(items, only=("id", "string")) == expected


def test_serialize_collection_empty():
    assert serialize_collection([]) == []

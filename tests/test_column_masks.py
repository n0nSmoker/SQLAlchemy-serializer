"""Custom column serializers and exclusions must not be silently dropped."""

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import declarative_base, relationship

from sqlalchemy_serializer import SerializerMixin, serialize_collection
from sqlalchemy_serializer.serializer import Serializer

Base = declarative_base()


class Account(Base, SerializerMixin):
    __tablename__ = "cm_account"
    serialize_columns = {"password": lambda _: "***"}
    id = sa.Column(sa.Integer, primary_key=True)
    password = sa.Column(sa.String)
    meta = sa.Column(sa.JSON)
    tokens = relationship("Token")
    keys = relationship("Key")


class Token(Base, SerializerMixin):
    """Has no serializers of its own"""

    __tablename__ = "cm_token"
    id = sa.Column(sa.Integer, primary_key=True)
    password = sa.Column(sa.String)
    account_id = sa.Column(sa.ForeignKey("cm_account.id"))


class Key(Base, SerializerMixin):
    __tablename__ = "cm_key"
    serialize_columns = {"password": lambda _: "KEY"}
    id = sa.Column(sa.Integer, primary_key=True)
    password = sa.Column(sa.String)
    account_id = sa.Column(sa.ForeignKey("cm_account.id"))


class Article(Base, SerializerMixin):
    __tablename__ = "cm_article"
    id = sa.Column(sa.Integer, primary_key=True)
    password = sa.Column(sa.String)
    account_id = sa.Column(sa.ForeignKey("cm_account.id"))
    author = relationship("Account")


def make_account():
    return Account(
        id=1,
        password="raw",
        meta={"password": "raw", "items": [{"password": "raw"}]},
        tokens=[Token(id=2, password="raw")],
        keys=[Key(id=3, password="raw")],
    )


def check_masked(data):
    assert data["password"] == "***"
    assert data["meta"] == {"password": "***", "items": [{"password": "***"}]}
    assert data["tokens"][0]["password"] == "***"
    assert data["keys"][0]["password"] == "KEY"


@pytest.mark.parametrize("columns", [None, {}, {"id": str}])
def test_model_masks_reach_nested_values(columns):
    check_masked(make_account().to_dict(serialize_columns=columns))
    check_masked(serialize_collection([make_account()], serialize_columns=columns)[0])


@pytest.mark.parametrize("columns", [None, {"id": str}])
def test_nested_model_masks_reach_its_nested_values(columns):
    article = Article(id=1, password="raw", author=make_account())
    data = article.to_dict(serialize_columns=columns)

    check_masked(data["author"])
    assert data["password"] == "raw"  # Masks do not go up to the parent


def test_masks_do_not_affect_siblings():
    items = [make_account(), Token(id=2, password="raw"), Key(id=3, password="raw")]
    expected = ["***", "raw", "KEY"]

    assert [i["password"] for i in Serializer()(items)] == expected
    assert [i["password"] for i in serialize_collection(items)] == expected


def test_instance_mask_does_not_affect_next_item_of_same_class():
    first, second = Token(id=1, password="raw"), Token(id=2, password="raw")
    first.serialize_columns = {"password": lambda _: "FIRST"}

    data = serialize_collection([first, second])

    assert [i["password"] for i in data] == ["FIRST", "raw"]


def test_none_in_call_does_not_expose_value():
    columns = {"password": None}
    with pytest.raises(TypeError):
        make_account().to_dict(serialize_columns=columns)
    with pytest.raises(TypeError):
        serialize_collection([make_account()], serialize_columns=columns)


def test_none_in_model_does_not_expose_value():
    token = Token(id=1, password="raw")
    token.serialize_columns = {"password": None}
    with pytest.raises(TypeError):
        token.to_dict()


def test_direct_serializer_columns_win_over_model():
    serializer = Serializer(serialize_columns={"password": lambda _: "EXPLICIT"})
    data = serializer(make_account())

    assert data["password"] == "EXPLICIT"
    assert data["meta"]["password"] == "EXPLICIT"
    assert data["tokens"][0]["password"] == "EXPLICIT"
    assert data["keys"][0]["password"] == "EXPLICIT"


def test_exclude_values_iterator_applies_to_every_class():
    items = [
        Token(id=1, password="raw"),
        Article(id=2, account_id=99),
        Key(id=3, account_id=99),
    ]

    data = serialize_collection(items, exclude_values=(v for v in ("raw", 99)))

    assert "password" not in data[0]
    assert "account_id" not in data[1]
    assert "account_id" not in data[2]

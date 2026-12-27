"""Rules of one model must not affect siblings; nested models keep their options."""

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import declarative_base, relationship

from sqlalchemy_serializer import SerializerMixin, serialize_collection

Base = declarative_base()


class User(Base, SerializerMixin):
    __tablename__ = "sr_user"
    serialize_rules = ("-posts",)
    serialize_columns = {"password": lambda v: "***" if v else None}
    id = sa.Column(sa.Integer, primary_key=True)
    password = sa.Column(sa.String)
    posts = relationship("Post", back_populates="author")


class Thread(Base, SerializerMixin):
    __tablename__ = "sr_thread"
    id = sa.Column(sa.Integer, primary_key=True)
    posts = relationship("Post")


class Post(Base, SerializerMixin):
    __tablename__ = "sr_post"
    serialize_rules = ("-author.posts",)
    id = sa.Column(sa.Integer, primary_key=True)
    type = sa.Column(sa.String)
    email = sa.Column(sa.String)
    author_id = sa.Column(sa.ForeignKey("sr_user.id"))
    thread_id = sa.Column(sa.ForeignKey("sr_thread.id"))
    author = relationship("User", back_populates="posts")
    __mapper_args__ = {"polymorphic_on": type, "polymorphic_identity": "post"}


class AnonymousPost(Post):
    serialize_rules = ("-author", "-author_id")
    __mapper_args__ = {"polymorphic_identity": "anonymous"}


class WithEmail(Post):
    serialize_only = ("id", "email")
    __mapper_args__ = {"polymorphic_identity": "with_email"}


class WithoutEmail(Post):
    serialize_only = ("id",)
    __mapper_args__ = {"polymorphic_identity": "without_email"}


def make(*classes):
    return Thread(
        posts=[
            cls(id=index, email="e", author=User(password="pw"))
            for index, cls in enumerate(classes)
        ]
    )


@pytest.mark.parametrize(
    "classes",
    [
        (Post, AnonymousPost),
        (AnonymousPost, Post),
        (WithEmail, WithoutEmail),
        (WithoutEmail, WithEmail),
        (WithEmail, AnonymousPost, Post),
        (Post, WithoutEmail, AnonymousPost, WithEmail),
    ],
)
def test_siblings_are_independent(classes):
    thread = make(*classes)
    assert thread.to_dict()["posts"] == [post.to_dict() for post in thread.posts]


def test_positive_rule_still_brings_field_back():
    post = make(AnonymousPost).posts[0]
    assert post.to_dict(rules=("author",))["author"]["password"] == "***"
    assert "author" in post.to_dict(rules=("author.id",))


def test_caller_rules_apply_to_all_siblings():
    data = make(Post, Post).to_dict(rules=("-posts.email",))
    assert all("email" not in post and "author" in post for post in data["posts"])


def test_serialize_columns_of_nested_model():
    post = make(Post).posts[0]
    assert post.author.to_dict()["password"] == "***"
    assert post.to_dict()["author"]["password"] == "***"


def test_partial_call_keeps_root_password_mask():
    user = User(id=1, password="pw")
    data = user.to_dict(serialize_columns={"id": str})
    assert data["id"] == "1"
    assert data["password"] == "***"


def test_serialize_collection_uses_options_of_each_class():
    thread = make(Post)
    items = [thread, thread.posts[0].author]
    assert serialize_collection(items) == [item.to_dict() for item in items]
    assert serialize_collection(items)[1]["password"] == "***"


def test_call_serialize_columns_wins_for_nested_model():
    post = make(Post).posts[0]
    data = post.to_dict(serialize_columns={"password": lambda _: "call"})
    assert data["author"]["password"] == "call"
    collected = serialize_collection([post], serialize_columns={"password": lambda _: "call"})
    assert collected == [data]


def test_nested_mask_stays_when_call_names_other_columns():
    data = make(Post).posts[0].to_dict(serialize_columns={"email": str.upper})
    assert data["author"]["password"] == "***"

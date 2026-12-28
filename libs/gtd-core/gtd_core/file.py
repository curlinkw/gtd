"""GtdFile — a serializable text file with optional node binding."""

from uuid import UUID

from pydantic import BaseModel, field_validator, model_validator


class GtdFile(BaseModel):
    """A text file managed by GTD.

    A `GtdFile` is the serializable representation of a single text file,
    together with the binding (if any) of that file to a knowledge node
    in memory. Every file has a `name`, an `extension`, and textual
    `content`. A file may exist locally without being bound to any node
    (`bound_node_id is None`); once bound, its content represents that
    node's Sinn in memory.
    """

    content: str
    """The file's textual content."""

    name: str
    """The file's name, without its extension.

    For a file `notes.txt`, `name` is `"notes"`. A name may contain dots
    (e.g. `"archive.tar"` for `archive.tar.gz`), since `extension` cannot.
    Must be non-empty and must not contain path separators.
    """

    extension: str
    """The file's extension, without a leading dot.

    For a file `notes.txt`, `extension` is `"txt"`. May be empty for
    files without an extension (e.g. `Makefile`). Must not contain dots:
    a compound extension such as `tar.gz` is represented by putting the
    leading segments into `name` (`name="archive.tar"`,
    `extension="gz"`).
    """

    bound_node_id: UUID | None = None
    """ID of the knowledge node this file is bound to, or `None`.

    `None` when the file is local-only and has not yet been bound to a
    node. Once set, this identifies the node whose Sinn the file's
    content represents.
    """

    is_bound_node_mutable: bool = False
    """Whether the bound node is mutable — i.e. whether memory may change
    that node's Sinn, so that this file is to be pulled.

    When `True`, the bound node can be changed in memory and this file
    is to be pulled — its `content` brought into correspondence with the
    node's current Sinn. When `False`, no pull is expected: either the
    file is unbound (`bound_node_id is None`), or the bound node is
    immutable and its Sinn will not change.

    The name is a predicate, and it reads literally: *is the bound node
    mutable?* With no bound node the answer is `False` — there is no
    node whose Sinn could change.
    """

    @field_validator("name")
    @classmethod
    def _validate_name(cls, value: str) -> str:
        if not value:
            raise ValueError("name must not be empty")

        if "/" in value or "\\" in value:
            raise ValueError("name must not contain path separators")

        return value

    @field_validator("extension")
    @classmethod
    def _validate_extension(cls, value: str) -> str:
        if "." in value:
            raise ValueError("extension must not contain '.'")

        return value

    @model_validator(mode="after")
    def _validate_binding_consistency(self) -> "GtdFile":
        if self.bound_node_id is None and self.is_bound_node_mutable:
            raise ValueError(
                "is_bound_node_mutable must be False when bound_node_id is None"
            )

        return self

    @property
    def filename(self) -> str:
        """The file's full name: `name` and `extension`, dot-joined.

        A file with an empty extension has just `name` as its filename.
        """
        return f"{self.name}.{self.extension}" if self.extension else self.name

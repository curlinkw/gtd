"""GtdState — the serializable state of the GTD file store."""

from pydantic import BaseModel, Field

from gtd_core.file import GtdFile


class GtdState(BaseModel):
    """The serializable state of the GTD file store."""

    entries_by_dir_path: dict[tuple[str, ...], tuple[str | GtdFile, ...]] = Field(
        default_factory=dict
    )
    """Mapping from each directory's path to the tuple of entries under it.

    A path is a tuple of path segments, e.g. `("src",)`; the empty tuple
    `()` is the root directory. A value's elements are the entries in that
    directory: a subfolder is its own name (`str`), a file is its
    `GtdFile`.
    """

    @property
    def root_entries(self) -> tuple[str | GtdFile, ...]:
        """The entries directly under the root directory `()`.

        Empty if the root has no recorded entries; absence from the
        mapping and an empty root are the same state.
        """
        return self.entries_by_dir_path.get((), ())

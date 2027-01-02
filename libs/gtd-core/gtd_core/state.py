"""GtdState — the serializable state of the GTD file store."""

from uuid import UUID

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

    def bound_files_by_node_id(self) -> dict[UUID, GtdFile]:
        """Mapping from each bound node's ID to the file bound to it.

        Only files whose `bound_node_id` is set are included; unbound
        files are ignored. Subfolder names (`str`) hold no binding and are
        skipped.

        The mapping is a *unique* reverse index of `bound_node_id`: each
        bound node may be backed by at most one file, so a key collision
        is an invariant violation and is raised rather than silently
        resolved.

        Raises:
            ValueError: If two or more files are bound to the same node.
        """
        files_by_node_id: dict[UUID, GtdFile] = {}

        for directory_entries in self.entries_by_dir_path.values():
            for directory_entry in directory_entries:
                if not isinstance(directory_entry, GtdFile):
                    continue

                bound_node_id = directory_entry.bound_node_id
                if bound_node_id is None:
                    continue

                existing_file = files_by_node_id.get(bound_node_id)
                if existing_file is not None:
                    raise ValueError(
                        f"multiple files are bound to node {bound_node_id}: "
                        f"{existing_file.filename!r} and "
                        f"{directory_entry.filename!r}"
                    )

                files_by_node_id[bound_node_id] = directory_entry

        return files_by_node_id

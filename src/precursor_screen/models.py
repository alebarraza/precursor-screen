from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Compound:
    """
    Chemical compound used as a target, precursor, or product.
    """

    formula: str


@dataclass(frozen=True)
class ReactionComponent:
    """
    One compound participating in a chemical reaction.
    """

    compound: Compound
    coefficient: float = 1.0


@dataclass
class PrecursorRoute:
    """
    Candidate precursor route for producing a target material.

    This object describes a chemically balanced route. It does NOT
    imply that the target is synthesizable or that the reaction will
    occur experimentally.
    """

    target: Compound

    precursors: list[ReactionComponent]

    products: list[ReactionComponent] = field(
        default_factory=list
    )

    balanced: bool = False

    route_family: str | None = None

    metadata: dict = field(
        default_factory=dict
    )

    def reaction_string(
        self,
    ) -> str:

        def format_component(
            component: ReactionComponent,
        ) -> str:

            coefficient = (
                component.coefficient
            )

            if coefficient == 1:

                return (
                    component
                    .compound
                    .formula
                )

            return (
                f"{coefficient:g} "
                f"{component.compound.formula}"
            )


        left = " + ".join(
            format_component(
                component
            )
            for component in self.precursors
        )


        right_components = [
            ReactionComponent(
                compound=self.target,
                coefficient=1.0,
            ),
            *self.products,
        ]


        right = " + ".join(
            format_component(
                component
            )
            for component in right_components
        )


        return (
            f"{left} -> {right}"
        )

@dataclass(frozen=True)
class MaterialsProjectRecord:
    """
    Materials Project information for one crystal structure.

    One chemical formula may have multiple MP records.
    """

    material_id: str

    formula_pretty: str

    energy_above_hull_ev_atom: float | None

    formation_energy_per_atom_ev: float | None

    is_stable: bool | None

    symmetry_symbol: str | None

    symmetry_number: int | None

    volume_a3: float | None

    density_g_cm3: float | None

@dataclass(frozen=True)
class MaterialsProjectProvenance:
    """
    Provenance describing the Materials Project data associated
    with a precursor.

    query_source
        "cache" or "live"

    retrieved_at
        UTC timestamp describing when the data were originally
        retrieved from Materials Project.

    cache_path
        Local cache file associated with the query, if applicable.

    cache_age_days
        Age of the cached MP data at the time it was accessed.

    cache_version
        Version of the precursor-screen cache schema.

    cache_updated
        True when the current operation performed a live MP query
        and wrote/refreshed the local cache.
    """

    query_source: str

    retrieved_at: str | None = None

    cache_path: str | None = None

    cache_age_days: float | None = None

    cache_version: int | None = None

    cache_updated: bool = False

@dataclass
class PrecursorRecord:
    """
    Information associated with one chemical precursor.

    A precursor may have multiple crystal structures in external
    databases such as Materials Project.

    The selected MP reference is a computational 0 K reference only.
    It does not imply that the selected structure is the experimentally
    observed precursor phase under synthesis or handling conditions.
    """

    formula: str

    mp_entries: list[
        MaterialsProjectRecord
    ] = field(
        default_factory=list
    )

    selected_mp_id: str | None = None

    selection_reason: str | None = None

    metadata: dict = field(
        default_factory=dict
    )

    mp_provenance: MaterialsProjectProvenance | None = None

    @property
    def n_mp_entries(
        self,
    ) -> int:

        return len(
            self.mp_entries
        )


    @property
    def selected_mp_entry(
        self,
    ) -> MaterialsProjectRecord | None:
        """
        Return the selected Materials Project entry.
        """

        if self.selected_mp_id is None:

            return None


        for entry in self.mp_entries:

            if (
                entry.material_id
                == self.selected_mp_id
            ):

                return entry


        return None

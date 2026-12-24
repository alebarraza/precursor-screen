from __future__ import annotations

import os

from mp_api.client import MPRester

from precursor_screen.models import (
    MaterialsProjectRecord,
)

from precursor_screen.models import (
    MaterialsProjectRecord,
    PrecursorRecord,
)


def get_api_key() -> str:

    api_key = os.environ.get(
        "MP_API_KEY"
    )


    if not api_key:

        raise RuntimeError(
            "Materials Project API key not found.\n"
            "Set the MP_API_KEY environment variable."
        )


    return api_key


def query_formula(
    formula: str,
) -> list[MaterialsProjectRecord]:
    """
    Query Materials Project for all entries matching an exact
    chemical formula.

    No attempt is made here to choose the 'best' structure.
    """

    api_key = get_api_key()


    fields = [
        "material_id",
        "formula_pretty",
        "energy_above_hull",
        "formation_energy_per_atom",
        "is_stable",
        "symmetry",
        "volume",
        "density",
    ]


    with MPRester(
        api_key
    ) as mpr:

        docs = (
            mpr.materials.summary.search(
                formula=formula,
                fields=fields,
            )
        )


    records = []


    for doc in docs:

        symmetry = getattr(
            doc,
            "symmetry",
            None,
        )


        if symmetry is not None:

            symmetry_symbol = (
                symmetry.symbol
            )

            symmetry_number = (
                symmetry.number
            )

        else:

            symmetry_symbol = None
            symmetry_number = None


        records.append(
            MaterialsProjectRecord(
                material_id=str(
                    doc.material_id
                ),

                formula_pretty=(
                    doc.formula_pretty
                ),

                energy_above_hull_ev_atom=(
                    doc.energy_above_hull
                ),

                formation_energy_per_atom_ev=(
                    doc.formation_energy_per_atom
                ),

                is_stable=(
                    doc.is_stable
                ),

                symmetry_symbol=(
                    symmetry_symbol
                ),

                symmetry_number=(
                    symmetry_number
                ),

                volume_a3=(
                    doc.volume
                ),

                density_g_cm3=(
                    doc.density
                ),
            )
        )


    return records

from precursor_screen.models import (
    MaterialsProjectRecord,
    PrecursorRecord,
)

def select_zero_kelvin_reference(
    records: list[MaterialsProjectRecord],
) -> tuple[
    MaterialsProjectRecord | None,
    str | None,
]:
    """
    Select a Materials Project entry as a 0 K computational reference.

    Selection policy
    ----------------
    1. Prefer entries explicitly marked stable by Materials Project.
    2. If multiple stable entries exist, select the one with the
       lowest energy above hull.
    3. If no entry is marked stable, select the entry with the
       lowest available energy above hull.
    4. If no usable energy-above-hull information exists, return None.

    Important
    ---------
    This selection identifies a computational 0 K reference.

    It does NOT establish that the selected structure is the
    experimentally observed precursor phase under synthesis,
    storage, or ambient handling conditions.
    """

    if not records:

        return (
            None,
            None,
        )


    ###########################################################################
    # Entries explicitly marked stable by Materials Project
    ###########################################################################

    stable = [
        record
        for record in records
        if record.is_stable is True
    ]


    stable_with_energy = [
        record
        for record in stable
        if record.energy_above_hull_ev_atom
        is not None
    ]


    if stable_with_energy:

        selected = min(
            stable_with_energy,
            key=lambda record:
                record.energy_above_hull_ev_atom,
        )


        reason = (
            "Selected as the Materials Project 0 K reference "
            "because the entry is marked stable and has the "
            "lowest available energy above hull among stable entries."
        )


        return (
            selected,
            reason,
        )


    ###########################################################################
    # A stable entry without Ehull is still preferable to a known
    # metastable entry.
    ###########################################################################

    if stable:

        selected = stable[0]


        reason = (
            "Selected as the Materials Project 0 K reference "
            "because the entry is marked stable. "
            "No energy-above-hull value was available for ranking."
        )


        return (
            selected,
            reason,
        )


    ###########################################################################
    # No MP entry is explicitly marked stable.
    #
    # Fall back to the lowest available Ehull.
    ###########################################################################

    with_energy = [
        record
        for record in records
        if record.energy_above_hull_ev_atom
        is not None
    ]


    if with_energy:

        selected = min(
            with_energy,
            key=lambda record:
                record.energy_above_hull_ev_atom,
        )


        reason = (
            "No queried Materials Project entry was marked stable. "
            "Selected the lowest-energy-above-hull entry as the "
            "0 K computational reference."
        )


        return (
            selected,
            reason,
        )


    ###########################################################################
    # No defensible selection
    ###########################################################################

    return (
        None,
        (
            "No Materials Project entry contained sufficient "
            "stability information to select a 0 K reference."
        ),
    )

def build_precursor_record(
    formula: str,
) -> PrecursorRecord:
    """
    Query Materials Project and construct a precursor record.

    The Materials Project structure selected here is explicitly a
    0 K computational reference, not an experimentally validated
    precursor phase.
    """

    records = query_formula(
        formula
    )


    selected, reason = (
        select_zero_kelvin_reference(
            records
        )
    )


    precursor = PrecursorRecord(
        formula=formula,

        mp_entries=records,

        selected_mp_id=(
            selected.material_id
            if selected is not None
            else None
        ),

        selection_reason=reason,
    )


    return precursor

def build_precursor_records_for_route(
    route,
) -> list[PrecursorRecord]:
    """
    Build Materials Project precursor records for every precursor
    participating in a candidate route.

    Materials Project is queried only for precursor compounds, not
    for the target material.

    The selected structures are computational 0 K references and
    should not be interpreted as experimentally observed phases.
    """

    precursor_records = []


    for component in route.precursors:

        formula = (
            component
            .compound
            .formula
        )


        record = build_precursor_record(
            formula
        )


        precursor_records.append(
            record
        )


    return precursor_records
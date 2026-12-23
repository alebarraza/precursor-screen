from precursor_screen.materials_project import (
    select_zero_kelvin_reference,
)

from precursor_screen.models import (
    MaterialsProjectRecord,
)

from precursor_screen.models import (
    MaterialsProjectRecord,
    PrecursorRecord,
)

def make_record(
    material_id,
    ehull,
    stable,
    symmetry="P1",
    number=1,
):

    return MaterialsProjectRecord(
        material_id=material_id,

        formula_pretty="Test",

        energy_above_hull_ev_atom=ehull,

        formation_energy_per_atom_ev=None,

        is_stable=stable,

        symmetry_symbol=symmetry,

        symmetry_number=number,

        volume_a3=None,

        density_g_cm3=None,
    )

def test_stable_entry_selected():

    records = [
        make_record(
            "mp-1",
            0.010,
            False,
        ),

        make_record(
            "mp-2",
            0.000,
            True,
        ),

        make_record(
            "mp-3",
            0.005,
            False,
        ),
    ]


    selected, reason = (
        select_zero_kelvin_reference(
            records
        )
    )


    assert selected is not None

    assert (
        selected.material_id
        == "mp-2"
    )

    assert (
        "marked stable"
        in reason
    )

def test_lowest_ehull_selected_when_none_stable():

    records = [
        make_record(
            "mp-1",
            0.041,
            False,
        ),

        make_record(
            "mp-2",
            0.019,
            False,
        ),

        make_record(
            "mp-3",
            0.031,
            False,
        ),
    ]


    selected, reason = (
        select_zero_kelvin_reference(
            records
        )
    )


    assert selected is not None

    assert (
        selected.material_id
        == "mp-2"
    )

    assert (
        "No queried Materials Project entry was marked stable"
        in reason
    )

def test_empty_records():

    selected, reason = (
        select_zero_kelvin_reference(
            []
        )
    )


    assert selected is None

    assert reason is None

def test_no_stability_information():

    records = [
        make_record(
            "mp-1",
            None,
            False,
        ),

        make_record(
            "mp-2",
            None,
            False,
        ),
    ]


    selected, reason = (
        select_zero_kelvin_reference(
            records
        )
    )


    assert selected is None

    assert (
        "sufficient stability information"
        in reason
    )

def test_stable_entry_without_ehull():

    records = [
        make_record(
            "mp-1",
            None,
            True,
        ),

        make_record(
            "mp-2",
            0.020,
            False,
        ),
    ]


    selected, reason = (
        select_zero_kelvin_reference(
            records
        )
    )


    assert selected is not None

    assert (
        selected.material_id
        == "mp-1"
    )

def test_precursor_selected_entry_property():

    entry_1 = make_record(
        "mp-1",
        0.020,
        False,
    )


    entry_2 = make_record(
        "mp-2",
        0.000,
        True,
    )


    precursor = PrecursorRecord(
        formula="LiCl",

        mp_entries=[
            entry_1,
            entry_2,
        ],

        selected_mp_id="mp-2",

        selection_reason=(
            "Test selection."
        ),
    )


    assert precursor.n_mp_entries == 2


    assert (
        precursor.selected_mp_entry
        is entry_2
    )

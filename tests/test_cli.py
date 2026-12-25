from precursor_screen.cli import (
    main,
)

from precursor_screen.models import (
    MaterialsProjectRecord,
    PrecursorRecord,
)

def test_cli_li2ohcl(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHCl",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 0

    assert (
        "LiOH + LiCl -> Li2OHCl"
        in captured.out
    )

    assert (
        "Balanced"
        in captured.out
    )

    assert (
        "YES"
        in captured.out
    )


def test_cli_polyatomic(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHNH2",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 0

    assert (
        "LiOH + LiNH2 -> Li2OHNH2"
        in captured.out
    )


def test_cli_invalid_formula(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "MgO",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 1

    assert (
        "Error:"
        in captured.err
    )

def test_cli_with_mp(
    monkeypatch,
    capsys,
):

    li_oh_entry = MaterialsProjectRecord(
        material_id="mp-test-1",
        formula_pretty="LiHO",
        energy_above_hull_ev_atom=0.0,
        formation_energy_per_atom_ev=-1.5,
        is_stable=True,
        symmetry_symbol="P4/nmm",
        symmetry_number=129,
        volume_a3=50.0,
        density_g_cm3=1.5,
    )


    li_cl_entry = MaterialsProjectRecord(
        material_id="mp-test-2",
        formula_pretty="LiCl",
        energy_above_hull_ev_atom=0.0,
        formation_energy_per_atom_ev=-2.0,
        is_stable=True,
        symmetry_symbol="Fm-3m",
        symmetry_number=225,
        volume_a3=130.0,
        density_g_cm3=2.1,
    )


    fake_records = [
        PrecursorRecord(
            formula="LiOH",
            mp_entries=[
                li_oh_entry
            ],
            selected_mp_id="mp-test-1",
            selection_reason=(
                "Test LiOH selection."
            ),
        ),

        PrecursorRecord(
            formula="LiCl",
            mp_entries=[
                li_cl_entry
            ],
            selected_mp_id="mp-test-2",
            selection_reason=(
                "Test LiCl selection."
            ),
        ),
    ]


    monkeypatch.setattr(
        "precursor_screen.cli.build_precursor_records_for_route",
        lambda route, *, refresh=False: fake_records,
    )


    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHCl",
            "--mp",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 0

    assert (
        "LiOH + LiCl -> Li2OHCl"
        in captured.out
    )

    assert (
        "mp-test-1"
        in captured.out
    )

    assert (
        "mp-test-2"
        in captured.out
    )

    assert (
        "0 K MP reference"
        in captured.out
    )

def test_cli_without_mp_does_not_query_mp(
    monkeypatch,
    capsys,
):

    def fail_if_called(
        route,
    ):

        raise AssertionError(
            "Materials Project should not be queried "
            "without --mp."
        )


    monkeypatch.setattr(
        "precursor_screen.cli.build_precursor_records_for_route",
        fail_if_called,
    )


    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHCl",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 0

    assert (
        "LiOH + LiCl -> Li2OHCl"
        in captured.out
    )

def test_cli_refresh_mp(
    monkeypatch,
    capsys,
):

    captured_refresh = []


    def fake_build_records(
        route,
        *,
        refresh=False,
    ):

        captured_refresh.append(
            refresh
        )

        return []


    monkeypatch.setattr(
        "precursor_screen.cli.build_precursor_records_for_route",
        fake_build_records,
    )


    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHCl",
            "--mp",
            "--refresh-mp",
        ],
    )


    return_code = main()


    capsys.readouterr()


    assert return_code == 0

    assert captured_refresh == [
        True
    ]
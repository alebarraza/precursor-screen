from precursor_screen.materials_project import (
    build_precursor_record,
)


FORMULAS = [
    "LiOH",
    "LiCl",
    "NaOH",
    "NaCl",
    "NaNO2",
    "LiBH4",
    "LiNH2",
]


for formula in FORMULAS:

    precursor = build_precursor_record(
        formula
    )


    selected = (
        precursor.selected_mp_entry
    )


    print()
    print("=" * 80)
    print(formula)
    print("=" * 80)

    print(
        "MP entries       :",
        precursor.n_mp_entries,
    )


    if selected is None:

        print(
            "0 K reference    : NONE"
        )

        print(
            "Reason           :",
            precursor.selection_reason,
        )

        continue


    print(
        "0 K reference    :",
        selected.material_id,
    )

    print(
        "MP formula       :",
        selected.formula_pretty,
    )

    print(
        "E hull           :",
        selected.energy_above_hull_ev_atom,
        "eV/atom",
    )

    print(
        "Stable           :",
        selected.is_stable,
    )

    print(
        "Symmetry         :",
        (
            f"{selected.symmetry_symbol} "
            f"({selected.symmetry_number})"
        ),
    )

    print()

    print(
        "Selection reason :"
    )

    print(
        precursor.selection_reason
    )

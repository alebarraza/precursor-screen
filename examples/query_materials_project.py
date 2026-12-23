from precursor_screen.materials_project import (
    query_formula,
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

    print()
    print("=" * 80)
    print(formula)
    print("=" * 80)


    records = query_formula(
        formula
    )


    print(
        "Entries:",
        len(
            records
        ),
    )


    for record in records:

        print()

        print(
            "Material ID       :",
            record.material_id,
        )

        print(
            "Formula           :",
            record.formula_pretty,
        )

        print(
            "E hull            :",
            record.energy_above_hull_ev_atom,
            "eV/atom",
        )

        print(
            "Formation energy  :",
            record.formation_energy_per_atom_ev,
            "eV/atom",
        )

        print(
            "Stable            :",
            record.is_stable,
        )

        print(
            "Symmetry          :",
            (
                f"{record.symmetry_symbol} "
                f"({record.symmetry_number})"
            ),
        )

        print(
            "Volume            :",
            record.volume_a3,
            "A^3",
        )

        print(
            "Density           :",
            record.density_g_cm3,
            "g/cm^3",
        )

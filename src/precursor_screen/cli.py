from __future__ import annotations

import argparse
import sys

from precursor_screen.formula import (
    parse_hydroxyl_antiperovskite,
)

from precursor_screen.reactions import (
    canonical_hydroxide_route,
)

from precursor_screen.materials_project import (
    build_precursor_records_for_route,
)


###############################################################################
# Formatting
###############################################################################

WIDTH = 72


def print_header(
    title: str,
):

    print()
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def print_section(
    title: str,
):

    print()
    print(title)
    print("-" * WIDTH)


###############################################################################
# Report
###############################################################################

def print_route_report(
    formula: str,
    include_mp: bool = False,
    refresh_mp: bool = False,
):

    parsed = parse_hydroxyl_antiperovskite(
        formula
    )


    route = canonical_hydroxide_route(
        formula
    )


    ###########################################################################
    # Header
    ###########################################################################

    print_header(
        "Precursor Screen"
    )


    ###########################################################################
    # Target
    ###########################################################################

    print_section(
        "Target"
    )


    print(
        f"{'Formula':18s}: "
        f"{parsed.formula}"
    )


    print(
        f"{'Family':18s}: "
        f"hydroxylated antiperovskite"
    )


    print(
        f"{'Mobile cation':18s}: "
        f"{parsed.mobile_cation}"
    )


    print(
        f"{'X group':18s}: "
        f"{parsed.substituent_formula}"
    )


    ###########################################################################
    # Route
    ###########################################################################

    print_section(
        "Candidate Precursor Route 001"
    )


    print(
        route.reaction_string()
    )


    print()


    print(
        f"{'Balanced':18s}: "
        f"{'YES' if route.balanced else 'NO'}"
    )


    print(
        f"{'Route family':18s}: "
        f"{route.route_family}"
    )


    ###########################################################################
    # Scientific scope
    ###########################################################################

    ###########################################################################
    # Optional Materials Project enrichment
    ###########################################################################

    if include_mp:

        precursor_records = (
            build_precursor_records_for_route(
                route,
                refresh=refresh_mp,
            )
)


        for index, precursor in enumerate(
            precursor_records,
            start=1,
        ):

            print_mp_precursor(
                precursor,
                index,
            )

    print_section(
        "Interpretation"
    )


    print(
        "This route is stoichiometrically valid."
    )


    if include_mp:

        print(
            "Materials Project references describe computational "
            "0 K structures."
        )

        print(
            "They do not establish the experimentally present "
            "precursor phase."
        )


    print(
        "No claim is made about precursor compatibility, reaction "
        "thermodynamics,"
    )


    print(
        "phase stability, or experimental synthesizability."
    )


    print()


###############################################################################
# CLI
###############################################################################

def build_parser():

    parser = argparse.ArgumentParser(
        prog="precursor-screen",

        description=(
            "Generate candidate precursor routes for "
            "materials screening."
        ),
    )


    parser.add_argument(
        "formula",

        help=(
            "Target chemical formula, for example "
            "Li2OHCl or Na2OHNO2."
        ),
    )

    parser.add_argument(
        "--mp",
        action="store_true",

        help=(
            "Query Materials Project for precursor crystal "
            "structures and report a computational 0 K reference."
        ),
    )

    parser.add_argument(
        "--refresh-mp",
        action="store_true",

        help=(
            "Force a live Materials Project query and update "
            "the local cache. Requires --mp."
        ),
    )


    return parser


def print_mp_precursor(
    precursor,
    index: int,
):
    """
    Print Materials Project information for one precursor.
    """

    print_section(
        f"Materials Project — Precursor {index}"
    )


    print(
        f"{'Formula':18s}: "
        f"{precursor.formula}"
    )


    print(
        f"{'MP entries':18s}: "
        f"{precursor.n_mp_entries}"
    )


    selected = (
        precursor.selected_mp_entry
    )


    ###########################################################################
    # No reference could be selected
    ###########################################################################

    if selected is None:

        print()

        print(
            "0 K MP reference"
        )


        print(
            f"{'Material ID':18s}: "
            f"NONE"
        )


        if precursor.selection_reason:

            print()

            print(
                "Selection"
            )

            print(
                precursor.selection_reason
            )


        return


    ###########################################################################
    # Selected 0 K reference
    ###########################################################################

    print()

    print(
        "0 K MP reference"
    )


    print(
        f"{'Material ID':18s}: "
        f"{selected.material_id}"
    )


    print(
        f"{'MP formula':18s}: "
        f"{selected.formula_pretty}"
    )


    if (
        selected.energy_above_hull_ev_atom
        is not None
    ):

        print(
            f"{'E hull':18s}: "
            f"{selected.energy_above_hull_ev_atom:.6f} "
            f"eV/atom"
        )

    else:

        print(
            f"{'E hull':18s}: "
            f"N/A"
        )


    if (
        selected.formation_energy_per_atom_ev
        is not None
    ):

        print(
            f"{'Formation energy':18s}: "
            f"{selected.formation_energy_per_atom_ev:.6f} "
            f"eV/atom"
        )

    else:

        print(
            f"{'Formation energy':18s}: "
            f"N/A"
        )


    if selected.is_stable is True:

        stable_text = "YES"

    elif selected.is_stable is False:

        stable_text = "NO"

    else:

        stable_text = "UNKNOWN"


    print(
        f"{'Stable':18s}: "
        f"{stable_text}"
    )


    if (
        selected.symmetry_symbol is not None
        and
        selected.symmetry_number is not None
    ):

        symmetry = (
            f"{selected.symmetry_symbol} "
            f"({selected.symmetry_number})"
        )

    else:

        symmetry = "N/A"


    print(
        f"{'Space group':18s}: "
        f"{symmetry}"
    )


    if selected.volume_a3 is not None:

        print(
            f"{'Volume':18s}: "
            f"{selected.volume_a3:.4f} A^3"
        )


    if selected.density_g_cm3 is not None:

        print(
            f"{'Density':18s}: "
            f"{selected.density_g_cm3:.4f} g/cm^3"
        )


    ###########################################################################
    # Provenance
    ###########################################################################

    if precursor.selection_reason:

        print()

        print(
            "Selection"
        )

        print(
            precursor.selection_reason
        )

    provenance = (
        precursor.mp_provenance
    )


    if provenance is not None:

        print()

        print(
            "Materials Project provenance"
        )


        print(
            f"{'Data source':18s}: "
            f"{provenance.query_source}"
        )


        if provenance.retrieved_at:

            print(
                f"{'Retrieved at':18s}: "
                f"{provenance.retrieved_at}"
            )


        if provenance.cache_age_days is not None:

            print(
                f"{'Cache age':18s}: "
                f"{provenance.cache_age_days:.3f} days"
            )


        if provenance.cache_version is not None:

            print(
                f"{'Cache version':18s}: "
                f"{provenance.cache_version}"
            )


        print(
            f"{'Cache updated':18s}: "
            f"{'YES' if provenance.cache_updated else 'NO'}"
        )


        if provenance.cache_path:

            print(
                f"{'Cache file':18s}: "
                f"{provenance.cache_path}"
            )

def main():

    parser = build_parser()


    args = parser.parse_args()


    if (
        args.refresh_mp
        and
        not args.mp
    ):

        parser.error(
            "--refresh-mp requires --mp."
        )

    try:

        print_route_report(
            args.formula,
            include_mp=args.mp,
            refresh_mp=args.refresh_mp,
        )


    except (
        ValueError,
        RuntimeError,
    ) as exc:

        print(
            "Error:",
            exc,
            file=sys.stderr,
        )

        return 1


    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )

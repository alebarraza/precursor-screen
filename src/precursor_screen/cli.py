from __future__ import annotations

import argparse
import sys

from precursor_screen.formula import (
    parse_hydroxyl_antiperovskite,
)

from precursor_screen.reactions import (
    canonical_hydroxide_route,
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

    print_section(
        "Interpretation"
    )


    print(
        "This route is stoichiometrically valid."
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


    return parser


def main():

    parser = build_parser()


    args = parser.parse_args()


    try:

        print_route_report(
            args.formula
        )

    except ValueError as exc:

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

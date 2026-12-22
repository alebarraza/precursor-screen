from __future__ import annotations

from pymatgen.core import Composition

from precursor_screen.formula import (
    parse_hydroxyl_antiperovskite,
)

from precursor_screen.models import (
    Compound,
    PrecursorRoute,
    ReactionComponent,
)


def canonical_hydroxide_route(
    formula: str,
) -> PrecursorRoute:
    """
    Construct the canonical hydroxide route:

        MOH + MX -> M2OHX

    No claim is made about reaction energetics or experimental
    synthesizability.
    """

    parsed = parse_hydroxyl_antiperovskite(
        formula
    )


    mobile = (
        parsed.mobile_cation
    )


    substituent = (
        parsed.substituent_formula
    )


    precursor_1 = Compound(
        formula=f"{mobile}OH"
    )


    ###########################################################################
    # MX precursor
    ###########################################################################

    ###############################################################################
    # MX precursor
    #
    # Preserve the chemically meaningful X-group representation.
    #
    # Examples:
    #
    #     Li + Cl  -> LiCl
    #     Na + NO2 -> NaNO2
    #     Li + BH4 -> LiBH4
    #     Li + NH2 -> LiNH2
    #
    # pymatgen Composition is used later to validate elemental balance,
    # but not to determine the displayed chemical identity of a
    # polyatomic precursor.
    ###############################################################################

    precursor_2 = Compound(
        formula=f"{mobile}{substituent}"
    )


    route = PrecursorRoute(
        target=Compound(
            formula=formula
        ),

        precursors=[
            ReactionComponent(
                compound=precursor_1
            ),

            ReactionComponent(
                compound=precursor_2
            ),
        ],

        route_family=(
            "hydroxide_plus_mobile_cation_salt"
        ),
    )


    ###########################################################################
    # Verify elemental balance
    ###########################################################################

    left = Composition()


    for component in route.precursors:

        left += (
            Composition(
                component.compound.formula
            )
            * component.coefficient
        )


    right = Composition(
        route.target.formula
    )


    route.balanced = (
        left == right
    )


    return route

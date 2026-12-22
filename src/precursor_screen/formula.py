from __future__ import annotations

from dataclasses import dataclass

from pymatgen.core import Composition


###############################################################################
# Supported chemistry
###############################################################################

SUPPORTED_MOBILE_CATIONS = (
    "Li",
    "Na",
)


SUPPORTED_X_GROUPS = (
    "Cl",
    "Br",
    "I",
    "SCN",
    "BH4",
    "NO2",
    "BF4",
    "CN",
    "NH2",
    "NO3",
    "AlH4",
)


###############################################################################
# Models
###############################################################################

@dataclass(frozen=True)
class HydroxylAntiperovskite:
    """
    Parsed hydroxylated antiperovskite:

        M2OHX

    where

        M = mobile alkali cation
        X = chemically meaningful anionic substituent
    """

    formula: str

    mobile_cation: str

    substituent_formula: str


###############################################################################
# Parser
###############################################################################

def parse_hydroxyl_antiperovskite(
    formula: str,
) -> HydroxylAntiperovskite:
    """
    Parse a hydroxylated antiperovskite of the form:

        M2OHX

    Examples
    --------

        Li2OHCl
        Na2OHNO2
        Li2OHBH4
        Li2OHNH2

    Chemical group identity is preserved explicitly.

    pymatgen Composition is used to verify elemental composition,
    but is NOT used to infer the identity or displayed formula of X.
    """

    ###########################################################################
    # Remove whitespace
    ###########################################################################

    formula = (
        formula
        .replace(
            " ",
            ""
        )
    )


    ###########################################################################
    # Identify mobile cation from the expected prefix.
    ###########################################################################

    mobile = None


    for candidate in SUPPORTED_MOBILE_CATIONS:

        prefix = (
            f"{candidate}2OH"
        )


        if formula.startswith(
            prefix
        ):

            mobile = candidate

            break


    if mobile is None:

        raise ValueError(
            "Formula is not a recognized hydroxylated "
            "antiperovskite of the form M2OHX.\n"
            f"Received: {formula}"
        )


    ###########################################################################
    # Extract X directly from the formula string.
    #
    # Example:
    #
    #     Li2OHNH2
    #     └────┘└─┘
    #      M2OH  X
    ###########################################################################

    prefix = (
        f"{mobile}2OH"
    )


    substituent = formula[
        len(
            prefix
        ):
    ]


    if not substituent:

        raise ValueError(
            f"No X substituent found in {formula}"
        )


    ###########################################################################
    # Validate supported chemistry
    ###########################################################################

    if substituent not in SUPPORTED_X_GROUPS:

        raise ValueError(
            f"Unsupported X group: {substituent}\n"
            f"Supported groups: "
            f"{', '.join(SUPPORTED_X_GROUPS)}"
        )


    ###########################################################################
    # Elemental sanity check
    ###########################################################################

    try:

        Composition(
            formula
        )

    except Exception as exc:

        raise ValueError(
            f"Invalid chemical formula: {formula}"
        ) from exc


    ###########################################################################
    # Return chemically meaningful representation
    ###########################################################################

    return HydroxylAntiperovskite(
        formula=formula,
        mobile_cation=mobile,
        substituent_formula=substituent,
    )

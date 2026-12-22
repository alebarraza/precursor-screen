import pytest

from precursor_screen.reactions import (
    canonical_hydroxide_route,
)

@pytest.mark.parametrize(
    "formula, expected",
    [
        (
            "Li2OHCl",
            "LiOH + LiCl -> Li2OHCl",
        ),
        (
            "Na2OHCl",
            "NaOH + NaCl -> Na2OHCl",
        ),
        (
            "Li2OHBr",
            "LiOH + LiBr -> Li2OHBr",
        ),
        (
            "Na2OHBr",
            "NaOH + NaBr -> Na2OHBr",
        ),
        (
            "Li2OHI",
            "LiOH + LiI -> Li2OHI",
        ),
        (
            "Na2OHI",
            "NaOH + NaI -> Na2OHI",
        ),
        (
            "Li2OHSCN",
            "LiOH + LiSCN -> Li2OHSCN",
        ),
        (
            "Na2OHSCN",
            "NaOH + NaSCN -> Na2OHSCN",
        ),
        (
            "Li2OHBH4",
            "LiOH + LiBH4 -> Li2OHBH4",
        ),
        (
            "Na2OHBH4",
            "NaOH + NaBH4 -> Na2OHBH4",
        ),
        (
            "Li2OHNO2",
            "LiOH + LiNO2 -> Li2OHNO2",
        ),
        (
            "Na2OHNO2",
            "NaOH + NaNO2 -> Na2OHNO2",
        ),
        (
            "Li2OHBF4",
            "LiOH + LiBF4 -> Li2OHBF4",
        ),
        (
            "Na2OHBF4",
            "NaOH + NaBF4 -> Na2OHBF4",
        ),
        (
            "Li2OHCN",
            "LiOH + LiCN -> Li2OHCN",
        ),
        (
            "Na2OHCN",
            "NaOH + NaCN -> Na2OHCN",
        ),
        (
            "Li2OHNH2",
            "LiOH + LiNH2 -> Li2OHNH2",
        ),
        (
            "Na2OHNH2",
            "NaOH + NaNH2 -> Na2OHNH2",
        ),
        (
            "Li2OHNO3",
            "LiOH + LiNO3 -> Li2OHNO3",
        ),
        (
            "Na2OHNO3",
            "NaOH + NaNO3 -> Na2OHNO3",
        ),
        (
            "Li2OHAlH4",
            "LiOH + LiAlH4 -> Li2OHAlH4",
        ),
        (
            "Na2OHAlH4",
            "NaOH + NaAlH4 -> Na2OHAlH4",
        ),
    ],
)
def test_canonical_routes(
    formula,
    expected,
):

    route = canonical_hydroxide_route(
        formula
    )


    assert route.balanced


    assert (
        route.reaction_string()
        == expected
    )

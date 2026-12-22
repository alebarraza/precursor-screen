from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Compound:
    """
    Chemical compound used as a target, precursor, or product.
    """

    formula: str


@dataclass(frozen=True)
class ReactionComponent:
    """
    One compound participating in a chemical reaction.
    """

    compound: Compound
    coefficient: float = 1.0


@dataclass
class PrecursorRoute:
    """
    Candidate precursor route for producing a target material.

    This object describes a chemically balanced route. It does NOT
    imply that the target is synthesizable or that the reaction will
    occur experimentally.
    """

    target: Compound

    precursors: list[ReactionComponent]

    products: list[ReactionComponent] = field(
        default_factory=list
    )

    balanced: bool = False

    route_family: str | None = None

    metadata: dict = field(
        default_factory=dict
    )

    def reaction_string(
        self,
    ) -> str:

        def format_component(
            component: ReactionComponent,
        ) -> str:

            coefficient = (
                component.coefficient
            )

            if coefficient == 1:

                return (
                    component
                    .compound
                    .formula
                )

            return (
                f"{coefficient:g} "
                f"{component.compound.formula}"
            )


        left = " + ".join(
            format_component(
                component
            )
            for component in self.precursors
        )


        right_components = [
            ReactionComponent(
                compound=self.target,
                coefficient=1.0,
            ),
            *self.products,
        ]


        right = " + ".join(
            format_component(
                component
            )
            for component in right_components
        )


        return (
            f"{left} -> {right}"
        )

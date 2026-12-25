from __future__ import annotations

import os

from mp_api.client import MPRester

from precursor_screen.models import (
    MaterialsProjectRecord,
)

from precursor_screen.models import (
    MaterialsProjectRecord,
    PrecursorRecord,
)

from datetime import (
    datetime,
    timedelta,
    timezone,
)

import json
from pathlib import Path

from precursor_screen.models import (
    MaterialsProjectProvenance,
    MaterialsProjectRecord,
    PrecursorRecord,
)

###############################################################################
# Materials Project cache
###############################################################################

CACHE_VERSION = 1

DEFAULT_CACHE_MAX_AGE_DAYS = 30


def default_cache_dir() -> Path:
    """
    Return the default local Materials Project cache directory.

    Repository layout:

        precursor-screen/
            src/
                precursor_screen/
                    materials_project.py

            data/
                materials_project/
    """

    project_root = (
        Path(__file__)
        .resolve()
        .parents[2]
    )


    return (
        project_root
        / "data"
        / "materials_project"
    )

def cache_path_for_formula(
    formula: str,
    cache_dir: Path | None = None,
) -> Path:

    if cache_dir is None:

        cache_dir = default_cache_dir()


    ###########################################################################
    # Formula names currently contain only safe chemical-formula characters.
    #
    # If the project later accepts arbitrary identifiers, this should be
    # replaced by a more general filename sanitizer.
    ###########################################################################

    return (
        cache_dir
        / f"{formula}.json"
    )

def mp_record_to_dict(
    record: MaterialsProjectRecord,
) -> dict:

    return {
        "material_id":
            record.material_id,

        "formula_pretty":
            record.formula_pretty,

        "energy_above_hull_ev_atom":
            record.energy_above_hull_ev_atom,

        "formation_energy_per_atom_ev":
            record.formation_energy_per_atom_ev,

        "is_stable":
            record.is_stable,

        "symmetry_symbol":
            record.symmetry_symbol,

        "symmetry_number":
            record.symmetry_number,

        "volume_a3":
            record.volume_a3,

        "density_g_cm3":
            record.density_g_cm3,
    }

def mp_record_from_dict(
    data: dict,
) -> MaterialsProjectRecord:

    return MaterialsProjectRecord(
        material_id=data[
            "material_id"
        ],

        formula_pretty=data[
            "formula_pretty"
        ],

        energy_above_hull_ev_atom=data.get(
            "energy_above_hull_ev_atom"
        ),

        formation_energy_per_atom_ev=data.get(
            "formation_energy_per_atom_ev"
        ),

        is_stable=data.get(
            "is_stable"
        ),

        symmetry_symbol=data.get(
            "symmetry_symbol"
        ),

        symmetry_number=data.get(
            "symmetry_number"
        ),

        volume_a3=data.get(
            "volume_a3"
        ),

        density_g_cm3=data.get(
            "density_g_cm3"
        ),
    )

def write_formula_cache(
    formula: str,
    records: list[MaterialsProjectRecord],
    cache_dir: Path | None = None,
) -> Path:
    """
    Write Materials Project query results to the local JSON cache.
    """

    if cache_dir is None:

        cache_dir = default_cache_dir()


    cache_dir.mkdir(
        parents=True,
        exist_ok=True,
    )


    path = cache_path_for_formula(
        formula,
        cache_dir,
    )


    payload = {
        "cache_version":
            CACHE_VERSION,

        "source":
            "Materials Project",

        "query_formula":
            formula,

        "retrieved_at":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "n_entries":
            len(
                records
            ),

        "entries": [
            mp_record_to_dict(
                record
            )
            for record in records
        ],
    }


    path.write_text(
        json.dumps(
            payload,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


    return path

def read_formula_cache(
    formula: str,
    cache_dir: Path | None = None,
) -> tuple[
    list[MaterialsProjectRecord],
    dict,
] | None:
    """
    Read cached Materials Project records.

    Returns
    -------
    (records, metadata)
        If a valid cache exists.

    None
        If no cache exists.

    Raises
    ------
    RuntimeError
        If the cache exists but is malformed or incompatible.
    """

    path = cache_path_for_formula(
        formula,
        cache_dir,
    )


    if not path.exists():

        return None


    try:

        payload = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

    except (
        json.JSONDecodeError,
        OSError,
    ) as exc:

        raise RuntimeError(
            f"Could not read Materials Project cache:\n"
            f"{path}"
        ) from exc


    if (
        payload.get(
            "cache_version"
        )
        != CACHE_VERSION
    ):

        raise RuntimeError(
            "Materials Project cache version mismatch.\n"
            f"File     : {path}\n"
            f"Found    : {payload.get('cache_version')}\n"
            f"Expected : {CACHE_VERSION}"
        )


    if (
        payload.get(
            "query_formula"
        )
        != formula
    ):

        raise RuntimeError(
            "Materials Project cache formula mismatch.\n"
            f"Requested : {formula}\n"
            f"Cached    : {payload.get('query_formula')}"
        )


    records = [
        mp_record_from_dict(
            entry
        )
        for entry in payload.get(
            "entries",
            []
        )
    ]


    metadata = {
        "path":
            str(
                path
            ),

        "retrieved_at":
            payload.get(
                "retrieved_at"
            ),

        "source":
            payload.get(
                "source"
            ),

        "n_entries":
            payload.get(
                "n_entries"
            ),

        "cache_version":
            payload.get(
                "cache_version"
            ),
    }


    return (
        records,
        metadata,
    )

def cache_is_fresh(
    metadata: dict,
    max_age_days: int = DEFAULT_CACHE_MAX_AGE_DAYS,
) -> bool:

    retrieved_at = metadata.get(
        "retrieved_at"
    )


    if retrieved_at is None:

        return False


    try:

        timestamp = datetime.fromisoformat(
            retrieved_at
        )

    except ValueError:

        return False


    if timestamp.tzinfo is None:

        timestamp = timestamp.replace(
            tzinfo=timezone.utc
        )


    age = (
        datetime.now(
            timezone.utc
        )
        - timestamp
    )


    return (
        age
        <= timedelta(
            days=max_age_days
        )
    )

def cache_age_days(
    metadata: dict,
) -> float | None:
    """
    Return the age of cached Materials Project data in days.
    """

    retrieved_at = metadata.get(
        "retrieved_at"
    )


    if retrieved_at is None:

        return None


    try:

        timestamp = datetime.fromisoformat(
            retrieved_at
        )

    except ValueError:

        return None


    if timestamp.tzinfo is None:

        timestamp = timestamp.replace(
            tzinfo=timezone.utc
        )


    age = (
        datetime.now(
            timezone.utc
        )
        - timestamp
    )


    return (
        age.total_seconds()
        / 86400.0
    )

def query_formula_with_provenance(
    formula: str,
    *,
    use_cache: bool = True,
    refresh: bool = False,
    cache_max_age_days: int = DEFAULT_CACHE_MAX_AGE_DAYS,
    cache_dir: Path | None = None,
) -> tuple[
    list[MaterialsProjectRecord],
    MaterialsProjectProvenance,
]:

    ###########################################################################
    # Try cache
    ###########################################################################

    if (
        use_cache
        and
        not refresh
    ):

        cached = read_formula_cache(
            formula,
            cache_dir,
        )


        if cached is not None:

            records, metadata = cached


            if cache_is_fresh(
                metadata,
                cache_max_age_days,
            ):

                provenance = MaterialsProjectProvenance(
                    query_source="cache",

                    retrieved_at=metadata.get(
                        "retrieved_at"
                    ),

                    cache_path=metadata.get(
                        "path"
                    ),

                    cache_age_days=cache_age_days(
                        metadata
                    ),

                    cache_version=metadata.get(
                        "cache_version"
                    ),

                    cache_updated=False,
                )


                return (
                    records,
                    provenance,
                )


    ###########################################################################
    # Live query
    ###########################################################################

    records = query_formula_live(
        formula
    )


    retrieved_at = (
        datetime.now(
            timezone.utc
        )
        .isoformat()
    )


    cache_path = None


    ###########################################################################
    # Write cache
    ###########################################################################

    if use_cache:

        path = write_formula_cache(
            formula,
            records,
            cache_dir,
        )


        cache_path = str(
            path
        )


        #######################################################################
        # Read timestamp from the file we actually wrote.
        #
        # This guarantees provenance agrees with the cache rather than using
        # a separately generated timestamp.
        #######################################################################

        cached = read_formula_cache(
            formula,
            cache_dir,
        )


        if cached is not None:

            _, metadata = cached


            retrieved_at = metadata.get(
                "retrieved_at",
                retrieved_at,
            )


    provenance = MaterialsProjectProvenance(
        query_source="live",

        retrieved_at=retrieved_at,

        cache_path=cache_path,

        cache_age_days=0.0,

        cache_version=(
            CACHE_VERSION
            if use_cache
            else None
        ),

        cache_updated=use_cache,
    )


    return (
        records,
        provenance,
    )

def get_api_key() -> str:

    api_key = os.environ.get(
        "MP_API_KEY"
    )


    if not api_key:

        raise RuntimeError(
            "Materials Project API key not found.\n"
            "Set the MP_API_KEY environment variable."
        )


    return api_key


def query_formula_live(
    formula: str,
) -> list[MaterialsProjectRecord]:
    """
    Query Materials Project for all entries matching an exact
    chemical formula.

    No attempt is made here to choose the 'best' structure.
    """

    api_key = get_api_key()


    fields = [
        "material_id",
        "formula_pretty",
        "energy_above_hull",
        "formation_energy_per_atom",
        "is_stable",
        "symmetry",
        "volume",
        "density",
    ]


    with MPRester(
        api_key
    ) as mpr:

        docs = (
            mpr.materials.summary.search(
                formula=formula,
                fields=fields,
            )
        )


    records = []


    for doc in docs:

        symmetry = getattr(
            doc,
            "symmetry",
            None,
        )


        if symmetry is not None:

            symmetry_symbol = (
                symmetry.symbol
            )

            symmetry_number = (
                symmetry.number
            )

        else:

            symmetry_symbol = None
            symmetry_number = None


        records.append(
            MaterialsProjectRecord(
                material_id=str(
                    doc.material_id
                ),

                formula_pretty=(
                    doc.formula_pretty
                ),

                energy_above_hull_ev_atom=(
                    doc.energy_above_hull
                ),

                formation_energy_per_atom_ev=(
                    doc.formation_energy_per_atom
                ),

                is_stable=(
                    doc.is_stable
                ),

                symmetry_symbol=(
                    symmetry_symbol
                ),

                symmetry_number=(
                    symmetry_number
                ),

                volume_a3=(
                    doc.volume
                ),

                density_g_cm3=(
                    doc.density
                ),
            )
        )


    return records

def query_formula(
    formula: str,
    *,
    use_cache: bool = True,
    refresh: bool = False,
    cache_max_age_days: int = DEFAULT_CACHE_MAX_AGE_DAYS,
    cache_dir: Path | None = None,
) -> list[MaterialsProjectRecord]:
    """
    Query Materials Project with optional local caching.

    Parameters
    ----------
    formula
        Chemical formula to query.

    use_cache
        Read and write the local cache.

    refresh
        Force a live Materials Project query even if a fresh cache exists.

    cache_max_age_days
        Maximum cache age before a live refresh is performed.

    cache_dir
        Optional alternate cache location, primarily useful for testing.
    """

    ###########################################################################
    # Try cache
    ###########################################################################

    if (
        use_cache
        and
        not refresh
    ):

        cached = read_formula_cache(
            formula,
            cache_dir,
        )


        if cached is not None:

            records, metadata = cached


            if cache_is_fresh(
                metadata,
                cache_max_age_days,
            ):

                return records


    ###########################################################################
    # Live query
    ###########################################################################

    records = query_formula_live(
        formula
    )


    ###########################################################################
    # Update cache
    ###########################################################################

    if use_cache:

        write_formula_cache(
            formula,
            records,
            cache_dir,
        )


    return records

from precursor_screen.models import (
    MaterialsProjectRecord,
    PrecursorRecord,
)

def select_zero_kelvin_reference(
    records: list[MaterialsProjectRecord],
) -> tuple[
    MaterialsProjectRecord | None,
    str | None,
]:
    """
    Select a Materials Project entry as a 0 K computational reference.

    Selection policy
    ----------------
    1. Prefer entries explicitly marked stable by Materials Project.
    2. If multiple stable entries exist, select the one with the
       lowest energy above hull.
    3. If no entry is marked stable, select the entry with the
       lowest available energy above hull.
    4. If no usable energy-above-hull information exists, return None.

    Important
    ---------
    This selection identifies a computational 0 K reference.

    It does NOT establish that the selected structure is the
    experimentally observed precursor phase under synthesis,
    storage, or ambient handling conditions.
    """

    if not records:

        return (
            None,
            None,
        )


    ###########################################################################
    # Entries explicitly marked stable by Materials Project
    ###########################################################################

    stable = [
        record
        for record in records
        if record.is_stable is True
    ]


    stable_with_energy = [
        record
        for record in stable
        if record.energy_above_hull_ev_atom
        is not None
    ]


    if stable_with_energy:

        selected = min(
            stable_with_energy,
            key=lambda record:
                record.energy_above_hull_ev_atom,
        )


        reason = (
            "Selected as the Materials Project 0 K reference "
            "because the entry is marked stable and has the "
            "lowest available energy above hull among stable entries."
        )


        return (
            selected,
            reason,
        )


    ###########################################################################
    # A stable entry without Ehull is still preferable to a known
    # metastable entry.
    ###########################################################################

    if stable:

        selected = stable[0]


        reason = (
            "Selected as the Materials Project 0 K reference "
            "because the entry is marked stable. "
            "No energy-above-hull value was available for ranking."
        )


        return (
            selected,
            reason,
        )


    ###########################################################################
    # No MP entry is explicitly marked stable.
    #
    # Fall back to the lowest available Ehull.
    ###########################################################################

    with_energy = [
        record
        for record in records
        if record.energy_above_hull_ev_atom
        is not None
    ]


    if with_energy:

        selected = min(
            with_energy,
            key=lambda record:
                record.energy_above_hull_ev_atom,
        )


        reason = (
            "No queried Materials Project entry was marked stable. "
            "Selected the lowest-energy-above-hull entry as the "
            "0 K computational reference."
        )


        return (
            selected,
            reason,
        )


    ###########################################################################
    # No defensible selection
    ###########################################################################

    return (
        None,
        (
            "No Materials Project entry contained sufficient "
            "stability information to select a 0 K reference."
        ),
    )

def build_precursor_record(
    formula: str,
    *,
    refresh: bool = False,
) -> PrecursorRecord:
    """
    Query Materials Project and construct a precursor record.

    The Materials Project structure selected here is explicitly a
    0 K computational reference, not an experimentally validated
    precursor phase.
    """

    records, provenance = (
        query_formula_with_provenance(
            formula,
            refresh=refresh,
        )
    )


    selected, reason = (
        select_zero_kelvin_reference(
            records
        )
    )


    precursor = PrecursorRecord(
        formula=formula,

        mp_entries=records,

        selected_mp_id=(
            selected.material_id
            if selected is not None
            else None
        ),

        selection_reason=reason,

        mp_provenance=provenance,
    )

    return precursor

def build_precursor_records_for_route(
    route,
    *,
    refresh: bool = False,
) -> list[PrecursorRecord]:
    """
    Build Materials Project precursor records for every precursor
    participating in a candidate route.

    Parameters
    ----------
    route
        Candidate precursor route.

    refresh
        If True, bypass any existing Materials Project cache,
        perform a live query, and update the local cache.

    Notes
    -----
    Selected Materials Project structures are computational 0 K
    references. They are not assumed to be the experimentally
    present precursor phases.
    """

    precursor_records = []


    for component in route.precursors:

        formula = (
            component
            .compound
            .formula
        )


        record = build_precursor_record(
            formula,
            refresh=refresh,
        )


        precursor_records.append(
            record
        )


    return precursor_records
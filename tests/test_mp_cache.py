from datetime import (
    datetime,
    timedelta,
    timezone,
)

import json

from precursor_screen.materials_project import (
    cache_is_fresh,
    cache_path_for_formula,
    read_formula_cache,
    write_formula_cache,
)

from precursor_screen.models import (
    MaterialsProjectRecord,
)

from precursor_screen.materials_project import (
    query_formula_with_provenance,
)

def make_record():

    return MaterialsProjectRecord(
        material_id="mp-test",
        formula_pretty="LiCl",
        energy_above_hull_ev_atom=0.0,
        formation_energy_per_atom_ev=-2.1,
        is_stable=True,
        symmetry_symbol="Fm-3m",
        symmetry_number=225,
        volume_a3=130.0,
        density_g_cm3=2.1,
    )

def test_cache_round_trip(
    tmp_path,
):

    record = make_record()


    path = write_formula_cache(
        "LiCl",
        [
            record
        ],
        cache_dir=tmp_path,
    )


    assert path.exists()


    cached = read_formula_cache(
        "LiCl",
        cache_dir=tmp_path,
    )


    assert cached is not None


    records, metadata = cached


    assert len(records) == 1

    assert (
        records[0]
        == record
    )

    assert (
        metadata[
            "n_entries"
        ]
        == 1
    )

def test_missing_cache(
    tmp_path,
):

    result = read_formula_cache(
        "NaCl",
        cache_dir=tmp_path,
    )


    assert result is None

def test_fresh_cache():

    metadata = {
        "retrieved_at":
            datetime.now(
                timezone.utc
            ).isoformat()
    }


    assert cache_is_fresh(
        metadata,
        max_age_days=30,
    )

def test_expired_cache():

    old = (
        datetime.now(
            timezone.utc
        )
        - timedelta(
            days=31
        )
    )


    metadata = {
        "retrieved_at":
            old.isoformat()
    }


    assert not cache_is_fresh(
        metadata,
        max_age_days=30,
    )

def test_empty_query_is_cached(
    tmp_path,
):

    write_formula_cache(
        "NotARealMaterial",
        [],
        cache_dir=tmp_path,
    )


    cached = read_formula_cache(
        "NotARealMaterial",
        cache_dir=tmp_path,
    )


    assert cached is not None


    records, metadata = cached


    assert records == []

    assert (
        metadata[
            "n_entries"
        ]
        == 0
    )

def test_query_uses_fresh_cache(
    tmp_path,
    monkeypatch,
):

    from precursor_screen import (
        materials_project,
    )


    record = make_record()


    write_formula_cache(
        "LiCl",
        [
            record
        ],
        cache_dir=tmp_path,
    )


    def fail_live_query(
        formula,
    ):

        raise AssertionError(
            "Live Materials Project query should "
            "not have been called."
        )


    monkeypatch.setattr(
        materials_project,
        "query_formula_live",
        fail_live_query,
    )


    records = materials_project.query_formula(
        "LiCl",
        cache_dir=tmp_path,
    )


    assert len(records) == 1

    assert (
        records[0].material_id
        == "mp-test"
    )

def test_refresh_bypasses_cache(
    tmp_path,
    monkeypatch,
):

    from precursor_screen import (
        materials_project,
    )


    cached_record = MaterialsProjectRecord(
        material_id="mp-old",
        formula_pretty="LiCl",
        energy_above_hull_ev_atom=0.0,
        formation_energy_per_atom_ev=-2.0,
        is_stable=True,
        symmetry_symbol="Fm-3m",
        symmetry_number=225,
        volume_a3=130.0,
        density_g_cm3=2.0,
    )


    live_record = MaterialsProjectRecord(
        material_id="mp-new",
        formula_pretty="LiCl",
        energy_above_hull_ev_atom=0.0,
        formation_energy_per_atom_ev=-2.1,
        is_stable=True,
        symmetry_symbol="Fm-3m",
        symmetry_number=225,
        volume_a3=131.0,
        density_g_cm3=2.1,
    )


    ###########################################################################
    # Existing cache
    ###########################################################################

    materials_project.write_formula_cache(
        "LiCl",
        [
            cached_record
        ],
        cache_dir=tmp_path,
    )


    ###########################################################################
    # Mock live MP response
    ###########################################################################

    calls = []


    def fake_live_query(
        formula,
    ):

        calls.append(
            formula
        )

        return [
            live_record
        ]


    monkeypatch.setattr(
        materials_project,
        "query_formula_live",
        fake_live_query,
    )


    ###########################################################################
    # Force refresh
    ###########################################################################

    records = materials_project.query_formula(
        "LiCl",
        refresh=True,
        cache_dir=tmp_path,
    )


    ###########################################################################
    # Live query was actually performed
    ###########################################################################

    assert calls == [
        "LiCl"
    ]


    assert (
        records[0].material_id
        == "mp-new"
    )


    ###########################################################################
    # Cache should now contain the refreshed record
    ###########################################################################

    cached = materials_project.read_formula_cache(
        "LiCl",
        cache_dir=tmp_path,
    )


    assert cached is not None


    cached_records, metadata = cached


    assert (
        cached_records[0].material_id
        == "mp-new"
    )

def test_cached_query_provenance(
    tmp_path,
    monkeypatch,
):

    from precursor_screen import (
        materials_project,
    )


    record = make_record()


    materials_project.write_formula_cache(
        "LiCl",
        [
            record
        ],
        cache_dir=tmp_path,
    )


    def fail_live_query(
        formula,
    ):

        raise AssertionError(
            "Live query should not occur."
        )


    monkeypatch.setattr(
        materials_project,
        "query_formula_live",
        fail_live_query,
    )


    records, provenance = (
        materials_project
        .query_formula_with_provenance(
            "LiCl",
            cache_dir=tmp_path,
        )
    )


    assert len(records) == 1


    assert (
        provenance.query_source
        == "cache"
    )


    assert (
        provenance.cache_updated
        is False
    )


    assert (
        provenance.cache_version
        == 1
    )


    assert (
        provenance.cache_age_days
        is not None
    )

def test_live_query_provenance(
    tmp_path,
    monkeypatch,
):

    from precursor_screen import (
        materials_project,
    )


    record = make_record()


    def fake_live_query(
        formula,
    ):

        return [
            record
        ]


    monkeypatch.setattr(
        materials_project,
        "query_formula_live",
        fake_live_query,
    )


    records, provenance = (
        materials_project
        .query_formula_with_provenance(
            "LiCl",
            refresh=True,
            cache_dir=tmp_path,
        )
    )


    assert len(records) == 1


    assert (
        provenance.query_source
        == "live"
    )


    assert (
        provenance.cache_updated
        is True
    )


    assert (
        provenance.cache_age_days
        == 0.0
    )


    assert (
        provenance.cache_version
        == 1
    )

def test_cached_retrieval_timestamp_is_preserved(
    tmp_path,
):

    record = make_record()


    write_formula_cache(
        "LiCl",
        [
            record
        ],
        cache_dir=tmp_path,
    )


    first = read_formula_cache(
        "LiCl",
        cache_dir=tmp_path,
    )


    assert first is not None


    _, first_metadata = first


    second = read_formula_cache(
        "LiCl",
        cache_dir=tmp_path,
    )


    assert second is not None


    _, second_metadata = second


    assert (
        first_metadata[
            "retrieved_at"
        ]
        ==
        second_metadata[
            "retrieved_at"
        ]
    )
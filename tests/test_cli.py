from precursor_screen.cli import (
    main,
)


def test_cli_li2ohcl(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHCl",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 0

    assert (
        "LiOH + LiCl -> Li2OHCl"
        in captured.out
    )

    assert (
        "Balanced"
        in captured.out
    )

    assert (
        "YES"
        in captured.out
    )


def test_cli_polyatomic(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "Li2OHNH2",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 0

    assert (
        "LiOH + LiNH2 -> Li2OHNH2"
        in captured.out
    )


def test_cli_invalid_formula(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        "sys.argv",
        [
            "precursor-screen",
            "MgO",
        ],
    )


    return_code = main()


    captured = capsys.readouterr()


    assert return_code == 1

    assert (
        "Error:"
        in captured.err
    )

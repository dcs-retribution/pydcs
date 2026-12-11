import textwrap
from pathlib import Path

import dcs.countries
from dcs.liveries.livery import Livery
from dcs.liveries.liverycache import LiveryCache
from dcs.liveries.liveryscanner import LiveryScanner
from dcs.planes import F_16C_50


def test_plane_liveries(tmp_path: Path) -> None:
    dcs_install = tmp_path / "install"
    saved_games = tmp_path / "savedgames"

    viper_liveries = (
        dcs_install
        / "CoreMods/aircraft"
        / F_16C_50.id
        / "Liveries"
        / F_16C_50.livery_name
    )

    foo_livery = viper_liveries / "foo"
    foo_livery.mkdir(parents=True)
    (foo_livery / "description.lua").touch()

    viper_liveries = (
        saved_games
        / "Liveries"
        / F_16C_50.livery_name
    )

    bar_livery = viper_liveries / "bar"
    bar_livery.mkdir(parents=True)
    (bar_livery / "description.lua").touch()

    LiveryCache._cache = LiveryScanner().load_from(str(dcs_install), str(saved_games))

    expected = {
        Livery("foo", "foo", 0, None),
        Livery("bar", "bar", 0, None),
    }
    assert set(F_16C_50.iter_liveries()) == expected


def test_plane_liveries_for_country(tmp_path: Path) -> None:
    dcs_install = tmp_path / "install"
    saved_games = tmp_path / "savedgames"

    viper_liveries = (
        dcs_install
        / "CoreMods/aircraft"
        / F_16C_50.id
        / "Liveries"
        / F_16C_50.livery_name
    )

    foo_livery = viper_liveries / "foo"
    foo_livery.mkdir(parents=True)
    (foo_livery / "description.lua").write_text(
        textwrap.dedent(
            """\
            countries = {"USA", "FRA"}
            """
        )
    )

    bar_livery = viper_liveries / "bar"
    bar_livery.mkdir(parents=True)
    (bar_livery / "description.lua").write_text(
        textwrap.dedent(
            """\
            countries = {"RUS"}
            """
        )
    )

    viper_liveries = (
        saved_games
        / "Liveries"
        / F_16C_50.livery_name
    )

    baz_livery = viper_liveries / "baz"
    baz_livery.mkdir(parents=True)
    (baz_livery / "description.lua").touch()

    LiveryCache._cache = LiveryScanner().load_from(str(dcs_install), str(saved_games))

    expected = {
        Livery("foo", "foo", 0, None),
        Livery("baz", "baz", 0, None),
    }
    assert (
        set(F_16C_50.iter_liveries_for_country(dcs.countries.get_by_short_name("USA")))
        == expected
    )


def test_payload_unknown_global_is_nil(tmp_path: Path) -> None:
    import dcs.lua as lua
    from dcs import task
    from dcs.unittype import FlyingType

    payload_globals = {v.internal_name: v.id for v in task.MainTask.map.values()}
    payload = textwrap.dedent(
        """\
        local unitPayloads = {
            ["name"] = "F-104G",
            ["payloads"] = {
                [1] = {
                    ["name"] = "Tip 2*AIM-9B",
                    ["pylons"] = {},
                    ["tasks"] = {
                        [1] = Intercept,
                        [2] = FOO,
                    },
                },
            },
            ["unitType"] = "F-104G",
        }
        return unitPayloads
        """
    )
    parsed = lua.loads(
        payload,
        _globals=payload_globals,
        unknown_variable_lookup=FlyingType._unknown_payload_global(tmp_path / "F-104G.lua"),
    )
    tasks = parsed["unitPayloads"]["payloads"][1]["tasks"]
    assert tasks[1] == task.Intercept.id
    assert tasks[2] is None

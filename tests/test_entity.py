"""Entity registry commands."""

from unittest.mock import patch

import pytest
from click.testing import CliRunner

from homeassistant_cli.cli import cli


@pytest.mark.parametrize(
    ("args", "updates"),
    [
        (["--name", ""], {"name": None}),
        (["--name", "Light"], {"name": "Light"}),
        (["light.new"], {"new_entity_id": "light.new"}),
    ],
)
def test_entity_rename(args, updates) -> None:
    """Only an explicit empty name should reset the custom name."""
    with (
        patch(
            "homeassistant_cli.remote.get_entity", return_value={"entity_id": "light.old"}
        ),
        patch("homeassistant_cli.remote.wsapi", return_value={}) as send,
    ):
        result = CliRunner().invoke(
            cli,
            ["--output=json", "entity", "rename", "light.old", *args],
            catch_exceptions=False,
        )

    assert result.exit_code == 0
    frame = send.call_args.args[1]
    assert {k: frame[k] for k in ("name", "new_entity_id") if k in frame} == updates

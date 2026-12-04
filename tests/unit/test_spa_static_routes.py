"""Tests for the SPA's public static asset routes."""
import re
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from tornado.web import StaticFileHandler

from beakerhub.handlers import VueSPAHandler, get_override_handlers


def test_public_assets_use_ui_static_directory(tmp_path):
    handlers = get_override_handlers(str(tmp_path))
    public_route = next(handler for handler in handlers if handler[0] == r"/(favicon\.ico|videos/.*)")

    assert public_route[1] is StaticFileHandler
    assert public_route[2] == {"path": str(tmp_path)}
    assert re.fullmatch(public_route[0], "/favicon.ico")
    assert re.fullmatch(public_route[0], "/videos/beaker_demo.mp4")


@pytest.mark.asyncio
@pytest.mark.parametrize("prefix", ["/", "/beaker/"])
async def test_spa_injects_base_before_relative_assets(tmp_path, prefix):
    (tmp_path / "index.html").write_text(
        '<html><head><link href="./beakerhub/static/app.css"></head></html>'
    )
    handler = SimpleNamespace(
        app=SimpleNamespace(beaker_static_path=tmp_path),
        hub=SimpleNamespace(base_url=prefix),
        current_user=None,
        xsrf_token=b"token",
        set_header=Mock(),
        write=Mock(),
    )

    await VueSPAHandler.get(handler)

    html = handler.write.call_args.args[0]
    assert html.index(f'<base href="{prefix}">') < html.index('<link href=')
    assert f'"pathPrefix": "{prefix}"' in html

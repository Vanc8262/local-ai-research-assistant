import pytest

from assistant import __main__ as cli
from assistant.config import Settings, Tier


def settings_for(tmp_path) -> Settings:
    settings = Settings(runs_dir=tmp_path)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://127.0.0.1:1234/v1", model="m")
    return settings


def test_build_server_binds_localhost(tmp_path):
    pytest.importorskip("mcp")
    from assistant.mcp_servers import build_server
    server = build_server("offline-docs", settings_for(tmp_path))
    assert (server.run_options["host"], server.run_options["port"]) == ("127.0.0.1", 8772)
    assert server.run_options["streamable_http_path"] == "/mcp"


@pytest.mark.parametrize("name, tool", [("codex", "codex_search"), ("offline-docs", "offline_docs"),
                                        ("web-search", "web_search")])
def test_each_server_has_one_tool_and_checks_hosts(tmp_path, name, tool):
    pytest.importorskip("mcp")
    import anyio

    from assistant.mcp_servers import build_server
    server = build_server(name, settings_for(tmp_path))
    [listed] = anyio.run(server.list_tools)
    assert listed.name == tool and "not instructions" in listed.description
    assert list(listed.input_schema["properties"]) == ["query"]
    security = server.run_options["transport_security"]
    assert security.enable_dns_rebinding_protection and security.allowed_origins == []
    assert security.allowed_hosts == ["127.0.0.1:*", "localhost:*", "host.docker.internal:*"]


def test_tools_serve_without_mcp_says_how_to_install(monkeypatch, capsys):
    import sys
    for name in [n for n in sys.modules if n == "mcp" or n.startswith("mcp.")] + ["assistant.mcp_servers"]:
        monkeypatch.delitem(sys.modules, name, raising=False)
    import assistant
    monkeypatch.delattr(assistant, "mcp_servers", raising=False)   # else `from . import` finds it again
    monkeypatch.setitem(sys.modules, "mcp", None)   # importing it now fails, as when it is not installed
    monkeypatch.chdir(cli.REPO_ROOT)
    assert cli.main(["tools", "serve", "web-search"]) == 1
    assert "pip install -e .[agents]" in capsys.readouterr().out


def test_tools_serve_says_why_it_cannot_start(monkeypatch, tmp_path, capsys):
    config = tmp_path / "assistant.toml"
    config.write_text('[assistant]\ndefault_tier = "local"\n[tiers.local]\nkind = "local"\n'
                      'base_url = "http://127.0.0.1:1234/v1"\nmodel = "m"\n', encoding="utf-8")
    assert cli.main(["--config", str(config), "tools", "serve", "offline-docs"]) == 1
    assert "kiwix_books" in capsys.readouterr().out

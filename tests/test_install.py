"""boardkit without the plugin: install.sh, and `board doctor` on what it finds.

Each test runs in a home of its own, with a PATH it sets, so nothing here
reads or changes the machine's own installation.
"""
import os
import pathlib
import shutil
import subprocess

import pytest

from boardkit import doctor, skill

ROOT = pathlib.Path(__file__).resolve().parent.parent
GENERATED = skill.GENERATED.splitlines()[0]


@pytest.fixture
def home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    for name in ("CODEX_HOME", "BOARDKIT_HOME", "BOARDKIT_BIN", "XDG_CACHE_HOME"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("PATH", os.environ["PATH"])
    return home


def install(home: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "HOME": str(home), "BOARDKIT_SOURCE": str(ROOT)}
    return subprocess.run(["bash", str(ROOT / "install.sh"), *args], env=env,
                          capture_output=True, text=True, check=True)


def shipped(name: str) -> str:
    return (ROOT / "plugin" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


def test_a_fresh_install_links_board_and_writes_the_skills_for_codex(home):
    install(home)
    board = home / ".local" / "bin" / "board"
    assert f'exec "{home}/.local/share/boardkit/plugin/scripts/board"' in board.read_text()
    for name in skill.SKILLS:
        assert (home / ".codex/skills" / name / "SKILL.md").read_text() == shipped(name)
    # No Claude Code on this machine, so no Claude skills either.
    assert not (home / ".claude").exists()


def test_claude_gets_the_skills_unless_the_plugin_already_carries_them(home):
    (home / ".claude").mkdir()
    install(home)
    assert (home / ".claude/skills/board/SKILL.md").is_file()

    shutil.rmtree(home / ".claude/skills")
    (home / ".claude/plugins/cache/boardkit/boardkit").mkdir(parents=True)
    install(home)
    assert not (home / ".claude/skills").exists()


def test_the_plugin_counts_from_any_marketplace(home):
    """An organisation's marketplace that lists boardkit caches it under its own
    name; its skills load just the same, so a second copy would too."""
    (home / ".claude/plugins/cache/novatix-skills/boardkit").mkdir(parents=True)
    install(home)
    assert not (home / ".claude/skills").exists()
    assert doctor.plugin_marketplace() == "novatix-skills"


def test_board_on_path_runs_the_installed_version(home):
    """The launcher reads the version from the manifest beside it."""
    install(home)
    manifest = (home / ".local/share/boardkit/plugin/.claude-plugin/plugin.json").read_text()
    version = manifest.split('"version"')[1].split('"')[1]
    cache = home / "cache"
    fake = cache / "boardkit" / version / "bin" / "board"
    fake.parent.mkdir(parents=True)
    fake.write_text("#!/usr/bin/env bash\necho fake board \"$@\"\n")
    fake.chmod(0o755)
    gh = cache / "boardkit" / "gh" / "bin" / "gh"
    gh.parent.mkdir(parents=True)
    gh.write_text("#!/usr/bin/env bash\n")
    gh.chmod(0o755)
    out = subprocess.run([str(home / ".local/bin/board"), "--version"],
                         env={**os.environ, "HOME": str(home), "XDG_CACHE_HOME": str(cache)},
                         capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "fake board --version"


def test_uninstall_removes_the_command_and_only_our_skills(home):
    (home / ".claude").mkdir()
    install(home)
    mine = home / ".codex/skills/other/SKILL.md"
    mine.parent.mkdir(parents=True)
    mine.write_text("a person's own skill\n")
    install(home, "--uninstall")
    assert not (home / ".local/bin/board").exists()
    assert not (home / ".local/share/boardkit").exists()
    assert not (home / ".codex/skills/board").exists()
    assert not (home / ".claude/skills/board").exists()
    assert mine.is_file()


def on_path(monkeypatch, *directories: pathlib.Path) -> None:
    monkeypatch.setenv("PATH", os.pathsep.join(map(str, directories)))


def executable(path: pathlib.Path) -> pathlib.Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n")
    path.chmod(0o755)
    return path


def test_doctor_is_clean_after_an_install_of_this_boardkit(home, monkeypatch):
    install(home)
    on_path(monkeypatch, home / ".local/bin")
    assert doctor.findings(None) == []


def test_doctor_names_skills_written_by_another_boardkit(home, monkeypatch):
    install(home)
    on_path(monkeypatch, home / ".local/bin")
    old = home / ".codex/skills/board/SKILL.md"
    old.write_text(old.read_text().replace("Reads are free", "Reads cost"))
    (problem,) = doctor.findings(None)
    assert str(old) in problem and "board self update" in problem


def test_doctor_names_every_board_on_path_and_which_wins(home, monkeypatch):
    install(home)
    uv = executable(home / ".local/share/uv/tools/boardkit/bin/board")
    on_path(monkeypatch, uv.parent, home / ".local/bin")
    (problem,) = doctor.findings(None)
    assert "2 `board` commands" in problem
    assert problem.index("uv tool install") < problem.index("install.sh")


def test_doctor_names_skill_copies_kept_in_a_repository(home, monkeypatch, tmp_path):
    plugin = home / ".claude/plugins/cache/boardkit/boardkit/0.4.13"
    on_path(monkeypatch, executable(plugin / "scripts/board").parent)
    repo = tmp_path / "repo"
    copy = repo / ".claude/skills/board/SKILL.md"
    copy.parent.mkdir(parents=True)
    copy.write_text(skill.render("board"))
    (problem,) = doctor.findings(repo)
    assert str(copy) in problem and "Delete" in problem


def test_doctor_says_when_there_is_no_board_at_all(home, monkeypatch, tmp_path):
    on_path(monkeypatch, tmp_path / "empty")
    (problem,) = doctor.findings(None)
    assert "no `board` on PATH" in problem


def test_board_mentions_problems_once_a_day_on_stderr(home, monkeypatch, capsys, tmp_path):
    monkeypatch.delenv("BOARDKIT_NO_DOCTOR")
    on_path(monkeypatch, tmp_path / "empty")
    doctor.nudge(None)
    assert "no `board` on PATH" in capsys.readouterr().err
    doctor.nudge(None)
    assert capsys.readouterr().err == ""


def test_the_install_script_is_valid_bash():
    subprocess.run(["bash", "-n", str(ROOT / "install.sh")], check=True)
    assert GENERATED in shipped("board")


def fake_plugin(home: pathlib.Path, version: str, market: str = "novatix-skills") -> None:
    scripts = home / ".claude/plugins/cache" / market / "boardkit" / version / "scripts"
    scripts.mkdir(parents=True)
    board = scripts / "board"
    board.write_text(f'#!/bin/sh\necho "{version} $*"\n')
    board.chmod(0o755)


def test_self_link_runs_the_plugins_newest_board_and_follows_updates(home, monkeypatch):
    fake_plugin(home, "0.5.3")
    fake_plugin(home, "0.4.12", market="boardkit")
    assert doctor.link() == 0
    link = home / ".local/bin/board"
    env = {**os.environ, "HOME": str(home)}

    def run() -> str:
        return subprocess.run([str(link), "sync"], env=env, capture_output=True,
                              text=True, check=True).stdout.strip()

    assert run() == "0.5.3 sync"
    fake_plugin(home, "0.5.10")
    assert run() == "0.5.10 sync"


def test_self_link_says_how_to_reach_it_when_its_folder_is_not_on_path(home, monkeypatch, capsys):
    fake_plugin(home, "0.5.3")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    assert doctor.link() == 0
    assert 'export PATH="' in capsys.readouterr().out


def test_self_link_leaves_a_board_it_did_not_write(home, capsys):
    fake_plugin(home, "0.5.3")
    other = home / ".local/bin/board"
    other.parent.mkdir(parents=True)
    other.write_text("#!/bin/sh\necho mine\n")
    assert doctor.link() == 1
    assert other.read_text() == "#!/bin/sh\necho mine\n"


def test_self_link_needs_the_plugin(home):
    assert doctor.link() == 1
    assert not (home / ".local/bin/board").exists()


def test_doctor_does_not_count_the_plugin_link_as_a_second_board(home, monkeypatch):
    fake_plugin(home, "0.5.3")
    doctor.link()
    scripts = home / ".claude/plugins/cache/novatix-skills/boardkit/0.5.3/scripts"
    monkeypatch.setenv("PATH", f"{scripts}:{home / '.local/bin'}:/usr/bin:/bin")
    assert not any("commands on PATH" in p for p in doctor.findings(None))


def test_the_session_hook_links_only_when_nothing_is_there(home, monkeypatch, capsys):
    fake_plugin(home, "0.5.3")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    assert doctor.link(if_missing=True) == 0
    assert doctor.LINK_MARK in (home / ".local/bin/board").read_text()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("existing", ["file", "symlink", "broken symlink"])
def test_nothing_already_at_the_path_is_overwritten(home, monkeypatch, tmp_path, existing):
    fake_plugin(home, "0.5.3")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    path = home / ".local/bin/board"
    path.parent.mkdir(parents=True)
    target = tmp_path / "elsewhere"
    if existing == "file":
        path.write_text("#!/bin/sh\necho mine\n")
    else:
        if existing == "symlink":
            target.write_text("#!/bin/sh\necho mine\n")
        path.symlink_to(target)
    for if_missing in (True, False):
        doctor.link(if_missing=if_missing)
        assert path.is_symlink() == (existing != "file")
        if existing != "broken symlink":
            assert path.read_text() == "#!/bin/sh\necho mine\n"
    assert existing != "broken symlink" or not target.exists()


def test_the_session_hook_stays_away_when_another_board_is_on_path(home, monkeypatch, tmp_path):
    fake_plugin(home, "0.5.3")
    other = tmp_path / "otherbin"
    other.mkdir()
    (other / "board").write_text("#!/bin/sh\n")
    (other / "board").chmod(0o755)
    monkeypatch.setenv("PATH", f"{other}:/usr/bin:/bin")
    assert doctor.link(if_missing=True) == 0
    assert not (home / ".local/bin/board").exists()


def test_doctor_says_when_the_link_is_not_on_path(home, monkeypatch):
    fake_plugin(home, "0.5.3")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    doctor.link(if_missing=True)
    assert any("not on PATH" in p for p in doctor.findings(None))

"""Tests for TOML-based version and dependency update functions."""

from pathlib import Path
import re
from textwrap import dedent

from aurocrew_devtools import cli as devtools_cli
from aurocrew_devtools.cli import (
    _DEFAULT_WORKSPACE_PACKAGES,
    _pin_aurocrew_deps,
    _repin_aurocrew_install,
    _validate_deployment_repo_aurocrew_pin,
    update_pyproject_dependencies,
    update_pyproject_version,
    update_template_dependencies,
)
import pytest
import tomlkit


def test_release_updates_crew_and_flow_canary_repositories(monkeypatch) -> None:
    updates = []
    monkeypatch.setattr(
        devtools_cli,
        "_update_deployment_test_repo",
        lambda repo, version, is_prerelease: updates.append(
            (repo, version, is_prerelease)
        ),
    )

    devtools_cli._update_deployment_test_repos("2.0.0a1", True)

    assert updates == [
        ("aurocrewInc/crew_deployment_test", "2.0.0a1", True),
        ("aurocrewInc/flow_deployment_test", "2.0.0a1", True),
    ]


def test_deployment_repo_validation_rejects_missing_aurocrew_pin(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="No effective Aurocrew dependency"):
        _validate_deployment_repo_aurocrew_pin(
            tmp_path,
            '[project]\ndependencies = ["requests>=2"]\n',
            "2.0.0",
        )


def test_deployment_repo_validation_accepts_workflow_pin(tmp_path: Path) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text('run: uv pip install "aurocrew[a2a]==2.0.0"\n')

    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        '[project]\ndependencies = ["requests>=2"]\n',
        "2.0.0",
    )


@pytest.mark.parametrize(
    "run_value",
    [
        "'uv pip install \"aurocrew==2.0.0\"'",
        '"uv pip install \\"aurocrew==2.0.0\\""',
    ],
)
def test_deployment_repo_validation_accepts_quoted_workflow_pin(
    tmp_path: Path,
    run_value: str,
) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text(
        f"run: {run_value}\n",
        encoding="utf-8",
    )

    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        '[project]\ndependencies = ["requests>=2"]\n',
        "2.0.0",
    )


def test_deployment_repo_validation_rejects_mixed_versions(tmp_path: Path) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text('run: uv pip install "aurocrew[a2a]==2.0.0"\n')

    with pytest.raises(RuntimeError, match=r"must all pin 2\.0\.0"):
        _validate_deployment_repo_aurocrew_pin(
            tmp_path,
            '[project]\ndependencies = ["aurocrew==1.0.0"]\n',
            "2.0.0",
        )


def test_deployment_repo_validation_ignores_comments_and_echo(tmp_path: Path) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text(
        'run: echo "aurocrew==2.0.0"\n# run: pip install aurocrew==2.0.0\n'
    )

    with pytest.raises(RuntimeError, match="No effective Aurocrew dependency"):
        _validate_deployment_repo_aurocrew_pin(
            tmp_path,
            '[project]\ndependencies = ["requests>=2"]\n',
            "2.0.0",
        )


def test_deployment_repo_validation_ignores_pyproject_comment_pin(
    tmp_path: Path,
) -> None:
    with pytest.raises(RuntimeError, match=r"must all pin 2\.0\.0"):
        _validate_deployment_repo_aurocrew_pin(
            tmp_path,
            (
                "# documented pin: aurocrew==2.0.0\n"
                '[project]\ndependencies = ["aurocrew>=1.0"]\n'
            ),
            "2.0.0",
        )


def test_deployment_repo_validation_accepts_spaced_extras_and_marker(
    tmp_path: Path,
) -> None:
    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        (
            "[project]\ndependencies = [\n"
            "  \"aurocrew[tools, embeddings]==2.0.0; python_version >= '3.10'\",\n"
            "]\n"
        ),
        "2.0.0",
    )


def test_deployment_repo_validation_reads_multiline_workflow_install(
    tmp_path: Path,
) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text(
        "steps:\n"
        "  - name: Install\n"
        "    run: |\n"
        "      uv pip install \\\n"
        "        \"aurocrew[tools, embeddings]==2.0.0; python_version >= '3.10'\"\n"
    )

    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        '[project]\ndependencies = ["requests>=2"]\n',
        "2.0.0",
    )


def test_deployment_repo_validation_reads_install_after_comment(
    tmp_path: Path,
) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text(
        "steps:\n"
        "  - name: Install\n"
        "    run: |\n"
        "      # Install the canary dependency\n"
        '      uv pip install "aurocrew==2.0.0"\n',
        encoding="utf-8",
    )

    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        '[project]\ndependencies = ["requests>=2"]\n',
        "2.0.0",
    )


def test_deployment_repo_validation_reads_folded_workflow_install(
    tmp_path: Path,
) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "test.yml").write_text(
        "steps:\n"
        "  - name: Install\n"
        "    run: >\n"
        "      uv pip install\n"
        '      "aurocrew==2.0.0"\n',
        encoding="utf-8",
    )

    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        '[project]\ndependencies = ["requests>=2"]\n',
        "2.0.0",
    )


def test_deployment_repo_validation_skips_non_file_workflow_entries(
    tmp_path: Path,
) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ignored.yml").mkdir()
    (workflows / "test.yaml").write_text(
        '# UTF-8 workflow: déploiement\nrun: uv pip install "aurocrew==2.0.0"\n',
        encoding="utf-8",
    )

    _validate_deployment_repo_aurocrew_pin(
        tmp_path,
        '[project]\ndependencies = ["requests>=2"]\n',
        "2.0.0",
    )


class TestUpdatePyprojectVersion:
    def test_updates_version(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project]
            name = "my-pkg"
            version = "1.0.0"
        """)
        )

        assert update_pyproject_version(pyproject, "2.0.0") is True
        assert 'version = "2.0.0"' in pyproject.read_text()

    def test_returns_false_when_already_current(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project]
            name = "my-pkg"
            version = "1.0.0"
        """)
        )

        assert update_pyproject_version(pyproject, "1.0.0") is False

    def test_returns_false_when_no_project_section(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text("[tool.ruff]\nline-length = 88\n")

        assert update_pyproject_version(pyproject, "1.0.0") is False

    def test_returns_false_when_version_is_dynamic(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project]
            name = "my-pkg"
            dynamic = ["version"]
        """)
        )

        assert update_pyproject_version(pyproject, "1.0.0") is False
        assert 'version = "1.0.0"' not in pyproject.read_text()

    def test_returns_false_for_missing_file(self, tmp_path: Path) -> None:
        assert update_pyproject_version(tmp_path / "nope.toml", "1.0.0") is False

    def test_preserves_comments_and_formatting(self, tmp_path: Path) -> None:
        content = dedent("""\
            # This is important
            [project]
            name = "my-pkg"
            version = "1.0.0"  # current version
            description = "A package"
        """)
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(content)

        update_pyproject_version(pyproject, "2.0.0")
        result = pyproject.read_text()

        assert "# This is important" in result
        assert 'description = "A package"' in result


class TestPinAurocrewDeps:
    def test_pins_exact_version(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew==1.0.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew==2.0.0"' in result

    def test_pins_minimum_version(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew>=1.0.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew==2.0.0"' in result
        assert ">=" not in result

    def test_pins_with_tools_extra(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew[tools]==1.0.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew[tools]==2.0.0"' in result

    def test_leaves_unrelated_deps_alone(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "requests>=2.0",
                "aurocrew==1.0.0",
                "click~=8.1",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"requests>=2.0"' in result
        assert '"click~=8.1"' in result

    def test_handles_optional_dependencies(self) -> None:
        content = dedent("""\
            [project]
            dependencies = []

            [project.optional-dependencies]
            tools = [
                "aurocrew[tools]>=1.0.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "3.0.0")
        assert '"aurocrew[tools]==3.0.0"' in result

    def test_handles_multiple_aurocrew_entries(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew==1.0.0",
                "aurocrew[tools]==1.0.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew==2.0.0"' in result
        assert '"aurocrew[tools]==2.0.0"' in result

    def test_preserves_arbitrary_extras(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew[a2a]==1.0.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew[a2a]==2.0.0"' in result

    def test_no_deps_returns_unchanged(self) -> None:
        content = dedent("""\
            [project]
            name = "empty"
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert "empty" in result

    def test_skips_aurocrew_without_version_specifier(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew-tools~=1.0",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew-tools~=1.0"' in result

    def test_skips_aurocrew_extras_without_pin(self) -> None:
        content = dedent("""\
            [project]
            dependencies = [
                "aurocrew[tools]",
            ]
        """)
        result = _pin_aurocrew_deps(content, "2.0.0")
        assert '"aurocrew[tools]"' in result
        assert "==" not in result


class TestRepinAurocrewInstall:
    def test_repins_a2a_extra(self) -> None:
        result = _repin_aurocrew_install('uv pip install "aurocrew[a2a]==1.14.0"', "2.0.0")
        assert result == 'uv pip install "aurocrew[a2a]==2.0.0"'

    def test_repins_tools_extra(self) -> None:
        result = _repin_aurocrew_install('uv pip install "aurocrew[tools]==1.0.0"', "3.0.0")
        assert result == 'uv pip install "aurocrew[tools]==3.0.0"'

    def test_leaves_unrelated_commands_alone(self) -> None:
        cmd = "uv pip install requests"
        assert _repin_aurocrew_install(cmd, "2.0.0") == cmd

    def test_handles_multiple_pins(self) -> None:
        cmd = 'pip install "aurocrew[a2a]==1.0.0" "aurocrew[tools]==1.0.0"'
        result = _repin_aurocrew_install(cmd, "2.0.0")
        assert result == 'pip install "aurocrew[a2a]==2.0.0" "aurocrew[tools]==2.0.0"'

    def test_preserves_surrounding_text(self) -> None:
        cmd = 'echo hello && uv pip install "aurocrew[a2a]==1.14.0" && echo done'
        result = _repin_aurocrew_install(cmd, "2.0.0")
        assert (
            result == 'echo hello && uv pip install "aurocrew[a2a]==2.0.0" && echo done'
        )

    def test_no_version_specifier_unchanged(self) -> None:
        cmd = 'pip install "aurocrew[tools]>=1.0"'
        assert _repin_aurocrew_install(cmd, "2.0.0") == cmd


class TestUpdatePyprojectDependencies:
    def test_default_packages_cover_all_workspace_members(self) -> None:
        """Every workspace member must be in the default rewrite list.

        Without this, a version bump silently leaves stale pins behind for any
        workspace package missing from the list (see incident with 1.14.5a5).
        """
        import tomlkit

        workspace_root = Path(__file__).resolve().parents[3]
        root_pyproject = (workspace_root / "pyproject.toml").read_text()

        members = tomlkit.parse(root_pyproject)["tool"]["uv"]["workspace"]["members"]
        expected = {
            tomlkit.parse((workspace_root / m / "pyproject.toml").read_text())[
                "project"
            ]["name"]
            for m in members
        }

        assert expected.issubset(set(_DEFAULT_WORKSPACE_PACKAGES))

    def test_rewrites_all_workspace_pins(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project]
            dependencies = [
                "aurocrew-core==1.0.0",
                "aurocrew-cli==1.0.0",
                "requests>=2.0",
            ]

            [project.optional-dependencies]
            tools = [
                "aurocrew-tools==1.0.0",
            ]
            files = [
                "aurocrew-files==1.0.0",
            ]
        """)
        )

        assert update_pyproject_dependencies(pyproject, "2.0.0") is True
        result = pyproject.read_text()
        assert '"aurocrew-core==2.0.0"' in result
        assert '"aurocrew-cli==2.0.0"' in result
        assert '"aurocrew-tools==2.0.0"' in result
        assert '"aurocrew-files==2.0.0"' in result
        assert '"requests>=2.0"' in result

    def test_bumps_aurocrew_files_in_file_processing_extra(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project.optional-dependencies]
            file-processing = [
                "aurocrew-files==1.0.0",
            ]
        """)
        )

        assert update_pyproject_dependencies(pyproject, "2.0.0")
        assert pyproject.read_text() == dedent("""\
            [project.optional-dependencies]
            file-processing = [
                "aurocrew-files==2.0.0",
            ]
        """)

    def test_release_bump_moves_every_sibling_pin_in_aurocrew(
        self, tmp_path: Path
    ) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(_AUROCREW_PYPROJECT.read_text())

        update_pyproject_dependencies(pyproject, "99.0.0")

        assert _sibling_pins(pyproject) == {
            "aurocrew-cli": "99.0.0",
            "aurocrew-core": "99.0.0",
            "aurocrew-files": "99.0.0",
            "aurocrew-tools": "99.0.0",
        }

    def test_bumps_a_pin_with_extras_and_keeps_them(self, tmp_path: Path) -> None:
        """`aurocrew[spreadsheets]` pins `aurocrew-files[spreadsheets]==`; a pin the
        bump missed would leave every later release asking for an old version."""
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project.optional-dependencies]
            spreadsheets = [
                "aurocrew-files[spreadsheets]==1.0.0",
                "aurocrew-tools[a,b] == 1.0.0",
                'aurocrew-core==1.0.0',
                "aurocrew-files==1.0.0; python_version >= '3.11'",
            ]
        """)
        )

        assert update_pyproject_dependencies(pyproject, "2.0.0")
        assert pyproject.read_text() == dedent("""\
            [project.optional-dependencies]
            spreadsheets = [
                "aurocrew-files[spreadsheets]==2.0.0",
                "aurocrew-tools[a,b] == 2.0.0",
                'aurocrew-core==2.0.0',
                "aurocrew-files==2.0.0; python_version >= '3.11'",
            ]
        """)

    def test_every_pin_on_one_line_is_bumped(self, tmp_path: Path) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            'spreadsheets = ["aurocrew-files[spreadsheets]==1.0.0", "aurocrew-tools==1.0.0"]\n'
        )

        assert update_pyproject_dependencies(pyproject, "2.0.0")
        assert pyproject.read_text() == (
            'spreadsheets = ["aurocrew-files[spreadsheets]==2.0.0", "aurocrew-tools==2.0.0"]\n'
        )

    def test_a_longer_name_ending_in_a_package_is_left_alone(
        self, tmp_path: Path
    ) -> None:
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text('dependencies = ["acme-aurocrew-tools==1.0.0"]\n')

        assert not update_pyproject_dependencies(pyproject, "2.0.0")
        assert pyproject.read_text() == 'dependencies = ["acme-aurocrew-tools==1.0.0"]\n'

    def test_leaves_bare_aurocrew_pin_alone(self, tmp_path: Path) -> None:
        """`aurocrew==` must not collide with `aurocrew-core==` etc."""
        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            dedent("""\
            [project]
            dependencies = [
                "aurocrew==1.0.0",
                "aurocrew-core==1.0.0",
            ]
        """)
        )

        update_pyproject_dependencies(pyproject, "2.0.0")
        result = pyproject.read_text()
        assert '"aurocrew==2.0.0"' in result
        assert '"aurocrew-core==2.0.0"' in result


class TestUpdateTemplateDependencies:
    def test_updates_jinja_template(self, tmp_path: Path) -> None:
        """Template pyproject.toml files with Jinja placeholders should not break."""
        tpl = tmp_path / "crew" / "pyproject.toml"
        tpl.parent.mkdir()
        tpl.write_text(
            dedent("""\
            [project]
            name = "{{folder_name}}"
            version = "0.1.0"
            dependencies = [
                "aurocrew[tools]==1.14.0"
            ]

            [project.scripts]
            {{folder_name}} = "{{folder_name}}.main:run"
        """)
        )

        updated = update_template_dependencies(tmp_path, "2.0.0")

        assert len(updated) == 1
        content = tpl.read_text()
        assert '"aurocrew[tools]==2.0.0"' in content
        assert "{{folder_name}}" in content

    def test_updates_bare_aurocrew(self, tmp_path: Path) -> None:
        tpl = tmp_path / "pyproject.toml"
        tpl.write_text('dependencies = [\n    "aurocrew==1.0.0"\n]\n')

        updated = update_template_dependencies(tmp_path, "3.0.0")

        assert len(updated) == 1
        assert '"aurocrew==3.0.0"' in tpl.read_text()

    def test_skips_unrelated_deps(self, tmp_path: Path) -> None:
        tpl = tmp_path / "pyproject.toml"
        tpl.write_text('dependencies = [\n    "requests>=2.0"\n]\n')

        updated = update_template_dependencies(tmp_path, "2.0.0")

        assert len(updated) == 0
        assert '"requests>=2.0"' in tpl.read_text()


_AUROCREW_PYPROJECT = Path(__file__).parents[2] / "aurocrew" / "pyproject.toml"


def _sibling_pins(pyproject: Path) -> dict[str, str]:
    """Map each workspace sibling aurocrew requires (core or extra) to its pin."""
    project = tomlkit.parse(pyproject.read_text())["project"]
    requirements = [str(r) for r in project["dependencies"]]
    for extra in project["optional-dependencies"].values():
        requirements.extend(str(r) for r in extra)
    pins: dict[str, str] = {}
    for requirement in requirements:
        name, _, pin = requirement.partition("==")
        name = name.split("[")[0].strip()
        if name in _DEFAULT_WORKSPACE_PACKAGES and name != "aurocrew":
            pins[name] = pin
    return pins


def test_aurocrew_pins_every_workspace_sibling_to_its_own_version() -> None:
    # An unpinned sibling lets consumers' lockfiles keep an old release, as
    # aurocrew-files 1.15.29 (with a vulnerable pypdf) did under aurocrew 1.15.34.
    version = _aurocrew_version()
    assert _sibling_pins(_AUROCREW_PYPROJECT) == {
        "aurocrew-cli": version,
        "aurocrew-core": version,
        "aurocrew-files": version,
        "aurocrew-tools": version,
    }


def _aurocrew_version() -> str:
    init = _AUROCREW_PYPROJECT.parent / "src" / "aurocrew" / "__init__.py"
    match = re.search(r'__version__\s*=\s*"([^"]+)"', init.read_text())
    assert match is not None
    return match.group(1)

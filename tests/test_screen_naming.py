"""The user-facing feature name is Screen, and the MCP contract is unchanged."""

import json
import re
import unittest
from pathlib import Path

from sieve_mcp import __version__
from sieve_mcp import server


ROOT = Path(__file__).resolve().parents[1]

# The retired product label. The pieces stay separate so this file does not
# contain the label as a searchable phrase.
_RETIRED_LABEL = re.compile(
    "quick" + r"[\s\-_]?screen" + "s?",
    re.IGNORECASE,
)

_TOOL_NAMES = (
    "sieve_dataroom_add",
    "sieve_dataroom",
    "sieve_screen",
    "sieve_status",
    "sieve_results",
    "sieve_deals",
    "sieve_memo",
    "sieve_usage",
)

_REGISTRY_DESCRIPTION = (
    "Sieve Invest, for investors. "
    "148-scoring-point rubric (68 scored questions)."
)

_TEXT_SUFFIXES = {".md", ".py", ".toml", ".yaml", ".yml", ".json", ".txt"}
_SKIP_DIRECTORIES = {".git", ".venv", "dist", "__pycache__"}


def _repository_label_hits() -> list[str]:
    """Return path:line hits for the retired feature label."""
    hits: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(
            part in _SKIP_DIRECTORIES or part.endswith(".egg-info")
            for part in path.parts
        ):
            continue
        if path.suffix.lower() not in _TEXT_SUFFIXES and path.name != "Dockerfile":
            continue
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), start=1):
            if _RETIRED_LABEL.search(line):
                hits.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
    return hits


class ScreenNamingTests(unittest.IsolatedAsyncioTestCase):
    """Docs say Screen. Clients still call the same tools on the same server."""

    def test_server_name_stays_compatible(self) -> None:
        """Existing clients receive the same connect-time server name."""
        self.assertEqual(server.mcp.name, "Sieve AI Due Diligence")

    def test_release_metadata_versions_match(self) -> None:
        """Project metadata, runtime, and registry describe the same release."""
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        # Read the static project version without requiring tomllib on Python 3.10.
        project_table = pyproject.split("[project]\n", 1)[1].split("\n[", 1)[0]
        versions = re.findall(r'^version\s*=\s*"([^"]+)"\s*$', project_table, re.MULTILINE)
        self.assertEqual(versions, [__version__])

        manifest = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], __version__)
        self.assertEqual(len(manifest["packages"]), 1)
        self.assertEqual(manifest["packages"][0]["version"], __version__)

    def test_registry_description_stays_within_100_characters(self) -> None:
        """server.json description matches the registry schema maxLength of 100."""
        manifest = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
        description = manifest["description"]
        self.assertEqual(description, _REGISTRY_DESCRIPTION)
        self.assertLessEqual(len(description), 100)
        self.assertGreaterEqual(len(description), 1)
        self.assertIsNone(_RETIRED_LABEL.search(description))

    def test_package_and_readme_keep_the_verified_product_claims(self) -> None:
        """Outside research, evidence, pages, and the brand stay in the public copy."""
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        openapi = (ROOT / "openapi-spec.yaml").read_text(encoding="utf-8")
        instructions = server.mcp.instructions or ""

        for text in (pyproject, readme, instructions):
            self.assertIn("Sieve Invest", text)
            self.assertNotIn("by ArceusX", text)
            self.assertIn("deck-page references when available", text)
            self.assertIn("148-scoring-point rubric (68 scored questions)", text)
            self.assertIn(
                "Screen checks up to three material claims against outside sources, "
                "one web search each; a claim it can't check stays not verified.",
                text,
            )
            self.assertNotIn("outside research is enabled", text)

        self.assertIn('"screen"', pyproject)
        self.assertIn("Screen is a feature inside Sieve Invest.", readme)
        self.assertIn("`external_evidence`", readme)
        self.assertIn("one web search each, so up to three web searches per screen", readme)
        self.assertIn("On by default; MCP clients have no setting for it.", readme)
        self.assertIn(
            "Screen checks up to three material claims against outside sources, "
            "one web search each; a claim it can't check stays not verified.",
            openapi,
        )
        self.assertIn("one web search each", server.sieve_screen.__doc__ or "")
        self.assertIn("YES, MAYBE or NO", instructions)
        self.assertIn("external evidence when available", instructions)
        self.assertIn("external_evidence", server.sieve_results.__doc__ or "")
        self.assertIn("Meeting suggestion: YES, MAYBE or NO", openapi)
        self.assertIn("title: Sieve Invest Screen API", openapi)
        self.assertNotIn("by ArceusX", openapi)

    async def test_registered_tools_keep_names_and_have_no_retired_parameters(self) -> None:
        """Existing tool names stay registered. Nothing needs a compatibility alias."""
        tools = await server.mcp.list_tools()
        names = [tool.name for tool in tools]
        self.assertCountEqual(names, _TOOL_NAMES)
        self.assertEqual(len(names), len(set(names)))

        for tool in tools:
            self.assertIsNone(_RETIRED_LABEL.search(tool.name))
            self.assertIsNone(_RETIRED_LABEL.search(tool.description or ""))
            properties = (tool.parameters or {}).get("properties", {})
            for parameter in properties:
                self.assertIsNone(
                    _RETIRED_LABEL.search(parameter),
                    msg=f"{tool.name} parameter {parameter}",
                )

        results = next(tool for tool in tools if tool.name == "sieve_results")
        description = " ".join((results.description or "").split())
        self.assertIn("deck-page references when available", description)
        self.assertIn(
            "External evidence on up to three material claims is included when available.",
            description,
        )
        self.assertIn("external_evidence", server.sieve_results.__doc__ or "")

    def test_repository_text_does_not_use_the_retired_feature_label(self) -> None:
        """Docs, metadata, and source no longer use the retired feature label."""
        self.assertEqual(_repository_label_hits(), [])


if __name__ == "__main__":
    unittest.main()

"""Check that the Claude Code marketplace manifest matches the skills on disk."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MarketplaceTest(unittest.TestCase):
    def setUp(self):
        text = (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        self.manifest = json.loads(text)

    def test_marketplace_metadata(self):
        self.assertEqual(self.manifest["name"], "mdraf1-skills")
        self.assertTrue(self.manifest["owner"]["name"])

    def skill_plugins(self):
        return [p for p in self.manifest["plugins"] if p["source"] == "./"]

    def bundled_plugins(self):
        return [p for p in self.manifest["plugins"] if p["source"] != "./"]

    def test_one_plugin_per_skill(self):
        on_disk = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
        plugins = self.skill_plugins()
        self.assertEqual({p["name"] for p in plugins}, on_disk)
        self.assertEqual(len(plugins), len(on_disk))
        for plugin in plugins:
            name = plugin["name"]
            self.assertEqual(plugin["source"], "./")
            self.assertIs(plugin["strict"], False)
            self.assertEqual(plugin["skills"], [f"./skills/{name}"])
            self.assertTrue(plugin["description"])
            self.assertTrue((ROOT / "skills" / name / "SKILL.md").is_file())
            # The version comes from the root plugin.json, the single source of truth.
            self.assertNotIn("version", plugin)

    def test_bundled_plugins(self):
        """Plugins with hooks live in plugins/<name>/ and are defined, version included, by their marketplace entry."""
        on_disk = {p.name for p in (ROOT / "plugins").iterdir() if p.is_dir()} if (ROOT / "plugins").is_dir() else set()
        plugins = self.bundled_plugins()
        self.assertEqual({p["name"] for p in plugins}, on_disk)
        names = [p["name"] for p in self.manifest["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        for plugin in plugins:
            name = plugin["name"]
            self.assertEqual(plugin["source"], f"./plugins/{name}")
            self.assertTrue(plugin["description"])
            self.assertIs(plugin["strict"], False)
            self.assertRegex(plugin.get("version", ""), r"^\d+\.\d+\.\d+$")
            folder = ROOT / "plugins" / name
            for skill in (folder / "skills").iterdir():
                self.assertTrue((skill / "SKILL.md").is_file(), skill)
            hooks = folder / "hooks" / "hooks.json"
            if hooks.exists():
                config = json.loads(hooks.read_text(encoding="utf-8"))
                for entries in config["hooks"].values():
                    for entry in entries:
                        for hook in entry["hooks"]:
                            script = hook["command"].split("${CLAUDE_PLUGIN_ROOT}/", 1)[1].split('"')[0]
                            self.assertTrue((folder / script).is_file(), script)

    def test_no_nested_plugin_manifest(self):
        """Plugins with source "./" bundle the whole repo, so any nested manifest makes all of them invalid."""
        nested = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob(".claude-plugin/plugin.json")]
        self.assertEqual(nested, [])


if __name__ == "__main__":
    unittest.main()

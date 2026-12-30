import json
from pathlib import Path
import tempfile
import tomllib
import unittest

from codex_profile import profile


class ProfileTests(unittest.TestCase):
    def test_package_covers_every_shortcut_except_the_router_and_explicit_keeps(self):
        repo = Path(__file__).parent
        skills = repo / "plugins/codex/skills"
        catalog = json.loads((repo / "sync.json").read_bytes())
        for keep in ([], ["tdd", "arena"]):
            entries = tomllib.loads(profile(skills, catalog, keep))["skills"]["config"]
            expected = set(catalog["skills"]) - {"poteto-mode", *keep}
            self.assertEqual(len(entries), len(expected))
            self.assertEqual({Path(e["path"]) for e in entries},
                             {skills / name / "SKILL.md" for name in expected})
            self.assertTrue(all(e["enabled"] is False for e in entries))
        with self.assertRaises(ValueError):
            profile(skills, catalog, ["typo"])

    def test_standalone_rejects_missing_content_and_name_collisions(self):
        catalog = {"skills": ["poteto-mode", "tdd"], "playbooks": ["bug-fix"]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "测试 folder"
            skills = root / "entries"
            for name in [*catalog["skills"], "unrelated"]:
                source = root / "skills" / name / "SKILL.md"
                source.parent.mkdir(parents=True)
                source.write_text("original", encoding="utf-8")
                entry = skills / name / "SKILL.md"
                entry.parent.mkdir(parents=True)
                entry.write_text(f"# Codex · ${name}\n原版根目录 `{root.as_posix()}`\n"
                                 f"本次原文 `{source.as_posix()}`\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "playbook"):
                profile(skills, catalog)
            book = root / "skills/poteto-mode/playbooks/bug-fix.md"
            book.parent.mkdir()
            book.touch()
            fragment = tomllib.loads(profile(skills, catalog))
            tdd = skills / "tdd/SKILL.md"
            self.assertEqual(fragment, {"skills": {"config": [
                {"path": tdd.as_posix(), "enabled": False}
            ]}})
            tdd.write_text("# My own skill", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "adapter"):
                profile(skills, catalog)
            tdd.parent.rename(root / "unused")
            self.assertEqual(tomllib.loads(profile(skills, catalog)), {})
            with self.assertRaises(FileNotFoundError):
                profile(skills, catalog, ["tdd"])
            (root / "skills/tdd/SKILL.md").unlink()
            with self.assertRaisesRegex(ValueError, "original"):
                profile(skills, catalog)


if __name__ == "__main__":
    unittest.main()

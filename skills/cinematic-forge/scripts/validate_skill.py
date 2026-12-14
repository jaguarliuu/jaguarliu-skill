"""Offline checks for this package, using Python 3.9+ and the standard library."""
import ast
import csv
import json
from pathlib import Path
import re
import runpy
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
SCENE = SCRIPTS / "inspect_scene.py"


def read(path):
    return path.read_text(encoding="utf-8")


class PackageTests(unittest.TestCase):
    def test_discovery_and_assets(self):
        main = read(ROOT / "SKILL.md")
        self.assertTrue(main.startswith("---\n"))
        _, fm, body = main.split("---", 2)
        self.assertRegex(fm, r"(?m)^name: cinematic-forge$")
        self.assertEqual(ROOT.name, "cinematic-forge")
        desc = re.search(r"(?m)^description: >-\n((?:  .+\n)+)", fm)
        self.assertIsNotNone(desc)
        self.assertTrue(0 < len(desc[1].strip()) <= 1024)
        self.assertTrue(body.strip())
        self.assertTrue((ROOT / "agents/openai.yaml").is_file())
        data = json.loads(read(ROOT / "assets/look-presets.json"))
        self.assertIn('version: "' + data["version"] + '"', fm)
        self.assertGreater(len(data["presets"]), 0)
        self.assertEqual(len({p["id"] for p in data["presets"]}), len(data["presets"]))
        for p in data["presets"]:
            for key in "id name palette lighting surface weathering camera avoid".split():
                self.assertTrue(p[key])
        header = next(csv.reader(read(ROOT / "assets/asset-register.csv").splitlines()))
        self.assertEqual(len(set(header)), len(header))
        self.assertTrue({"asset_id", "source_or_listing", "license_evidence", "target_package"} <= set(header))

    def test_all_local_links_and_reachability(self):
        edges = {}
        for md in ROOT.rglob("*.md"):
            edges[md] = set()
            for href in re.findall(r"\]\(([^)\n]+)\)", read(md)):
                if href.startswith(("https://", "#")):
                    continue
                link = (md.parent / href.split("#")[0]).resolve()
                self.assertIn(ROOT, link.parents, href)
                self.assertTrue(link.is_file(), f"{md.name} -> {href}")
                edges[md].add(link)
        seen, pending = set(), [ROOT / "SKILL.md"]
        while pending:
            item = pending.pop()
            if item not in seen:
                seen.add(item)
                pending.extend(edges.get(item, ()))
        for folder in ("references", "assets"):
            for item in (ROOT / folder).iterdir():
                if item.is_file() and not item.name.startswith("."):
                    self.assertIn(item, seen)
        for item in SCRIPTS.glob("*.py"):
            if item.name != "validate_skill.py":
                self.assertIn(item, seen)

    def test_syntax_and_editor_imports(self):
        for script in SCRIPTS.glob("*.py"):
            tree = ast.parse(read(script), filename=script.name)
            compile(tree, script.name, "exec")
            if script == SCENE:
                for node in ast.walk(tree):
                    if isinstance(node, (ast.Import, ast.ImportFrom)):
                        self.assertIn(node, tree.body)
                        self.assertNotIn("*", [a.name for a in node.names])
                self.assertIsInstance(tree.body[-1], ast.Expr)

    def test_ue_mock_selection_limits_and_unknowns(self):
        class Actor:
            def __init__(self, name):
                self.name = name

            def get_path_name(self):
                return self.name

            def get_components_by_class(self, kind):
                return [self]

            def get_num_materials(self):
                return 15

        selected = Actor("selected")
        loaded = [Actor(str(i)) for i in range(410)] + [selected]
        sub = types.SimpleNamespace(get_selected_level_actors=lambda: [selected],
                                    get_all_level_actors=lambda: loaded)
        ue = types.SimpleNamespace(EditorActorSubsystem=object, ActorComponent=Actor,
                                   get_editor_subsystem=lambda _: sub)
        with patch.dict(sys.modules, {"unreal": ue}):
            ns = runpy.run_path(str(SCENE))
            scene = ns["report"]
            self.assertEqual(scene["actors"][0]["path"], "selected")
            self.assertEqual(scene["reported_actor_count"], ns["MAX_ACTORS"])
            self.assertEqual(scene["loaded_actor_count"], len(loaded))
            self.assertTrue(scene["truncated"])
            self.assertIsNone(scene["dirty_map_packages"])
            comp = scene["actors"][0]["components"][0]
            self.assertTrue(comp["slots_truncated"])
            self.assertEqual(len(comp["materials"]), ns["MAX_MATERIAL_SLOTS"])
            self.assertEqual(scene["status"], "PARTIAL")
            json.dumps(scene)
            fn = ns["inspect_scene"]
            fn.__globals__["SELECTED_ONLY"] = True
            del sub.get_all_level_actors
            self.assertEqual(fn()["reported_actor_count"], 1)
            tex = types.SimpleNamespace(get_path_name=lambda: "/Game/T.T",
                                        get_editor_property=lambda key: {"srgb": False}[key])
            mic = Actor("/Game/MI.MI")
            ue.MaterialInstanceConstant = Actor
            ue.MaterialEditingLibrary = types.SimpleNamespace(
                get_scalar_parameter_names=lambda mat: ["Wear"],
                get_texture_parameter_names=lambda mat: ["ORM"],
                get_material_instance_texture_parameter_value=lambda mat, name: tex,
                get_material_instance_scalar_parameter_value=lambda mat, name: 0.0,
                is_material_instance_parameter_overridden=lambda mat, name: False)
            selected.get_material = lambda i: mic if i == 0 else None
            fn.__globals__["DETAIL_MATERIAL_PATH"] = "/Game/MI.MI"
            detail = fn()["material_detail"]
            self.assertEqual(detail["scalar"]["reported"][0]["global_readback"], 0.0)
            self.assertIs(detail["scalar"]["reported"][0]["global_override"], False)
            self.assertIs(detail["texture"]["reported"][0]["texture_settings"]["srgb"], False)
            self.assertIsNone(detail["vector"])
            fn.__globals__["DETAIL_MATERIAL_PATH"] = "/Game/Other.Other"
            self.assertIn("error", fn()["material_detail"])
            del sub.get_selected_level_actors
            self.assertEqual(fn()["status"], "BLOCKED")

    def test_probe_is_read_only_and_preserves_ini_operators(self):
        probe = runpy.run_path(str(SCRIPTS / "project_probe.py"))["probe"]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            project = base / "临海站.uproject"
            project.write_text('{"EngineAssociation":"custom","Plugins":[{"Name":"PCG","Enabled":false}]}',
                               encoding="utf-8-sig")
            config = base / "Config"
            config.mkdir()
            ini = config / "DefaultGame.ini"
            ini.write_text("[/Script/UnrealEd.ProjectPackagingSettings]\n+MapsToCook=A\n"
                           "-MapsToCook=A\n+MapsToCook=B\nSecret=private\n", encoding="utf-16")
            files = {p: p.read_bytes() for p in base.rglob("*") if p.is_file()}
            info = probe(project)
            self.assertEqual(info["engine_association"], "custom")
            self.assertFalse(info["plugin_entries"][0]["Enabled"])
            self.assertEqual([v["key"][0] for v in info["ini"]], ["+", "-", "+"])
            self.assertNotIn("private", json.dumps(info))
            self.assertEqual(info["files_read"], ["DefaultGame.ini"])
            self.assertEqual(files, {p: p.read_bytes() for p in base.rglob("*") if p.is_file()})
            project.write_text("invalid", encoding="utf-8")
            with self.assertRaises(ValueError):
                probe(project)

    def test_frame_comparison_and_invalid_inputs(self):
        analyze = runpy.run_path(str(SCRIPTS / "frame_stats.py"))["analyze"]
        with tempfile.TemporaryDirectory() as tmp:
            before, after = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            before.write_text("ms\n" + "\n".join(map(str, range(1, 101))), encoding="utf-8-sig")
            after.write_text("ms\n20\n21\n10\n", encoding="utf-8")
            result = analyze(before, after, 50, "ms")
            b = result["before"]
            self.assertEqual([b[k] for k in ("p50_ms", "p95_ms", "p99_ms", "max_ms")],
                             [50, 95, 99, 100])
            self.assertEqual(b["over_budget_frames"], 80)
            self.assertEqual(result["after"]["worst_sample_1based"], 2)
            self.assertEqual(result["after_minus_before"]["p95_ms"], -74)
            self.assertEqual(b["longest_over_budget_frames"], 80)
            self.assertEqual(b["longest_run_start_1based"], 21)
            self.assertTrue(result["after"]["warnings"])
            self.assertFalse(b["warnings"])
            summary = analyze(after, None, 30, "ms")["before"]
            self.assertIsNone(summary["longest_run_start_1based"])
            self.assertEqual(summary["longest_over_budget_frames"], 0)
            for fps in (0, -30, float("inf"), float("nan")):
                with self.assertRaises(ValueError):
                    analyze(before, None, fps, "ms")
            for content in ("", "ms\n", "ms\nnan", "ms\n-3", "ms\n0", "ms,ms\n5,6", "ms\n4,6",
                            "ms\n1\n\n2", "fps\n60"):
                before.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    analyze(before, None, 60, "ms")


if __name__ == "__main__":
    print("Offline package and fixture checks only. UE APIs are simulated.", flush=True)
    unittest.main(verbosity=2)

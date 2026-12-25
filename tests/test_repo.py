"""Static checks for KiCad projects, metadata and fabrication manifests."""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestMetadata(unittest.TestCase):
    def test_json_files_parse(self) -> None:
        json_files = sorted(p for p in ROOT.rglob("*.json") if ".git" not in p.parts)
        self.assertGreater(len(json_files), 0)
        for path in json_files:
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                self.fail(f"{path.relative_to(ROOT)}: {exc}")

    def test_boards_manifest_paths_exist(self) -> None:
        boards = json.loads((ROOT / "mech/boards.json").read_text(encoding="utf-8"))
        self.assertIsInstance(boards, dict)
        self.assertGreater(len(boards), 0)
        for name, entry in boards.items():
            self.assertIn("path", entry, name)
            self.assertIn("kind", entry, name)
            self.assertTrue((ROOT / entry["path"]).is_file(), f"{name}: {entry['path']}")

    def test_mechanical_manifests_have_expected_fields(self) -> None:
        manifests = sorted((ROOT / "mech/out").glob("*/manifest.json"))
        self.assertGreater(len(manifests), 0)
        for path in manifests:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn("name", data, str(path.relative_to(ROOT)))
            self.assertIn("board", data, str(path.relative_to(ROOT)))
            self.assertIn("info", data, str(path.relative_to(ROOT)))
            self.assertIn("params", data["info"], str(path.relative_to(ROOT)))

    def test_stackup_and_impedance_tables(self) -> None:
        with (ROOT / "design-rules/stackups.csv").open(encoding="utf-8") as handle:
            stackups = list(csv.DictReader(handle))
        self.assertGreater(len(stackups), 0)
        self.assertEqual(
            set(stackups[0]),
            {"stackup", "use", "layer", "role", "material", "thickness_mm", "Dk", "notes"},
        )
        self.assertGreater(len({row["stackup"] for row in stackups if row["stackup"]}), 0)
        with (ROOT / "design-rules/impedance.csv").open(encoding="utf-8") as handle:
            impedance = list(csv.DictReader(handle))
        self.assertGreater(len(impedance), 0)
        for row in impedance:
            if row["target_ohm"]:
                float(row["target_ohm"])
            if row["width_mm"]:
                float(row["width_mm"])

    def test_kicad_projects_and_rules_have_expected_headers(self) -> None:
        for path in sorted(p for p in ROOT.rglob("*.kicad_pcb") if ".git" not in p.parts):
            head = path.read_text(encoding="utf-8", errors="ignore")[:256]
            self.assertIn("(kicad_pcb", head, str(path.relative_to(ROOT)))
        for path in sorted(p for p in ROOT.rglob("*.kicad_pro") if ".git" not in p.parts):
            json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(p for p in ROOT.rglob("*.kicad_dru") if ".git" not in p.parts):
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertTrue(text.strip(), str(path.relative_to(ROOT)))


if __name__ == "__main__":
    unittest.main()

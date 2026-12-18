# SPDX-License-Identifier: MIT
"""Exercise the public audit report using temporary HarmonyOS project layouts."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit_hds_effects import audit, render_markdown


class AuditTests(unittest.TestCase):
    def setUp(self):
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.root = Path(project.name)
        self.write("AppScope/app.json5", "{ app: { bundleType: 'atomicService' } }")
        self.product()

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")

    def product(self, compatible="26.0.0", compile_sdk="26.0.1", target=None):
        config = {"compatibleSdkVersion": compatible, "compileSdkVersion": compile_sdk}
        if target is not None:
            config["targetSdkVersion"] = target
        self.write("build-profile.json5", json.dumps({"app": {"products": [config]}}))

    def codes(self):
        return {warning["code"] for warning in audit(self.root)["warnings"]}

    def test_atomic_service_uses_2600_material_with_2601_sdk(self):
        self.write("Page.ets", """
            const opts = { systemMaterial: new uiMaterial.ImmersiveMaterial() }
            const bar = context.getAtomicServiceBar()
            bar?.getBarRect()
            bar?.onBarRectChange(update)
        """)
        report = audit(self.root)
        self.assertEqual(report["warnings"], [])
        self.assertEqual(report["bundle_types"]["AppScope/app.json5"], "atomicService")
        self.assertIn("atomicService", render_markdown(report))
        self.assertEqual(report["signals"]["bar_rect_change"]["locations"], ["Page.ets:5"])

    def test_hds_check_is_specific_to_atomic_products(self):
        self.write("Page.ets", "const style = {systemMaterialEffect: hdsMaterial.MaterialType.ADAPTIVE}")
        self.assertEqual(self.codes(), {"ATOM001"})
        self.write("AppScope/app.json5", """{
          app: { // bundleType: 'atomicService'
            label: 'https://example.org', other: {bundleType: 'atomicService'},
          }
        }""")
        self.assertEqual(audit(self.root)["bundle_types"]["AppScope/app.json5"], "app")
        self.assertEqual(self.codes(), set())

    def test_bar_callback_has_no_matching_off_in_2601(self):
        self.write("Window.ets", "bar.onBarRectChange(update)\nbar.offBarRectChange(update)")
        self.assertEqual(self.codes(), {"ATOM002"})

    def test_module_type_not_module_name_controls_metadata(self):
        for kind, expected in [("entry", set()), ("feature", {"CFG004"})]:
            with self.subTest(kind=kind):
                self.write("feature/src/main/module.json5", """{module:{
                  name:'entry', extensionAbilities:[{type:'form'}], type:'%s',
                  metadata:[{name:'ohos.arkui.UIMaterial.state',value:'enable'}],
                }}""" % kind)
                self.assertEqual(self.codes(), expected)

    def test_2600_guard_does_not_cover_sidebar(self):
        self.write("Tabs.ets", """if (deviceInfo.apiAvailable('26.0.0')) {
            Tabs().barStyle(TabBarStyle.SIDEBAR_ADAPTABLE)
        }""")
        self.assertEqual(self.codes(), {"CFG005"})
        self.product(compatible="26.0.1")
        self.assertEqual(self.codes(), set())

    def test_sidebar_guard_cannot_fix_compile_sdk(self):
        self.write("Tabs.ets", """if (deviceInfo.apiAvailable(
            "26.0.1")) { controller.getBarDisplayMode() }""")
        self.assertEqual(self.codes(), set())
        self.product(compile_sdk="26.0.0")
        self.assertEqual(self.codes(), {"CFG006"})

    def test_explicit_target_and_legacy_compatible(self):
        self.product(compatible="6.1.0(23)", target="6.1.0(23)")
        self.write("Page.ets", "Button().systemMaterial(material)")
        self.assertEqual(self.codes(), {"CFG002", "CFG003"})
        self.product(compatible="6.1.0(23)", target="26.0.0")
        self.write("Page.ets", """if (deviceInfo.apiAvailable(
           '26.0.0')) { Button().systemMaterial(material) }""")
        self.assertEqual(self.codes(), set())

    def test_bar_listener_needs_version_guard_but_no_material_target(self):
        self.product(compatible="6.1.0(23)", target="6.1.0(23)")
        self.write("Window.ets", "bar.onBarRectChange(update)")
        self.assertEqual(self.codes(), {"CFG003"})

    def test_unrelated_guard_does_not_hide_missing_checks(self):
        self.product(compatible="6.1.0(23)")
        self.write("Window.ets", """if (deviceInfo.apiAvailable('26.0.1')) {
            bar.onBarRectChange(update)
        }""")
        self.write("Page.ets", """// deviceInfo.apiAvailable('26.0.1')
            Button().systemMaterial(new uiMaterial.ImmersiveMaterial())
            controller.getBarDisplayMode()
        """)
        warnings = audit(self.root)["warnings"]
        self.assertEqual([(w["code"], w["location"]) for w in warnings],
                         [("CFG003", "Page.ets:2"), ("CFG005", "Page.ets:3")])

    def test_original_app_material_rules(self):
        self.write("AppScope/app.json5", '{"app":{"bundleType":"app"}}')
        self.write("Page.ets", """
            const style = hdsMaterial.MaterialLevel.EXQUISITE
            Button().backgroundBlurStyle(blur).systemMaterial(material)
            Tabs().barFloatingStyle(style).barWidth('100%')
        """)
        self.assertEqual(self.codes(), {"HDS001", "MAT001", "WIN008"})

    def test_comments_and_multiline_call_preserve_line_numbers(self):
        self.write("Page.ets", """/* hdsMaterial
            window.off('avoidAreaChange', listener) */
            const url = 'https://example.org' // bar.offBarRectChange()
            window.on(
              'avoidAreaChange', listener)
        """)
        self.write("data.json", '{"text":"hdsMaterial"}')
        report = audit(self.root)
        self.assertEqual(self.codes(), {"WIN003"})
        self.assertEqual(report["warnings"][0]["location"], "Page.ets:4")

    def test_json_cli_does_not_change_sources(self):
        script = Path(__file__).resolve().parents[1] / "scripts/audit_hds_effects.py"
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        output = subprocess.check_output([sys.executable, str(script), str(self.root), "--json"])
        self.assertEqual(json.loads(output)["bundle_types"], {"AppScope/app.json5": "atomicService"})
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})


if __name__ == "__main__":
    unittest.main()

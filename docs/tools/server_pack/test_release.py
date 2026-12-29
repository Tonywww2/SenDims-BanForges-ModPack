"""Run with python -X utf8 -m unittest discover -s docs/tools/server_pack."""
from datetime import date
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

import cf_mods
import client
import pack
import release


class ReleaseTests(unittest.TestCase):
    def test_version_is_generated_even_if_missing_or_stale(self):
        rules = pack.read_json(pack.TOOL / "files.json")
        rules.update(required=["config"], optional=[])
        with tempfile.TemporaryDirectory() as tmp, patch.object(pack, "ROOT", Path(tmp)):
            marker = Path(tmp) / pack.VERSION_FILE
            marker.parent.mkdir()
            for existing in (None, b"pr261212\r\n"):
                if existing:
                    marker.write_bytes(existing)
                self.assertEqual(list(pack.custom_files(rules, "r_261228")),
                                 [(pack.VERSION_FILE, b"r_261228\r\n")])
                self.assertEqual(marker.read_bytes() if marker.exists() else None, existing)

    def test_version_commit_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pack, "ROOT", Path(tmp)):
            root = Path(tmp)
            marker = root / pack.VERSION_FILE
            marker.parent.mkdir()
            work, final = root / "stage/result", root / "published"
            work.mkdir(parents=True)
            release.publish(work, final, "r_261228")
            self.assertTrue(final.is_dir())
            self.assertEqual(marker.read_bytes(), b"r_261228\r\n")
            work.mkdir()
            with patch.object(Path, "replace", side_effect=PermissionError), self.assertRaises(PermissionError):
                release.publish(work, root / "failed", "r_261229")
            self.assertFalse((root / "failed").exists())
            self.assertEqual(marker.read_bytes(), b"r_261228\r\n")

    def test_preview_updates_version_but_plan_and_failed_build_do_not(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pack, "ROOT", Path(tmp)), \
                patch.object(release, "OUTPUT", Path(tmp) / "packs"), \
                patch.object(pack, "versions", return_value=("1.20.1", "47.4.28")):
            marker = Path(tmp) / pack.VERSION_FILE
            marker.parent.mkdir()
            marker.write_bytes(b"old")
            item = dict(file="unknown.jar", mode="pending", note="unmatched", sha256="a")
            bundle = ([], dict(included=[item], review=[]), [])
            opts = SimpleNamespace(plan=True, offline=True, refresh=False, test=None)
            with patch.object(client, "assemble", return_value=bundle):
                with self.assertRaises(ValueError):
                    release.run("client", "r_261228", opts)
                self.assertEqual(marker.read_bytes(), b"old")
                opts.plan = False
                with patch.object(release, "write_client", side_effect=ValueError), self.assertRaises(ValueError):
                    release.run("client", "r_261228", opts)
                self.assertEqual(marker.read_bytes(), b"old")
                with patch.object(release, "write_client", side_effect=lambda path, _: path.touch()):
                    self.assertEqual(release.run("client", "r_261228", opts), 2)
                self.assertEqual(marker.read_bytes(), b"r_261228\r\n")
                self.assertEqual(len(list(release.OUTPUT.glob("pending/*/PREVIEW-SDBF_r_261228.zip"))), 1)

    def test_client_shader_policy(self):
        settings = pack.read_json(pack.TOOL / "client.json")
        self.assertEqual(set(settings["shader_refs"]), {"ComplementaryUnbound_sc.zip"})
        self.assertIn("shaderpacks/photon_v1.4_sdbf.zip", settings["embedded_assets"])
        config = dict(exclude_dirs=[], exclude_names=[], exclude_paths=[s.casefold() for s in settings["exclude_paths"]])
        for filename in ("Tricked Shaders.zip", "ComplementaryReimagined_r5.9.3.zip", "photon_v1.4.zip"):
            for suffix in ("", ".txt"):
                self.assertTrue(pack.filtered("shaderpacks/" + filename + suffix, config, False))
        with tempfile.TemporaryDirectory() as temp:
            shader = Path(temp) / "oculus.properties"
            shader.write_bytes(b"enableShaders=false\r\nshaderPack=Tricked Shaders.zip\r\n")
            with patch.object(client, "custom_files", return_value=[("config/oculus.properties", shader)]):
                cfg = dict(settings, shader_refs={}, embedded_assets=[])
                files = dict(client.client_files(cfg, dict(exclude_paths=[])))
            self.assertEqual(files["overrides/config/oculus.properties"],
                             b"enableShaders=false\r\nshaderPack=photon_v1.4_sdbf.zip\r\n")
            self.assertIn(b"Tricked Shaders", shader.read_bytes())

    def test_only_tricked_r2_and_its_settings_are_exported(self):
        settings = pack.read_json(pack.TOOL / "client.json")
        old = "shaderpacks/Tricked Shaders_sdbf.zip"
        r2 = "shaderpacks/Tricked Shaders_sdbf_r2.zip"
        self.assertNotIn(old, settings["embedded_assets"])
        self.assertIn(r2, settings["embedded_assets"])
        rules = dict(exclude_dirs=[], exclude_names=[], exclude_paths=[s.casefold() for s in settings["exclude_paths"]])
        for suffix in ("", ".txt"):
            self.assertTrue(pack.filtered(old + suffix, rules, False))
            self.assertFalse(pack.filtered(r2 + suffix, rules, False))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / Path(r2).name
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("shaders/shaders.properties", "test=true")
            config = root / "r2.txt"
            config.write_bytes(b"test=false")
            props = root / "oculus.properties"
            entries = [(r2, archive), (r2 + ".txt", config), ("config/oculus.properties", props)]
            for shader in (Path(r2).name, Path(old).name):
                configured = f"enableShaders=true\nshaderPack={shader}\n".encode()
                props.write_bytes(configured)
                with patch.object(client, "custom_files", return_value=entries):
                    cfg = dict(settings, shader_refs={}, embedded_assets=[r2])
                    files = dict(client.client_files(cfg, dict(exclude_paths=[])))
                self.assertEqual(files["overrides/" + r2].read_bytes(), archive.read_bytes())
                self.assertEqual(files["overrides/" + r2 + ".txt"].read_bytes(), config.read_bytes())
                self.assertEqual(files["overrides/config/oculus.properties"],
                                 b"enableShaders=true\nshaderPack=Tricked Shaders_sdbf_r2.zip\n")
                self.assertEqual(props.read_bytes(), configured)

    def test_lightspeed_rollback_beats_cached_reference(self):
        settings = pack.read_json(pack.TOOL / "client.json")
        filename = "lightspeed-1.20.1-2.0.16.jar"
        rule = settings["mod_replacements"][filename]
        checksum = rule["source_sha256"]
        profile = pack.read_json(pack.TOOL / "curseforge.json")
        self.assertNotIn(filename, profile["approved_jars"])
        self.assertNotIn(filename, settings["approved_jars"])
        item = dict(file=filename, ids=["lightspeed"], origin="client")
        cached = dict(item, mode="auto", sha256=checksum, name="LightSpeedRe", projectID=1388941, fileID=10157352)
        paths = [(Path(filename), item)]
        with tempfile.TemporaryDirectory() as tmp, patch.object(cf_mods, "CACHE", Path(tmp)), \
                patch.object(cf_mods, "LOCK", Path(tmp) / "cache.json"), \
                patch.object(client, "select_mods", return_value=(paths, [])), \
                patch.object(client, "client_files", return_value=[]), \
                patch.object(client, "read_json", side_effect=[dict(settings, required_ids=[], shader_refs={}), profile]), \
                patch.object(client, "digest", side_effect=lambda p: checksum if p.name == filename else pack.digest(p)):
            with self.assertRaisesRegex(ValueError, "缺少客户端替换缓存"):
                client.replace_mods(paths, settings, "1.20.1", "47.4.28", True, False)
            target = Path(tmp) / "downloads" / rule["file"]
            target.parent.mkdir()
            with zipfile.ZipFile(target, "w") as z:
                z.writestr("META-INF/mods.toml", '[[mods]]\nmodId = "lightspeed"\n')
            with self.assertRaisesRegex(ValueError, "替换文件校验失败"):
                client.replace_mods(paths, settings, "1.20.1", "47.4.28", True, False)
            rule["sha256"] = pack.digest(target)
            entries, info, mods = client.assemble("1.20.1", "47.4.28", "pr_261212", True, False, {checksum: cached})
            self.assertEqual(mods[0][0], target)
        self.assertFalse(any(path.endswith(".jar") for path, _ in entries))
        self.assertEqual(json.loads(dict(entries)["manifest.json"])["files"],
                         [dict(projectID=1388941, fileID=9219287, required=True)])
        self.assertIn(b"1388941", dict(entries)["modlist.html"])
        with self.assertRaisesRegex(ValueError, "10157352"):
            client.descriptor(dict(info, included=[cached]))

    def test_lightspeed_205_config_only_for_export(self):
        settings = pack.read_json(pack.TOOL / "client.json")
        settings.update(shader_refs={}, embedded_assets=[])
        key = "config/lightspeed-common.toml"
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "lightspeed-common.toml"
            common = b"[startup]\r\ninstallBootstrapAgent = true\r\n"
            original = common + b"\t#Show the completed JVM-to-menu startup time.\r\n\tshowStartupTime = true\r\n"
            config.write_bytes(original)
            with patch.object(client, "custom_files", return_value=[(key, config)]):
                for downgrade in (False, True):
                    files = dict(client.client_files(settings, dict(exclude_paths=[]), lightspeed_205=downgrade))
                    self.assertEqual(files["overrides/" + key], common if downgrade else config)
            self.assertEqual(config.read_bytes(), original)

    def test_versions(self):
        today = date(2026, 12, 28)
        for raw in ("1228", "261228", "r_1228", "r_261228", " R_261228 "):
            self.assertEqual(release.version(raw, today), "r_261228")
        for raw, expected in [("pr_1212", "pr_261212"), ("0101", "r_260101"),
                              ("pr_261212", "pr_261212"), ("pr_0101a", "pr_260101a"),
                              ("251230", "r_251230"), ("1.3.4", "1.3.4"), ("r_240229", "r_240229")]:
            self.assertEqual(release.version(raw, today), expected)
        for bad in ("", "r", "r_", "r_123", "r_260229", "r_261332", "r_20261228", "r_r_261228",
                    "pr_", "pr_123", "pr_0231", "pr_1301", "12121", "../a", "a/b", "a:b", "a " + "b"):
            with self.assertRaises(ValueError):
                release.version(bad, today)

    def test_menu_defaults_to_full_release_date(self):
        with patch.object(release, "date", wraps=date) as calendar, \
                patch("builtins.input", return_value="") as prompt:
            calendar.today.return_value = date(2027, 1, 2)
            self.assertEqual(release.ask_version(), "r_270102")
            self.assertIn("r_270102", prompt.call_args.args[0])

    def test_side_selection(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pack, "ROOT", Path(tmp)):
            mods = Path(tmp) / "mods"
            mods.mkdir()
            for name in ("shared", "renderer", "probejs"):
                with zipfile.ZipFile(mods / (name + ".jar"), "w") as z:
                    z.writestr("META-INF/mods.toml", f'clientSideOnly = {str(name == "renderer").lower()}\n'
                               f'[[mods]]\nmodId = "{name}"\n')
            rules = dict(exclude_ids={"probejs": "development"}, exclude_files={}, extra_mods=[])
            kept, excluded = pack.select_mods(rules, "1.20.1", True, for_client=True)
            self.assertEqual({p.stem for p, _ in kept}, {"shared", "renderer"})
            self.assertEqual([i["file"] for i in excluded], ["probejs.jar"])

    def test_unresolved_shared_hash_only_queried_once(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(cf_mods, "CACHE", Path(tmp)), \
                patch.object(cf_mods, "LOCK", Path(tmp) / "cache.json"), \
                patch.object(cf_mods, "detect", return_value={}) as detect:
            src = Path(tmp) / "unknown.jar"
            src.write_bytes(b"unknown")
            shared = {}
            for for_client in (True, False):
                item = dict(file=src.name, ids=[])
                info = dict(minecraft="1.20.1", forge="47.4.28", included=[item], curseforge={})
                cf_mods.resolve([(src, item)], info, dict(approved_jars={}, pending_notes={}),
                                False, True, shared=shared, client=for_client)
                self.assertEqual(item["mode"], "pending")
            self.assertEqual(detect.call_count, 1)

    def test_unpublished_sendims_bundles_without_caching_negative_result(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(cf_mods, "CACHE", Path(tmp)), \
                patch.object(cf_mods, "LOCK", Path(tmp) / "cache.json"):
            src = Path(tmp) / "locally-built.jar"
            src.write_bytes(b"sendims release")
            checksum = pack.digest(src)
            profile = dict(approved_jars={}, pending_notes={}, bundle_if_unmatched=["slashblade_sendims"])

            def resolve(shared, *, client_side=False, offline=False):
                item = dict(file=src.name, ids=["slashblade_sendims"], origin="client")
                info = dict(minecraft="1.20.1", forge="47.4.28", included=[item], shaders=[], curseforge={})
                cf_mods.resolve([(src, item)], info, profile, offline, False, shared=shared, client=client_side)
                return item, info

            with patch.object(cf_mods, "detect", return_value={}) as detect:
                shared = {}
                cli, info = resolve(shared, client_side=True)
                srv, _ = resolve(shared)
                self.assertEqual(cli, srv)
                self.assertEqual(cli["mode"], "bundled")
                self.assertTrue(cli["bundled_unmatched"])
                self.assertIn("CurseForge", cli["note"])
                self.assertEqual(client.references(info), [])
                self.assertEqual(info["curseforge"]["counts"]["pending"], 0)
                detect.assert_called_once()
                self.assertNotIn(checksum, json.loads(cf_mods.LOCK.read_text()))
                cached_miss, _ = resolve({}, offline=True)
                self.assertEqual(cached_miss["mode"], "bundled")

            def validated(items, *_):
                items[0]["mode"] = "auto"

            with patch.object(cf_mods, "detect", return_value={
                checksum: dict(projectID=1554981, fileID=10270009, name="SlashBlade SenDims")
            }), patch.object(cf_mods, "validate_new", side_effect=validated):
                uploaded, info = resolve({}, client_side=True)
                self.assertEqual(uploaded["mode"], "auto")
                self.assertNotIn("bundled_unmatched", uploaded)
                self.assertEqual([m["fileID"] for m in client.references(info)], [10270009])
            from_cache, _ = resolve({}, offline=True)
            self.assertEqual(from_cache["mode"], "auto")

    def test_unmatched_bundle_policy_is_limited_to_sendims_from_instance(self):
        policy = dict(bundle_if_unmatched=["slashblade_sendims"])
        for ids, origin in [(["another_mod"], "client"), (["slashblade_sendims"], "local"),
                            (["slashblade_sendims", "another_mod"], "client")]:
            self.assertFalse(cf_mods.can_bundle_unmatched(dict(ids=ids, origin=origin), policy))

    def test_client_and_server_cache_survive_alternating_builds(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(cf_mods, "CACHE", Path(tmp)), \
                patch.object(cf_mods, "LOCK", Path(tmp) / "cache.json"):
            def lookup(files, *_):
                return {h: dict(projectID=10, fileID=20, name="test") for h in files}

            def approved(items, *_):
                for item in items:
                    item["mode"] = "auto"

            with patch.object(cf_mods, "detect", side_effect=lookup), \
                    patch.object(cf_mods, "validate_new", side_effect=approved):
                for name in ("render.jar", "server.jar"):
                    src = Path(tmp) / name
                    src.write_bytes(name.encode())
                    item = dict(file=name, ids=[])
                    info = dict(minecraft="1.20.1", forge="47.4.28", included=[item], curseforge={})
                    cf_mods.resolve([(src, item)], info, dict(approved_jars={}), False, True)
            self.assertEqual(len(json.loads(cf_mods.LOCK.read_text())), 2)

    def test_pair_rejects_id_or_config_drift(self):
        mod = dict(file="x.jar", origin="client", sha256="a", projectID=1, fileID=2, mode="auto")
        profile = dict(release="261212", minecraft="1.20.1", forge="47.4.28")
        cli = dict(profile, included=[mod], files={"overrides/config/a": "0"})
        srv = dict(profile, included=[mod.copy()], files={"config/a": "0"})
        self.assertEqual(release.compare(cli, srv), (1, 1))
        srv["included"][0]["fileID"] = 3
        with self.assertRaises(ValueError):
            release.compare(cli, srv)
        srv["included"][0]["fileID"] = 2
        srv["files"]["config/a"] = "1"
        with self.assertRaises(ValueError):
            release.compare(cli, srv)

    def test_options_and_dlc_do_not_modify_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            options = root / "options.txt"
            order = root / "order.dc"
            options.write_bytes(b"lang:zh_cn\nlastServer:private.example\n")
            order.write_bytes(b"SDBF-DLC3-Tetra.zip#sdbf_dlc3_tetra@0.1.0\nother.zip\n")
            sample = [("options.txt", options), ("config/dlc_manager/order.dc", order)]
            settings = dict(required=[], optional=[], exclude_paths=[], shader_refs={}, embedded_assets=[])
            with patch.object(client, "custom_files", return_value=sample):
                result = dict(client.client_files(settings, dict(exclude_paths=[])))
            self.assertEqual(result["overrides/options.txt"], b"lang:zh_cn\nlastServer:\n")
            self.assertEqual(result["overrides/config/dlc_manager/order.dc"], b"other.zip\n")
            self.assertIn(b"private.example", options.read_bytes())
            self.assertIn(b"DLC3", order.read_bytes())

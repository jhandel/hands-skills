"""Offline tests. No workspace credentials, generation or network calls."""
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins/feature-reel/skills/feature-reel/scripts"))
import save_take


class CatalogTests(unittest.TestCase):
    def test_both_clients_install_the_same_version_and_skills(self):
        def catalog(path):
            entries = json.loads((ROOT / path).read_text())["plugins"]
            self.assertTrue(entries)
            self.assertEqual(len(entries), len({entry["name"] for entry in entries}))
            return {entry["name"]: entry for entry in entries}

        cc = catalog(".claude-plugin/marketplace.json")
        cx = catalog(".agents/plugins/marketplace.json")
        self.assertEqual(cc.keys(), cx.keys())
        for name, entry in cc.items():
            with self.subTest(plugin=name):
                root = ROOT / entry["source"]
                self.assertEqual(root, ROOT / cx[name]["source"]["path"])
                for client in ("claude", "codex"):
                    manifest = json.loads((root / f".{client}-plugin/plugin.json").read_text())
                    self.assertEqual(manifest["name"], name)
                    self.assertEqual(manifest["version"], entry["version"])
                    self.assertEqual(root / manifest.get("skills", "skills"), root / "skills")
                self.assertTrue(list(root.glob("skills/*/SKILL.md")))


class TakeTests(unittest.TestCase):
    url = "https://elevenlabsusercontent.com/example.mp3?signature=private"

    def test_select_from_status_and_refresh(self):
        audio = {"modality": "audio", "status": "completed"}
        single = dict(audio, id="one", content_url=self.url)
        other = dict(audio, generation_id="two", full_res_url=self.url + "2")
        self.assertEqual(save_take.select_url(json.dumps({"generations": [single]}), None), self.url)
        multiple = json.dumps({"generations": [single, other]})
        self.assertEqual(save_take.select_url(multiple, "two"), self.url + "2")
        for selection in (None, "unknown"):
            with self.assertRaises(ValueError):
                save_take.select_url(multiple, selection)
        for changed in (dict(single, status="pending"), dict(single, modality="image")):
            with self.assertRaises(ValueError):
                save_take.select_url(json.dumps({"generations": [changed]}), None)

    @patch("save_take.build_opener")
    def test_reject_other_hosts_and_hide_expired_urls(self, opener):
        for url in ("file:///tmp/sample", "http://elevenlabsusercontent.com/a",
                    "https://elevenlabsusercontent.com.example.com/a",
                    "https://elevenlabsusercontent.com@other.example/a"):
            with self.assertRaises(ValueError):
                save_take.download(url, None)
        opener.assert_not_called()
        opener.return_value.open.side_effect = HTTPError(self.url, 403, self.url, {}, None)
        with self.assertRaisesRegex(ValueError, "creative_get_generations") as err:
            save_take.download(self.url, None)
        self.assertNotIn("private", str(err.exception))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    @patch("save_take.build_opener")
    def test_reject_invalid_audio_convert_wav_keep_mp3_and_protect_existing_takes(self, opener):
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "sample.wav"
            target = Path(tmp) / "chapter one" / "vo-take1.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "sine=frequency=440:duration=1", wav], check=True)
            fetch = opener.return_value.open
            fetch.return_value = io.BytesIO(b"invalid content")
            with self.assertRaises(subprocess.CalledProcessError):
                save_take.save(self.url, target)
            self.assertFalse(target.exists())
            fetch.return_value = io.BytesIO(wav.read_bytes())
            save_take.save(self.url, target)
            original = target.read_bytes()
            self.assertTrue(original)
            fetch.return_value = io.BytesIO(original)
            second = target.with_name("vo-take2.mp3")
            save_take.save(self.url, second)
            self.assertEqual(second.read_bytes(), original)
            with self.assertRaises(FileExistsError):
                save_take.save(self.url, target)
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(fetch.call_count, 3)


if __name__ == "__main__":
    unittest.main()

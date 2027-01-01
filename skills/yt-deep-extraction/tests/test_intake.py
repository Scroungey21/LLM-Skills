"""Offline regression tests. No accounts, installs, network access or media."""
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import yt_analyzer as yt

VID = "T01vMi-6Nhw"


class IntakeTests(unittest.TestCase):
    def test_urls(self):
        for link in (VID, "https://youtube.com/shorts/" + VID + "?si=test",
                     "https://www.youtube.com/watch?v=" + VID + "&t=10s",
                     "https://m.youtube.com/watch?list=abc&v=" + VID,
                     "//youtu.be/" + VID, "youtube.com/live/" + VID,
                     "https://www.youtube-nocookie.com/embed/" + VID):
            with self.subTest(link=link):
                self.assertEqual(yt.extract_video_id(link), VID)
        self.assertEqual(yt.extract_video_id("-sE1kz-fypI"), "-sE1kz-fypI")

    def test_reject_lookalikes_and_partial_ids(self):
        for link in ("notyoutube.com/watch?v=" + VID, "https://youtu.be/" + VID + "A",
                     "https://youtube.com.evil/shorts/" + VID, "https://bad@youtube.com/shorts/" + VID,
                     "https://youtube.com/watch?v=" + VID + "&v=12345678901",
                     "https://other.test/?url=https://youtu.be/" + VID, "ftp://youtu.be/" + VID,
                     "https://youtu.be/" + VID + "/more", VID[:-1], "https://[invalid"):
            with self.subTest(link=link):
                self.assertIsNone(yt.extract_video_id(link))

    def test_offsets_and_playlist(self):
        self.assertEqual(yt.source_time("https://youtu.be/" + VID + "#t=1m4s"), "1m4s")
        self.assertEqual(yt.source_time("https://youtube.com/embed/" + VID + "?start=17"), "17")
        self.assertIsNone(yt.source_time("https://youtu.be/" + VID + "?t=untrusted"))
        self.assertEqual(yt.extract_playlist_id("youtube.com/playlist?x=7&list=PL123"), "PL123")
        self.assertFalse(yt.is_channel_url("notyoutube.com/@test"))

    def test_subtitle_filename_and_isolation(self):
        path = []
        def write_subtitle(instance, args, timeout):
            self.assertEqual(args[args.index("--sub-langs") + 1], "de,en")
            out = Path(args[args.index("--output") + 1]).parent
            path.append(out)
            doc = {"events": [{"tStartMs": 1500, "dDurationMs": 350, "segs": [{"utf8": "Hallo"}]}]}
            (out / (VID + ".de.json3")).write_text(json.dumps(doc), encoding="utf8")
        with patch.object(yt, "TranscriptBackend") as tb, \
             patch.object(yt.YtDlpBackend, "__init__", lambda o: setattr(o, "available", True)), \
             patch.object(yt.YtDlpBackend, "_run_yt_dlp", write_subtitle):
            tb.return_value.available = False
            out = yt.fetch_transcript("youtu.be/" + VID + "?t=4", ["de", "en"])
        self.assertEqual(out["language"], "de")
        self.assertIsNone(out["is_generated"])
        self.assertEqual(out["source_time"], "4")
        self.assertEqual(out["full_text"], "Hallo")
        self.assertEqual(out["segments"][0]["start"], 1.5)
        self.assertFalse(path[0].exists())

    def test_tab_and_missing_views(self):
        with patch.object(yt, "YtDlpBackend") as backend:
            b = backend.return_value
            b.channel_info.return_value = {}
            b.flat_playlist.return_value = [{"id": VID, "approx_duration_ms": 74123},
                                             {"id": VID}, {"id": "abcdefghijk", "view_count": 0},
                                             {"id": "ABCDEFGHIJK", "view_count": 100}]
            out = yt.fetch_channel("https://www.youtube.com/@example/shorts")
            b.flat_playlist.assert_called_once_with("https://www.youtube.com/@example/shorts", 0)
            self.assertEqual(out["total_videos"], 3)
            self.assertEqual(out["videos_with_view_counts"], 2)
            self.assertEqual(out["total_views"], 100)
            self.assertEqual(out["average_views"], 50)
            self.assertIsNone(out["videos"][0]["view_count"])
            self.assertEqual(yt.channel_analytics("@example")["views"]["median"], 50)
            b.flat_playlist.return_value = [{"id": VID}]
            self.assertIsNone(yt.fetch_channel("@example")["total_views"])
            self.assertEqual(yt.channel_analytics("@example")["views"], {})


if __name__ == "__main__":
    unittest.main()

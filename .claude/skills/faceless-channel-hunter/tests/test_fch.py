"""Offline tests for scripts/fch.py using a fake YouTube Data API transport.

Run: python3 -m unittest discover -s .claude/skills/faceless-channel-hunter/tests
"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import fch  # noqa: E402

AS_OF = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)


def ts(**delta):
    return fch.iso(AS_OF - timedelta(**delta))


def channel(cid, title, created, subs="1200", hidden=False, views="50000", count="3"):
    return {
        "id": cid,
        "snippet": {"title": title, "publishedAt": created, "country": "US", "thumbnails": {}},
        "statistics": {"subscriberCount": subs, "hiddenSubscriberCount": hidden, "viewCount": views, "videoCount": count},
        "contentDetails": {"relatedPlaylists": {"uploads": "UU" + cid[2:]}},
    }


def video(vid, cid, published, views, duration="PT8M", likes="100", comments="10", live=None):
    v = {
        "id": vid,
        "snippet": {"channelId": cid, "title": f"Video {vid}", "publishedAt": published, "liveBroadcastContent": live or "none",
                    "thumbnails": {"high": {"url": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"}}},
        "statistics": {"viewCount": str(views), "likeCount": likes, "commentCount": comments},
        "contentDetails": {"duration": duration},
    }
    if live:
        v["liveStreamingDetails"] = {}
    return v


A = "UC" + "a" * 22  # eligible, repeatable
B = "UC" + "b" * 22  # too old
C = "UC" + "c" * 22  # first video < 72h
D = "UC" + "d" * 22  # eligible single-hit, hidden subs, paginated uploads
E = "UC" + "e" * 22  # video predates channel -> manual review

CHANNELS = {
    A: channel(A, "Alpha Docs", ts(days=10)),
    B: channel(B, "Old Channel", ts(days=40)),
    C: channel(C, "Too Fresh", ts(days=5)),
    D: channel(D, "Delta Shorts", ts(days=14, hours=23), hidden=True),
    E: channel(E, "Migrated", ts(days=6)),
}
VIDEOS = {
    A: [video("a1", A, ts(days=9), 90000), video("a2", A, ts(days=6), 60000), video("a3", A, ts(days=2), 30000)],
    B: [video("b1", B, ts(days=39), 10)],
    C: [video("c1", C, ts(hours=48), 5000)],
    D: [video(f"d{i}", D, ts(days=13, hours=-i), 1_000_000 if i == 7 else 500, duration="PT40S") for i in range(60)],
    E: [video("e1", E, ts(days=30), 1000)],
}


class FakeApi:
    def __init__(self):
        self.calls = []

    def __call__(self, resource, params):
        self.calls.append((resource, dict(params)))
        if resource == "search":
            if params.get("q") == "quota":
                return 403, {"error": {"errors": [{"reason": "quotaExceeded"}], "message": "quota"}}
            items = [
                {"id": {"kind": "youtube#video", "videoId": "a1"}, "snippet": {"channelId": A, "channelTitle": "Alpha Docs", "publishedAt": ts(days=9)}},
                {"id": {"kind": "youtube#video", "videoId": "a2"}, "snippet": {"channelId": A, "channelTitle": "Alpha Docs", "publishedAt": ts(days=6)}},
                {"id": {"kind": "youtube#video", "videoId": "d7"}, "snippet": {"channelId": D, "channelTitle": "Delta Shorts", "publishedAt": ts(days=13)}},
            ] if params["type"] == "video" else [
                {"id": {"kind": "youtube#channel", "channelId": C}, "snippet": {"channelId": C, "title": "Too Fresh"}},
            ]
            return 200, {"items": items}
        if resource == "channels":
            if "forHandle" in params:
                return 200, {"items": [{"id": A}]} if params["forHandle"] == "@alphadocs" else {"items": []}
            ids = params["id"].split(",")
            return 200, {"items": [CHANNELS[i] for i in ids if i in CHANNELS]}
        if resource == "playlistItems":
            cid = "UC" + params["playlistId"][2:]
            vids = VIDEOS[cid]
            start = int(params.get("pageToken") or 0)
            page = vids[start:start + 50]
            body = {"items": [{"contentDetails": {"videoId": v["id"]}} for v in page]}
            if start + 50 < len(vids):
                body["nextPageToken"] = str(start + 50)
            return 200, body
        if resource == "videos":
            ids = set(params["id"].split(","))
            return 200, {"items": [v for vs in VIDEOS.values() for v in vs if v["id"] in ids]}
        return 404, {"error": {"message": "unknown"}}


def client(budget=10_000):
    return fch.YouTubeClient(transport=FakeApi(), quota_budget=budget, sleep=lambda s: None)


class HelperTests(unittest.TestCase):
    def test_parse_duration(self):
        self.assertEqual(fch.parse_duration("PT1H2M3S"), 3723)
        self.assertEqual(fch.parse_duration("PT45S"), 45)
        self.assertEqual(fch.parse_duration("P1DT1M"), 86460)
        self.assertIsNone(fch.parse_duration("garbage"))

    def test_parse_ts_fractional(self):
        self.assertEqual(fch.iso(fch.parse_ts("2026-12-01T10:00:00.1234567Z")), "2026-12-01T10:00:00Z")

    def test_percentiles_ties(self):
        p = fch._percentiles({"a": 1, "b": 1, "c": 3})
        self.assertEqual(p["a"], p["b"])
        self.assertEqual(p["c"], 1.0)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = fch.SnapshotStore(Path(self.tmp.name) / "snapshots.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def run_verify(self, ids, c=None):
        c = c or client()
        results, errors = fch.verify(c, ids, AS_OF, self.store)
        return {r["channel_id"]: r for r in results}, errors, c

    def test_discovery_dedupes_by_channel_id_and_uses_15_day_window(self):
        c = client()
        leads, cov = fch.discover(c, fch.DiscoveryOptions(queries=["history"], as_of=AS_OF), exclude=set())
        self.assertEqual(set(leads), {A, D, C})
        self.assertEqual(len(leads[A]["discovered_via"]), 2)
        search_params = [p for r, p in c.transport.calls if r == "search"]
        self.assertEqual(search_params[0]["publishedAfter"], ts(days=15))
        self.assertEqual(c.units_used, 200)

    def test_discovery_respects_exclusions_and_budget(self):
        c = client()
        leads, cov = fch.discover(c, fch.DiscoveryOptions(queries=["a", "b"], as_of=AS_OF, search_unit_budget=300), exclude={A})
        self.assertNotIn(A, leads)
        self.assertEqual(cov["search_calls"], 3)
        self.assertIn("discovery share", cov["stopped_early"])

    def test_hard_gates(self):
        res, errors, _ = self.run_verify([A, B, C, D, E, "UC" + "z" * 22])
        self.assertEqual(res[A]["gate_status"], "passed")
        self.assertEqual(res[B]["gate_status"], "rejected")
        self.assertTrue(res[B]["gate_reasons"][0].startswith("channel_older_than_15_days"))
        self.assertEqual(res[C]["gate_status"], "rejected")
        self.assertIn("younger_than_72h", res[C]["gate_reasons"][0])
        self.assertEqual(res[D]["gate_status"], "passed")
        self.assertEqual(res[E]["gate_status"], "needs_manual_review")
        self.assertEqual(len(errors), 1)

    def test_old_channel_skips_upload_crawl(self):
        _, _, c = self.run_verify([B])
        self.assertFalse(any(r == "playlistItems" for r, _ in c.transport.calls))

    def test_pagination_covers_all_uploads(self):
        res, _, _ = self.run_verify([D])
        perf = res[D]["performance"]
        self.assertEqual(perf["videos_inspected"], 60)
        self.assertTrue(perf["uploads_history_complete"])
        self.assertEqual(perf["breakout"]["label"], "single_hit_candidate")
        self.assertEqual(perf["dominant_format"], "short_likely")
        self.assertIsNone(res[D]["subscribers"])
        self.assertIsNone(perf["views_to_subscribers_top_video"])
        self.assertEqual(res[D]["subscriber_momentum"]["status"], "hidden")

    def test_incomplete_history_is_not_ranked(self):
        c = client()
        results, _ = fch.verify(c, [D], AS_OF, self.store, max_videos=50)
        self.assertEqual(results[0]["gate_status"], "first_upload_age_unverified")
        self.assertEqual(fch.rank(results), [])

    def test_metrics_and_breakout(self):
        res, _, _ = self.run_verify([A])
        r = res[A]
        perf = r["performance"]
        self.assertEqual(perf["top_video"]["video_id"], "a1")
        self.assertEqual(perf["top_video"]["views_per_day"], 10000.0)
        self.assertEqual(perf["median_views"], 60000)
        self.assertEqual(perf["breakout"]["label"], "repeatable_candidate")
        self.assertEqual(perf["views_to_subscribers_top_video"], 75.0)
        self.assertEqual([v["video_id"] for v in perf["last_10_uploads"]], ["a3", "a2", "a1"])
        self.assertEqual(r["first_video_age_days"], 9.0)
        self.assertEqual(r["faceless_confidence"], "pending_inspection")
        self.assertEqual(r["subscriber_momentum"]["status"], "not_directly_measurable")

    def test_subscriber_momentum_needs_two_dated_observations(self):
        self.store.append([{"channel_id": A, "observed_at": ts(days=2), "subscriber_count": 200, "hidden": False}])
        res, _, _ = self.run_verify([A])
        m = res[A]["subscriber_momentum"]
        self.assertEqual(m["status"], "verified_self_collected")
        self.assertEqual(m["delta"], 1000)
        self.assertEqual(m["per_day"], 500.0)

    def test_scoring_separates_shorts_and_long_form_and_leaves_judgment_null(self):
        res, _, _ = self.run_verify([A, D])
        ranked = fch.rank(list(res.values()))
        self.assertEqual(len(ranked), 2)
        groups = {r["channel_id"]: r["comparison_group"] for r in ranked}
        self.assertEqual(groups, {A: "long_form_or_live", D: "shorts"})
        for r in ranked:
            self.assertIsNone(r["score"]["topic_demand"]["points"])
            self.assertIsNone(r["score"]["subscriber_momentum"]["points"])
            self.assertLessEqual(r["auto_score"], r["auto_score_max"])

    def test_quota_budget_enforced(self):
        c = client(budget=150)
        c.get("search", q="x", type="video")
        with self.assertRaises(fch.QuotaBudgetExhausted):
            c.get("search", q="y", type="video")

    def test_api_error_raised(self):
        with self.assertRaises(fch.ApiError) as cm:
            client().get("search", q="quota", type="video")
        self.assertEqual(cm.exception.reason, "quotaExceeded")

    def test_resolve_refs(self):
        ids, bad = fch.resolve_channel_refs(client(), [f"https://www.youtube.com/channel/{B}", "@alphadocs", "https://youtube.com/@nobody", "hello"])
        self.assertEqual(ids, [B, A])
        self.assertEqual(len(bad), 2)

    def test_write_outputs(self):
        c = client()
        res, errors = fch.verify(c, [A, B, C, D], AS_OF, self.store)
        ranked = fch.rank(res)
        cov = {"results_seen": 4, "stopped_early": None}
        meta = fch._meta(AS_OF, "Auto Discovery", object(), c, cov, {i: {} for i in [A, B, C, D]}, res, ranked)
        out = Path(self.tmp.name) / "run"
        fch.write_outputs(out, meta, {}, res, ranked, errors, c)
        for f in ("candidates.json", "evidence.json", "ranked.csv", "rejected.csv", "api_log.json", "summary.md"):
            self.assertTrue((out / f).exists(), f)
        self.assertEqual(meta["funnel"]["passed_both_gates"], 2)
        self.assertEqual(meta["funnel"]["passed_age_gate"], 3)
        log = json.loads((out / "api_log.json").read_text())
        self.assertNotIn("key", json.dumps(log["calls"]))
        self.assertIn("Alpha Docs", (out / "summary.md").read_text())


if __name__ == "__main__":
    unittest.main()

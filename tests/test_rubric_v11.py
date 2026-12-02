"""Rubric v1.1: insufficient data, honest 1–5 scale, quality-only rank,
demo exclusion, no anchoring and the new coaching format. All offline."""
from __future__ import annotations

import json
import sqlite3
import unittest

from fastapi.testclient import TestClient

from test_accounts import make_client
from test_audio import app
from app import accounts, coach, db, exports, rubric, scoring
from app.schemas import Feedback


def _rubric(scores: dict) -> list[dict]:
    out = []
    for cid in [c["id"] for c in rubric.CRITERIA]:
        value = scores.get(cid)
        if value is None:
            out.append({"id": cid, "label": cid, "score": None, "status": "insufficient_data",
                        "reason": "Not visible in a plan", "evidence": ""})
        else:
            out.append({"id": cid, "label": cid, "score": value, "evidence": "quote"})
    return out


NEW_FEEDBACK = {
    "summary": "Короткий итог.",
    "analysis_scope": {"source": "План урока", "visible": ["цели"], "not_visible": ["реакция учеников"]},
    "rubric": _rubric({"objectives": 3, "structure_pacing": 2, "explanation_practice": 3,
                       "differentiation": 2, "language_clarity": 4}),
    "strengths": [{"text": "Цель", "evidence": "«Цель урока…»"}],
    "improvements": [{"text": "Поддержка: карточки", "evidence": "Не все справятся"}],
    "main_focus": {"criterion": "differentiation", "title": "Поддержка", "why": "…", "growth_goal_link": ""},
    "micro_action": {"when": "Перед практикой", "teacher_says_or_does": "Раздаю карточки", "students_do": "Выбирают уровень"},
    "rehearsal": "Проговорите инструкцию вслух.",
    "success_check": {"teacher_action_check": "Раздал карточки", "student_evidence_check": "Каждый начал работу"},
    "next_attempt": "Принесите план следующего урока.",
    "development_plan": {"week1": {"focus": "Поддержка", "actions": ["Шаг 1"]},
                         "week2": {"focus": "Проверка", "actions": ["Шаг 2"]}},
}


class ScaleTests(unittest.TestCase):
    def test_s5_formula(self):
        self.assertEqual(scoring.to_five(1), 1.0)
        self.assertEqual(scoring.to_five(4), 5.0)
        self.assertEqual(scoring.to_five(2.5), 3.0)
        self.assertEqual(accounts.display_score(2.5), 3.0)
        self.assertIsNone(scoring.to_five(None))

    def test_delta_scaled_by_four_thirds(self):
        self.assertAlmostEqual(scoring.delta_to_five(0.75), 1.0)
        self.assertAlmostEqual(scoring.delta_to_five(-1.5), -2.0)

    def test_quality_rating_maps_1_to_0_and_4_to_100(self):
        self.assertEqual(scoring.quality_rating(1.0), 0)
        self.assertEqual(scoring.quality_rating(4.0), 100)


class InsufficientDataTests(unittest.TestCase):
    def test_na_excluded_from_average(self):
        fb = Feedback.model_validate(NEW_FEEDBACK)
        self.assertEqual(fb.scored_count(), 5)
        self.assertIsNone(fb.scores_dict()["engagement"])
        self.assertAlmostEqual(fb.average_score(), (3 + 2 + 3 + 2 + 4) / 5)

    def test_fewer_than_three_scored_gives_no_overall(self):
        data = dict(NEW_FEEDBACK, rubric=_rubric({"objectives": 4, "structure_pacing": 3}))
        fb = Feedback.model_validate(data)
        self.assertEqual(fb.scored_count(), 2)
        self.assertIsNone(fb.average_score())
        self.assertIsNone(scoring.effective_average(0.0, fb.scores_dict()))

    def test_legacy_aliases_become_insufficient(self):
        data = dict(NEW_FEEDBACK)
        data["rubric"] = [dict(item) for item in NEW_FEEDBACK["rubric"]]
        data["rubric"][0] = {"id": "objectives", "label": "x", "score": 0, "status": "n/a", "evidence": ""}
        fb = Feedback.model_validate(data)
        self.assertEqual(fb.rubric[0].status, "insufficient_data")
        self.assertIsNone(fb.rubric[0].score)

    def test_presentation_text_demo_marks_engagement_na(self):
        fb = coach.analyze_material(teacher_name="T", language="ru", subject="Физика", grade="9",
                                    material_type="presentation_text", text="Слайд 1. Закон Ома.", history=[])
        items = {item.id: item for item in fb.rubric}
        self.assertEqual(items["engagement"].status, "insufficient_data")
        self.assertTrue(items["engagement"].reason)
        self.assertEqual(fb.rubric_version, rubric.RUBRIC_VERSION)


class CoachingFormatTests(unittest.TestCase):
    def test_new_fields_parse_and_fill_legacy_micro_actions(self):
        fb = Feedback.model_validate(NEW_FEEDBACK)
        self.assertEqual(fb.main_focus.criterion, "differentiation")
        self.assertTrue(fb.micro_actions)
        self.assertEqual(fb.success_check.student_evidence_check, "Каждый начал работу")

    def test_old_v1_record_still_loads_and_exports(self):
        old = {
            "summary": "Old", "progress_note": "Old note",
            "rubric": [{"id": c["id"], "label": c["id"], "score": 3, "evidence": "e"} for c in rubric.CRITERIA],
            "strengths": [{"text": "a", "evidence": "b"}],
            "improvements": [{"text": "a", "priority": "high"}],
            "micro_actions": ["Do X"],
            "development_plan": {"week1": {"focus": "f", "actions": ["a"]}, "week2": {"focus": "g", "actions": ["b"]}},
        }
        fb = Feedback.model_validate(old)
        self.assertEqual(fb.average_score(), 3.0)
        self.assertIsNone(fb.micro_action)
        analysis = {"feedback": old, "average_score": 3.0, "scores": {c["id"]: 3 for c in rubric.CRITERIA},
                    "language": "ru", "subject": "M", "grade": "7", "material_type": "lesson_plan",
                    "created_at": "2026-11-01T10:00"}
        self.assertTrue(exports.build_pdf(analysis).startswith(b"%PDF"))
        self.assertGreater(len(exports.build_docx(analysis)), 1000)

    def test_export_uses_five_point_scale_and_insufficient_label(self):
        from io import BytesIO
        from docx import Document
        analysis = {
            "feedback": NEW_FEEDBACK,
            "average_score": (3 + 2 + 3 + 2 + 4) / 5,
            "scores": {"objectives": 3, "structure_pacing": 2, "explanation_practice": 3,
                       "differentiation": 2, "engagement": None, "language_clarity": 4},
            "language": "ru", "subject": "M", "grade": "7", "material_type": "lesson_plan",
            "created_at": "2026-11-01T10:00",
        }
        text = "\n".join(p.text for p in Document(BytesIO(exports.build_docx(analysis, "ru"))).paragraphs)
        self.assertIn("Недостаточно данных", text)
        self.assertIn("/ 5", text)
        self.assertIn("3.7/5", text)
        self.assertIn("5.0/5", text)
        self.assertNotIn("из 4", text)
        self.assertNotIn("1/4", text)
        self.assertNotIn("/4", text)
        kk = "\n".join(p.text for p in Document(BytesIO(exports.build_docx(analysis, "kk"))).paragraphs)
        self.assertIn("Дерек жеткіліксіз", kk)

    def test_new_record_with_no_overall_exports(self):
        data = dict(NEW_FEEDBACK, rubric=_rubric({"objectives": 4}))
        analysis = {"feedback": data, "average_score": 0.0, "scores": {"objectives": 4, "engagement": None},
                    "language": "kk", "subject": "M", "grade": "7", "material_type": "lesson_plan",
                    "created_at": "2026-11-01T10:00"}
        self.assertTrue(exports.build_pdf(analysis).startswith(b"%PDF"))
        self.assertGreater(len(exports.build_docx(analysis, "en")), 1000)


class NoAnchoringTests(unittest.TestCase):
    def test_prompt_contains_no_prior_scores(self):
        history = [{
            "created_at": "2026-11-01", "average_score": 3.37, "scores": {"objectives": 4, "engagement": 2},
            "result": {"progress_note": "Avg 3.37/4", "main_focus": {"criterion": "engagement"},
                       "micro_actions": ["Ask three students"]},
            "feedback": {"main_focus": {"criterion": "engagement"}, "micro_actions": ["Ask three students"]},
        }]
        messages = coach._build_messages(teacher_name="T", language="en", subject="Math", grade="7",
                                         material_type="lesson_plan", text="Lesson plan text", history=history)
        prompt = "\n".join(m["content"] for m in messages)
        self.assertNotIn("3.37", prompt)
        self.assertNotIn("Avg", prompt)
        self.assertNotIn("4/4", prompt)
        self.assertNotIn("2/4", prompt)
        self.assertIn("insufficient_data", prompt)
        self.assertIn("Boundary 2→3", prompt)

    def test_progress_note_is_built_in_code(self):
        fb = coach.analyze_material(teacher_name="T", language="en", subject="Math", grade="7",
                                    material_type="lesson_plan", text="Goal: graph. Practice.", history=[])
        self.assertTrue(fb.progress_note)

    def test_language_clarity_does_not_require_two_languages(self):
        lc = rubric.CRITERIA_BY_ID["language_clarity"]
        text = json.dumps(lc, ensure_ascii=False).lower()
        self.assertNotIn("both kazakh and russian", text)
        md = open("chatgpt_edu/knowledge/CoTeach_rubric.md", encoding="utf-8").read().lower()
        self.assertNotIn("билингв", md.replace("не штраф", ""))


class RankAndDemoTests(unittest.TestCase):
    def test_rank_uses_quality_not_count(self):
        many_weak = accounts.derive_progression([
            {"created_at": "2026-11-01", "subject": "Math", "grade": "7", "text": f"weak lesson {i}", "average_score": 2.0} for i in range(40)])
        few_strong = accounts.derive_progression([
            {"created_at": "2026-11-01", "subject": "Math", "grade": "7", "text": f"strong lesson {i}", "average_score": 3.7} for i in range(5)])
        self.assertGreater(few_strong["rank"]["level"], many_weak["rank"]["level"])
        self.assertEqual(many_weak["unique_lessons"], 40)

    def test_baseline_forming_before_five_lessons(self):
        data = accounts.derive_progression([
            {"created_at": "2026-11-01", "subject": "Math", "grade": "7", "text": f"baseline lesson {i}", "average_score": 3.9} for i in range(4)])
        self.assertIsNone(data["rank"]["level"])

    def test_demo_lessons_excluded_from_leaderboard_and_progress(self):
        client, fields, _ = make_client(display_name="Демо Учитель")
        response = client.post("/api/analyze", json={"teacher_name": "x", "subject": "Математика", "grade": "7",
                               "language": "ru", "material_type": "lesson_plan",
                               "text": "Цель урока: построить график. Практика и рефлексия."})
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertTrue(body["is_demo"])
        self.assertEqual(body["source_mode"], "demo")
        self.assertEqual(body["rubric_version"], rubric.RUBRIC_VERSION)
        profile = client.get("/api/profile").json()
        self.assertEqual(profile["unique_lessons"], 0)
        self.assertEqual(profile["demo_lessons"], 1)
        board = TestClient(app).get("/api/leaderboard").json()
        self.assertNotIn("Демо Учитель", [row["display_name"] for row in board["entries"]])
        self.assertEqual(board.get("sort"), "quality")

    def test_ranks_catalog_exposes_s5_thresholds(self):
        payload = TestClient(app).get("/api/ranks").json()
        self.assertEqual([lvl["threshold_score5"] for lvl in payload["levels"]], list(accounts.RANK_THRESHOLDS_S5))

    def test_rubric_api_has_descriptors(self):
        data = TestClient(app).get("/api/rubric").json()
        self.assertEqual(len(data), 6)
        first = data[0]
        self.assertIn("descriptors", first)
        blob = json.dumps(first["descriptors"], ensure_ascii=False)
        for level in ("1", "2", "3", "4"):
            self.assertIn(level, blob)


class _FakeConn:
    pg = False

    def __init__(self):
        self.raw = sqlite3.connect(":memory:")
        self.raw.row_factory = sqlite3.Row

    def execute(self, sql, params=()):
        return self.raw.execute(sql, tuple(params))


class MigrationTests(unittest.TestCase):
    def test_migration_is_idempotent_and_backfills(self):
        conn = _FakeConn()
        conn.execute("CREATE TABLE materials (id INTEGER PRIMARY KEY, text TEXT)")
        conn.execute("CREATE TABLE analyses (id INTEGER PRIMARY KEY, material_id INTEGER, result_json TEXT, average_score REAL)")
        conn.execute("CREATE TABLE program_weeks (id INTEGER PRIMARY KEY, result_json TEXT)")
        conn.execute("INSERT INTO materials VALUES (1, 'my own real lesson')")
        conn.execute("INSERT INTO materials VALUES (2, 'другой урок')")
        conn.execute("INSERT INTO analyses VALUES (1, 1, ?, 3.0)", (json.dumps({"summary": "Real"}),))
        conn.execute("INSERT INTO analyses VALUES (2, 2, ?, 3.0)", (json.dumps({"summary": "демонстрационная обратная связь (демо-режим)"}, ensure_ascii=False),))
        db.ensure_analysis_columns(conn)
        db.ensure_analysis_columns(conn)  # second run must be a no-op
        rows = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM analyses").fetchall()}
        self.assertEqual(rows[1]["is_demo"], 0)
        self.assertEqual(rows[1]["source_mode"], "live")
        self.assertEqual(rows[2]["is_demo"], 1)
        self.assertEqual(rows[2]["source_mode"], "demo")
        self.assertIn("is_demo", db._table_columns(conn, "program_weeks"))


if __name__ == "__main__":
    unittest.main()

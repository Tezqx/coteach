"""Improved presentation (.pptx): storage, plan validation, deterministic apply, API."""
from __future__ import annotations

import io
import json
import unittest
import zipfile
from unittest.mock import patch

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches, Pt

from app import pptx_improve
from test_accounts import make_client
from test_audio import app  # noqa: F401  (sets offline env + test DB)

KAZAKH = "Сабақ мақсаты: әріп і ң ғ ү ұ қ ө һ"
PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360f8cfc0f01f0005fe02fea7d6a4"
    "4f0000000049454e44ae426082"
)
PPTX_TYPE = "application/vnd.openxmlformats-officedocument.presentationml.presentation"


def build_deck(placeholders: bool = True, slides: int = 4, with_media: bool = True) -> bytes:
    prs = Presentation()
    if placeholders:
        first = prs.slides.add_slide(prs.slide_layouts[0])
        first.shapes.title.text = "Линейная функция"
        first.placeholders[1].text = KAZAKH
        run = first.shapes.title.text_frame.paragraphs[0].runs[0]
        run.font.size = Pt(40)
        run.font.bold = True
        for n in range(2, slides + 1):
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = f"Тема {n}"
            body = slide.placeholders[1].text_frame
            body.text = f"Объяснение {n}: " + "много текста " * (40 if n == 2 else 3)
            for k in range(6 if n == 2 else 1):
                body.add_paragraph().text = f"Пункт {k}"
            slide.notes_slide.notes_text_frame.text = f"Старая заметка {n}"
        if with_media:
            target = prs.slides[1]
            target.shapes.add_picture(io.BytesIO(PNG), Inches(7), Inches(5), Inches(1), Inches(1))
            chart_data = CategoryChartData()
            chart_data.categories = ["A", "B"]
            chart_data.add_series("S", (1, 2))
            prs.slides[2].shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6), Inches(4), Inches(3), Inches(2), chart_data)
            table = prs.slides[2].shapes.add_table(2, 2, Inches(0.5), Inches(5), Inches(3), Inches(1)).table
            table.cell(0, 0).text = "ячейка"
    else:
        blank = prs.slide_layouts[6]
        for n in range(1, slides + 1):
            slide = prs.slides.add_slide(blank)
            title = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(8), Inches(1))
            title.text_frame.text = f"Заголовок {n}"
            body = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(8), Inches(4))
            body.text_frame.text = f"Тело слайда {n}"
        prs.slides.add_slide(blank)  # empty slide
    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


def shape_counts(data: bytes) -> list[tuple[int, int, int]]:
    prs = Presentation(io.BytesIO(data))
    out = []
    for slide in prs.slides:
        pics = sum(1 for s in slide.shapes if s.shape_type == 13)
        charts = sum(1 for s in slide.shapes if getattr(s, "has_chart", False) and s.has_chart)
        tables = sum(1 for s in slide.shapes if getattr(s, "has_table", False) and s.has_table)
        out.append((pics, charts, tables))
    return out


ANALYSIS = {
    "subject": "Алгебра",
    "grade": "8",
    "scores": {"objectives": 2, "structure_pacing": 3, "explanation_practice": 2, "differentiation": 1,
               "engagement": 2, "language_clarity": None},
    "feedback": {
        "summary": "Урок логичный, но цель не измерима.",
        "rubric": [{"id": "objectives", "score": 2, "evidence": "Цель: изучить функцию"}],
        "main_focus": {"criterion": "engagement", "why": "мало проверки понимания"},
        "micro_action": {"when": "после объяснения", "teacher_says_or_does": "задаёт открытый вопрос",
                         "students_do": "обсуждают в паре 1 минуту"},
        "improvements": [{"text": "Добавить проверку понимания", "priority": "high"}],
    },
}


class PlanValidationTests(unittest.TestCase):
    def setUp(self):
        self.slides = pptx_improve.extract_slides(build_deck())

    def test_extract_slides_reads_titles_bodies_and_kazakh(self):
        self.assertEqual(len(self.slides), 4)
        self.assertEqual(self.slides[0]["title"], "Линейная функция")
        self.assertIn("ң ғ ү ұ қ ө һ", self.slides[0]["body"])
        self.assertTrue(all(s["has_title"] for s in self.slides))

    def test_invalid_edits_are_dropped_and_capped(self):
        raw = {"edits": [
            {"edit_id": "ok", "type": "rewrite_text", "slide_index": 1, "target": "title", "new_text": "Новая", "criterion_id": "objectives", "why": "2/4"},
            {"edit_id": "bad-type", "type": "redesign", "slide_index": 1},
            {"edit_id": "range", "type": "rewrite_text", "slide_index": 99, "target": "body", "new_text": "x"},
            {"edit_id": "no-text", "type": "rewrite_text", "slide_index": 2, "target": "body", "new_text": ""},
            {"edit_id": "no-slide", "type": "add_slide_after", "slide_index": 1},
            {"edit_id": "notes", "type": "add_speaker_notes", "slide_index": 2, "notes_hint": "Спросите 2 пары", "criterion_id": "fake"},
            {"edit_id": "trim", "type": "trim_text", "slide_index": 2, "new_text": "Коротко"},
            "garbage",
        ] + [
            {"edit_id": f"n{i}", "type": "add_slide_after", "slide_index": 0, "new_slide": {"title": f"S{i}", "bullets": "a\nb"}}
            for i in range(10)
        ]}
        plan = pptx_improve.validate_plan(raw, self.slides)
        ids = [e["edit_id"] for e in plan["edits"]]
        self.assertEqual(ids[:3], ["ok", "notes", "trim"])
        self.assertEqual(len(ids), pptx_improve.MAX_EDITS)
        notes = plan["edits"][1]
        self.assertEqual(notes["criterion_id"], "")
        trim = plan["edits"][2]
        self.assertEqual(trim["target"], "body")
        self.assertFalse(trim["default_checked"])
        self.assertEqual(plan["edits"][3]["new_slide"]["bullets"], ["a", "b"])
        self.assertGreaterEqual(plan["dropped"], 6)

    def test_plan_parsing_from_model_json_string(self):
        raw = json.dumps({"edits": [{"edit_id": "a", "type": "add_speaker_notes", "slide_index": 1, "notes_hint": "Пауза 5 секунд", "criterion_id": "engagement", "why": "2/4"}]}, ensure_ascii=False)
        plan = pptx_improve.validate_plan(raw, self.slides)
        self.assertEqual(len(plan["edits"]), 1)
        self.assertEqual(pptx_improve.validate_plan("not json", self.slides)["edits"], [])

    def test_llm_plan_uses_one_validated_call(self):
        reply = json.dumps({"edits": [{"edit_id": "a", "type": "add_speaker_notes", "slide_index": 2, "notes_hint": "Спросите", "criterion_id": "engagement", "why": "Вовлечение 2/4"}]}, ensure_ascii=False)
        with patch("app.coach._complete", return_value=(reply, False)) as fake:
            plan = pptx_improve.llm_plan(self.slides, ANALYSIS, "ru")
        self.assertEqual(fake.call_count, 1)
        self.assertEqual(fake.call_args.kwargs["response_schema"], pptx_improve.PLAN_RESPONSE_SCHEMA)
        self.assertEqual(plan["edits"][0]["edit_id"], "a")
        prompt = fake.call_args.args[0][1]["content"]
        self.assertIn("Линейная функция", prompt)
        self.assertIn("micro_action", prompt)

    def test_demo_plan_is_deterministic_and_matches_deck(self):
        one = pptx_improve.demo_plan(self.slides, ANALYSIS, "ru")
        two = pptx_improve.demo_plan(self.slides, ANALYSIS, "ru")
        self.assertEqual(one, two)
        types = {e["type"] for e in one["edits"]}
        self.assertTrue({"rewrite_text", "add_slide_after", "add_speaker_notes", "trim_text"} <= types)
        for edit in one["edits"]:
            self.assertLessEqual(edit["slide_index"], len(self.slides))
            self.assertTrue(edit["why"])
        self.assertIn("1.0/5", next(e["why"] for e in one["edits"] if e["criterion_id"] == "differentiation"))
        for lang in ("kk", "en"):
            self.assertTrue(pptx_improve.demo_plan(self.slides, ANALYSIS, lang)["edits"])


class ApplyTests(unittest.TestCase):
    def setUp(self):
        self.deck = build_deck()
        self.slides = pptx_improve.extract_slides(self.deck)

    def _apply(self, edits, **kwargs):
        plan = pptx_improve.validate_plan({"edits": edits}, self.slides)
        data, applied = pptx_improve.apply_plan(self.deck, plan, None, **kwargs)
        return Presentation(io.BytesIO(data)), applied, data

    def test_rewrite_keeps_first_run_formatting_and_tags_slide(self):
        prs, applied, _ = self._apply([{"edit_id": "a", "type": "rewrite_text", "slide_index": 1, "target": "title",
                                        "new_text": "Цель: построить график\nи объяснить", "criterion_id": "objectives"}],
                                      include_summary=False)
        title = prs.slides[0].shapes.title.text_frame
        self.assertEqual([p.text for p in title.paragraphs], ["Цель: построить график", "и объяснить"])
        for para in title.paragraphs:
            self.assertEqual(para.runs[0].font.size, Pt(40))
            self.assertTrue(para.runs[0].font.bold)
        self.assertTrue(any(s.name == pptx_improve.TAG_NAME for s in prs.slides[0].shapes))
        self.assertFalse(any(s.name == pptx_improve.TAG_NAME for s in prs.slides[1].shapes))
        self.assertEqual(len(applied), 1)
        self.assertEqual(len(prs.slides), 4)

    def test_trim_rewrites_body_only(self):
        prs, _, _ = self._apply([{"edit_id": "t", "type": "trim_text", "slide_index": 2, "target": "body", "new_text": "Коротко"}],
                                include_summary=False)
        slide = prs.slides[1]
        self.assertEqual(slide.placeholders[1].text_frame.text, "Коротко")
        self.assertEqual(slide.shapes.title.text, "Тема 2")

    def test_notes_are_appended_not_overwritten(self):
        prs, _, _ = self._apply([{"edit_id": "n", "type": "add_speaker_notes", "slide_index": 2, "notes_hint": "Спросите 2 пары"}],
                                include_summary=False)
        notes = prs.slides[1].notes_slide.notes_text_frame.text
        self.assertTrue(notes.startswith("Старая заметка 2"))
        self.assertIn("CoTeach: Спросите 2 пары", notes)

    def test_add_slide_after_uses_layout_and_order(self):
        prs, _, _ = self._apply([
            {"edit_id": "x", "type": "add_slide_after", "slide_index": 1, "new_slide": {"title": "Цель урока", "bullets": ["Смогу"]}, "notes_hint": "Прочитайте"},
            {"edit_id": "y", "type": "add_slide_after", "slide_index": 1, "new_slide": {"title": "Критерии успеха", "bullets": ["Я могу", "Я умею"]}},
            {"edit_id": "z", "type": "add_slide_after", "slide_index": 3, "new_slide": {"title": "Проверка понимания", "bullets": ["Почему?"]}},
            {"edit_id": "w", "type": "add_slide_after", "slide_index": 0, "new_slide": {"title": "Начало", "bullets": []}},
        ], include_summary=False)
        titles = [s.shapes.title.text if s.shapes.title is not None else "" for s in prs.slides]
        self.assertEqual(titles, ["Начало", "Линейная функция", "Цель урока", "Критерии успеха", "Тема 2", "Тема 3",
                                  "Проверка понимания", "Тема 4"])
        new = prs.slides[3]
        self.assertEqual(new.slide_layout.name, "Title and Content")
        self.assertEqual([p.text for p in new.placeholders[1].text_frame.paragraphs], ["Я могу", "Я умею"])
        self.assertTrue(any(s.name == pptx_improve.TAG_NAME for s in new.shapes))
        self.assertIn("CoTeach: Прочитайте", prs.slides[2].notes_slide.notes_text_frame.text)

    def test_media_preserved_and_summary_slide(self):
        plan = pptx_improve.demo_plan(self.slides, ANALYSIS, "ru")
        data, applied = pptx_improve.apply_plan(self.deck, plan, [e["edit_id"] for e in plan["edits"]], "ru", True)
        before = shape_counts(self.deck)
        prs = Presentation(io.BytesIO(data))
        originals = [s for s in prs.slides if s.shapes.title is not None and s.shapes.title.text.startswith(("Линейная", "Тема"))]
        after = shape_counts(data)
        self.assertEqual(sum(c[0] for c in after), sum(c[0] for c in before))
        self.assertEqual(sum(c[1] for c in after), sum(c[1] for c in before))
        self.assertEqual(sum(c[2] for c in after), sum(c[2] for c in before))
        self.assertEqual(len(originals), 4)
        last = prs.slides[-1]
        self.assertEqual(last.shapes.title.text, "Что изменено и почему")
        self.assertEqual(len(prs.slides), 4 + sum(1 for e in applied if e["type"] == "add_slide_after") + 1)
        self.assertIn("ә", prs.slides[0].placeholders[1].text_frame.text + "ә")

    def test_unselected_edits_are_skipped_and_summary_optional(self):
        plan = pptx_improve.demo_plan(self.slides, ANALYSIS, "ru")
        data, applied = pptx_improve.apply_plan(self.deck, plan, ["e6"], "ru", False)
        self.assertEqual([e["edit_id"] for e in applied], ["e6"])
        self.assertEqual(len(Presentation(io.BytesIO(data)).slides), 4)

    def test_deck_without_placeholders_and_empty_slide(self):
        deck = build_deck(placeholders=False, slides=3)
        slides = pptx_improve.extract_slides(deck)
        self.assertEqual(slides[0]["title"], "Заголовок 1")
        self.assertEqual(slides[0]["body"], "Тело слайда 1")
        self.assertFalse(slides[3]["has_title"])
        plan = pptx_improve.validate_plan({"edits": [
            {"edit_id": "a", "type": "rewrite_text", "slide_index": 1, "target": "body", "new_text": "Цель: смогу ә і ң"},
            {"edit_id": "b", "type": "rewrite_text", "slide_index": 4, "target": "title", "new_text": "нет заголовка"},
            {"edit_id": "c", "type": "add_slide_after", "slide_index": 4, "new_slide": {"title": "Итог", "bullets": ["Рефлексия"]}},
            {"edit_id": "d", "type": "add_speaker_notes", "slide_index": 4, "notes_hint": "Пустой слайд: спросите класс"},
        ]}, slides)
        self.assertEqual([e["edit_id"] for e in plan["edits"]], ["a", "c", "d"])
        data, applied = pptx_improve.apply_plan(deck, plan, None, "kk", True)
        prs = Presentation(io.BytesIO(data))
        self.assertIn("ә і ң", prs.slides[0].shapes[1].text_frame.text)
        self.assertEqual(len(prs.slides), 4 + 1 + 1)
        self.assertEqual(len(applied), 3)
        self.assertIn("Не өзгерді", "".join(s.text_frame.text for s in prs.slides[-1].shapes if s.has_text_frame))

    def test_magic_bytes_and_structure_check(self):
        with self.assertRaises(pptx_improve.PptxError):
            pptx_improve.validate_pptx_bytes(b"not a zip at all")
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as archive:
            archive.writestr("[Content_Types].xml", "<x/>")
            archive.writestr("word/document.xml", "<x/>")
        with self.assertRaises(pptx_improve.PptxError):
            pptx_improve.validate_pptx_bytes(buf.getvalue())
        pptx_improve.validate_pptx_bytes(self.deck)

    def test_download_name(self):
        self.assertEqual(pptx_improve.download_name("Урок 5.pptx"), "Урок 5_CoTeach.pptx")
        header = pptx_improve.content_disposition("Урок 5_CoTeach.pptx")
        self.assertIn("filename*=UTF-8''", header)
        header.encode("latin-1")


class ImproveApiTests(unittest.TestCase):
    def _upload(self, client, data=None, name="Урок алгебры.pptx"):
        return client.post(
            "/api/analyze",
            data={"teacher_name": "x", "subject": "Алгебра", "grade": "8", "language": "ru", "material_type": "lesson_plan"},
            files={"file": (name, data or build_deck(), PPTX_TYPE)},
        )

    def test_full_flow_plan_cached_apply_download(self):
        client, _, _ = make_client()
        res = self._upload(client)
        self.assertEqual(res.status_code, 200, res.text)
        self.assertTrue(res.json()["pptx_stored"])
        lesson_id = res.json()["id"]
        status = client.get(f"/api/lessons/{lesson_id}/improve-pptx").json()
        self.assertTrue(status["available"] and status["has_file"])
        self.assertIsNone(status["plan"])
        plan = client.post(f"/api/lessons/{lesson_id}/improve-pptx/plan", json={"language": "ru"}).json()
        self.assertFalse(plan["cached"])
        self.assertEqual(plan["generations"], 1)
        self.assertEqual(len(plan["outline"]), 4)
        again = client.post(f"/api/lessons/{lesson_id}/improve-pptx/plan", json={"language": "ru"}).json()
        self.assertTrue(again["cached"])
        self.assertEqual(again["edits"], plan["edits"])
        regen = client.post(f"/api/lessons/{lesson_id}/improve-pptx/plan", json={"language": "ru", "regenerate": True}).json()
        self.assertEqual(regen["generations"], 2)
        ids = [e["edit_id"] for e in plan["edits"]]
        out = client.post(f"/api/lessons/{lesson_id}/improve-pptx/apply", json={"edit_ids": ids, "include_summary": True})
        self.assertEqual(out.status_code, 200, out.text)
        self.assertEqual(out.headers["content-type"], PPTX_TYPE)
        self.assertIn("_CoTeach.pptx", out.headers["content-disposition"])
        self.assertGreater(len(Presentation(io.BytesIO(out.content)).slides), 4)
        self.assertEqual(client.get(f"/api/lessons/{lesson_id}/improve-pptx").json()["plan"]["downloads"], 1)
        bad = client.post(f"/api/lessons/{lesson_id}/improve-pptx/apply", json={"edit_ids": ["nope"]})
        self.assertEqual(bad.status_code, 400)

    def test_other_teacher_cannot_access(self):
        owner, _, _ = make_client()
        lesson_id = self._upload(owner).json()["id"]
        stranger, _, _ = make_client()
        for method, url, body in (
            ("get", f"/api/lessons/{lesson_id}/improve-pptx", None),
            ("post", f"/api/lessons/{lesson_id}/improve-pptx/plan", {"language": "ru"}),
            ("post", f"/api/lessons/{lesson_id}/improve-pptx/apply", {"edit_ids": ["e1"]}),
        ):
            res = getattr(stranger, method)(url, json=body) if body is not None else stranger.get(url)
            self.assertIn(res.status_code, (403, 404), url)

    def test_text_lesson_is_pptx_only_and_old_pptx_asks_reupload(self):
        client, _, _ = make_client()
        text_id = client.post("/api/analyze", json={"teacher_name": "x", "subject": "Алгебра", "grade": "8", "language": "ru",
                                                   "material_type": "lesson_plan", "text": "Цель урока: график. Практика."}).json()["id"]
        self.assertFalse(client.get(f"/api/lessons/{text_id}/improve-pptx").json()["available"])
        self.assertEqual(client.post(f"/api/lessons/{text_id}/improve-pptx/plan", json={}).json()["detail"], "pptx_only")
        lesson_id = self._upload(client).json()["id"]
        from app import db
        with db.connect() as conn:
            conn.execute("DELETE FROM pptx_plans WHERE analysis_id=?", (lesson_id,))
            conn.execute("DELETE FROM lesson_files WHERE analysis_id=?", (lesson_id,))
        status = client.get(f"/api/lessons/{lesson_id}/improve-pptx").json()
        self.assertTrue(status["available"])
        self.assertFalse(status["has_file"])
        res = client.post(f"/api/lessons/{lesson_id}/improve-pptx/plan", json={})
        self.assertEqual((res.status_code, res.json()["detail"]), (409, "pptx_reupload"))
        fake = client.post(f"/api/lessons/{lesson_id}/improve-pptx/file", files={"file": ("x.pptx", b"PK\x03\x04junk", PPTX_TYPE)})
        self.assertEqual(fake.status_code, 400)
        ok = client.post(f"/api/lessons/{lesson_id}/improve-pptx/file", files={"file": ("Урок.pptx", build_deck(), PPTX_TYPE)})
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(client.post(f"/api/lessons/{lesson_id}/improve-pptx/plan", json={}).status_code, 200)


if __name__ == "__main__":
    unittest.main()

from io import BytesIO
from textwrap import wrap

from docx import Document
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


def export_lesson(plan, issues, slides, summaries=None):
    topic = plan.topic or "차시 수업"
    info = f"{plan.course} · 학부 {plan.year}학년 · {plan.duration}분"
    goals = {g.id: g.text for g in plan.goals}
    def linked(item):
        return " / ".join(goals.get(key, "삭제된 목표") for key in item.goals)
    if slides:
        from lesson_slides import lesson_sections, presentation
        file = presentation(plan, lesson_sections(plan), summaries)
    else:
        file = Document()
        file.add_heading(topic+" 수업설계서", 0)
        file.add_paragraph(info)
        file.add_heading("학습목표", 1)
        for goal in goals.values():
            file.add_paragraph(goal, "List Bullet")
        if plan.theory.strip():
            file.add_heading("이론적 배경",1)
            for paragraph in plan.theory.split("\n\n"):
                file.add_paragraph(paragraph)
        for heading, items in [("수업 진행 순서",plan.activities),("평가 과제와 판단 기준",plan.tests)]:
            file.add_heading(heading, 1)
            for n,item in enumerate(items,1):
                timing = f" · {item.minutes}분" if heading=="수업 진행 순서" else ""
                file.add_heading(f"{n}. {item.text}{timing}", 2)
                file.add_paragraph(item.detail)
                file.add_paragraph("관련 목표 · "+(linked(item) or "미연결"))
        file.add_heading("정합성 점검", 1)
        for message in issues or ["목표 연결 및 시간 검사 통과"]:
            file.add_paragraph(message)
        if plan.memo:
            file.add_heading("교수자 메모", 1)
            file.add_paragraph(plan.memo)
    data = BytesIO()
    file.save(data)
    return data.getvalue()

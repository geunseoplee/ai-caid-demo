from io import BytesIO
from textwrap import wrap

from docx import Document
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


def export_lesson(plan, issues, slides):
    topic = plan.topic or "차시 수업"
    info = f"{plan.course} · 학부 {plan.year}학년 · {plan.duration}분"
    goals = {g.id: g.text for g in plan.goals}
    def linked(item):
        return " / ".join(goals.get(key, "삭제된 목표") for key in item.goals)
    if slides:
        file = Presentation()
        file.slide_width = Inches(13.33)
        file.slide_height = Inches(7.5)

        def page(title, lines):
            lines = [part for line in lines for paragraph in line.splitlines()
                     for part in wrap(paragraph, width=32, break_long_words=True)]
            for start in range(0, max(1, len(lines)), 7):
                slide = file.slides.add_slide(file.slide_layouts[6])
                for y, size, content in [(0.65, 30, title + (" (계속)" if start else "")),
                                         (2, 21, "\n".join(lines[start:start+7]))]:
                    frame = slide.shapes.add_textbox(Inches(.85), Inches(y), Inches(11.6), Inches(5 if y==2 else 1.3)).text_frame
                    frame.word_wrap = True
                    frame.text = content
                    for p in frame.paragraphs:
                        p.font.name = "맑은 고딕"
                        p.font.size = Pt(size)
                        p.font.color.rgb = RGBColor.from_string("164B54" if y<1 else "26383C")
                        p.space_after = Pt(6)
        page("오늘의 수업", [topic, info])
        page("학습목표", list(goals.values()) or ["학습목표를 작성하세요."])
        page("도입 질문", [f"‘{topic}’와 관련해 이미 알고 있는 내용이나 경험은 무엇인가요?"])
        if plan.theory.strip():
            page("이론적 배경",plan.theory.splitlines())
        for n, item in enumerate(plan.activities, 1):
            page(f"활동 {n} · {item.minutes}분", [item.text, item.detail, linked(item)])
        for n, item in enumerate(plan.tests, 1):
            page(f"평가 과제 {n}", [item.text, item.detail])
        page("수업 정리", ["오늘 배운 내용을 한 문장으로 요약하세요.", "목표를 달성했음을 보여주는 활동 결과나 근거를 하나 제시하세요."])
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

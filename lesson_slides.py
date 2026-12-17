import re
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

LOGO = Path(__file__).with_name("hufs-logo.png")


def lesson_sections(plan):
    sections = []
    def add(label, title, text):
        lines = [line.strip() for line in re.split(r"\n+|(?<=[.!?])\s+", text) if line.strip()]
        if lines:
            sections.append(dict(label=label, title=title, lines=lines))
    add("학습목표", "오늘의 학습목표", "\n".join(g.text for g in plan.goals))
    add("도입", "생각 열기", f"{plan.topic or '오늘의 주제'}와 관련해 어떤 경험이 있나요?")
    for paragraph in re.split(r"\n\s*\n", plan.theory.strip()):
        rows = paragraph.splitlines()
        if len(rows) > 1 and all(re.match(r"^\s*[-•*]\s+", row) for row in rows[1:]):
            sections.append(dict(label="이론적 배경", title=rows[0].strip(),
                                 lines=[re.sub(r"^\s*[-•*]\s+", "", row).strip() for row in rows[1:]]))
        else:
            add("이론적 배경", "핵심 개념", paragraph)
    for n, item in enumerate(plan.activities,1):
        add(f"활동 {n}  /  {item.minutes}분", item.text or "수업활동", item.detail or item.text)
    for n, item in enumerate(plan.tests,1):
        add(f"평가 {n}", item.text or "평가 과제", item.detail or item.text)
    add("정리", "학습 확인", "오늘 배운 개념을 한 문장으로 설명하세요.\n활동 결과에서 그 개념을 적용한 부분을 찾아보세요.")
    return sections


def presentation(plan, sections, summaries=None):
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.33), Inches(7.5)
    def text(slide,x,y,w,h,value,size,color,bold=False):
        frame=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        frame.word_wrap=True
        p=frame.paragraphs[0]
        p.text=value
        p.font.name="맑은 고딕"
        p.font.size=Pt(size)
        p.font.bold=bold
        p.font.color.rgb=RGBColor.from_string(color)
    def rect(slide,x,y,w,h,color):
        shape=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        shape.fill.solid()
        shape.fill.fore_color.rgb=RGBColor.from_string(color)
        shape.line.fill.background()
    cover=deck.slides.add_slide(deck.slide_layouts[6])
    cover.shapes.add_picture(str(LOGO), Inches(.8), Inches(.55), width=Inches(2.5))
    rect(cover,0,2.05,13.33,5.45,"073B46")
    topic=plan.topic or "차시 수업"
    text(cover,.8,2.75,11.7,2.4,topic[:100],38 if len(topic)<45 else 28,"FFFFFF",True)
    text(cover,.8,5.9,11.5,.7,f"{plan.course}   /   학부 {plan.year}학년   /   {plan.duration}분",18,"BDE3DE")
    cover.notes_slide.notes_text_frame.text=topic
    for n,section in enumerate(sections):
        title=section["title"]
        lines=section["lines"]
        if summaries:
            title,lines=summaries[n]["title"],summaries[n]["points"]
        else:
            lines=[line if len(line)<=68 else line[:65].rsplit(" ",1)[0]+"…" for line in lines[:3]]
        slide=deck.slides.add_slide(deck.slide_layouts[6])
        text(slide,.8,.55,11,.55,section["label"],16,"146E72",True)
        text(slide,.8,1.2,11.8,1.22,title[:65],29 if len(title)<35 else 23,"103F49",True)
        for i,line in enumerate(lines):
            y=2.68+i*1.12
            rect(slide,.92,y+.13,.07,.47,"128687")
            text(slide,1.25,y,11.1,1.08,line,21 if len(line)<40 else 17,"273E49")
        rect(slide,.85,6.85,11.65,.02,"C5D9D8")
        text(slide,11.3,6.91,1,.36,f"{n+2:02d}",11,"52686B")
        slide.notes_slide.notes_text_frame.text=section["title"]+"\n"+"\n".join(section["lines"])
    return deck

import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import ParagraphStyle
import arabic_reshaper
from bidi.algorithm import get_display

pdfmetrics.registerFont(TTFont('Ar', '/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'))
pdfmetrics.registerFont(TTFont('ArB', '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'))

def T(s):  # shape arabic for reportlab
    if not s: return ''
    return get_display(arabic_reshaper.reshape(str(s)))

GOLD = colors.HexColor('#b8860b')
DARK = colors.HexColor('#1a2450')
LINE = colors.HexColor('#cccccc')
CAT_ORDER = ['قرآن ودين','أطفال','محليات وتوك شو','مسلسلات','أفلام عربي','دراما وأفلام عربي','أفلام أجنبي','أفلام','رياضة','أخبار','أغاني وموسيقى','وثائقيات','قنوات مسيحية','تعليمية وثقافية','طبخ','أزياء','اقتصاد','صحة','عام ومتنوع','قنوات عربية وعالمية','إذاعات','تسوق','إعلانات','تجريبية','OSN (مشفرة)','beIN (مشفرة)','محجوزة','أخرى']
SAT_AR = {'7w':'نايل سات 7.0 غربًا','26e':'بدر / عرب سات 26.0 شرقًا','25_5e':'سهيل سات 25.5 شرقًا','13e':'هوتبيرد 13.0 شرقًا','19_2e':'أسترا 19.2 شرقًا','42e':'ترك سات 42.0 شرقًا','52_5e':'ياه سات 52.5 شرقًا'}

def gen_pdf(slug, channels, updated):
    path = f'dl/sat_pro_frequencies_{slug}.pdf'
    doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=12*mm, leftMargin=12*mm, topMargin=14*mm, bottomMargin=14*mm,
                            title=f'ترددات {SAT_AR[slug]} - سات برو')
    st_h = ParagraphStyle('h', fontName='ArB', fontSize=16, textColor=GOLD, alignment=2)
    st_sub = ParagraphStyle('s', fontName='Ar', fontSize=10, textColor=colors.HexColor('#555555'), alignment=2)
    st_cat = ParagraphStyle('c', fontName='ArB', fontSize=13, textColor=DARK, alignment=2)
    story = [Paragraph(T('سات برو — جدول ترددات ' + SAT_AR[slug]), st_h),
             Paragraph(T(f'آخر تحديث: {updated} · المصدر: موقع سات برو · الخدمة مجانية'), st_sub),
             Spacer(1, 6*mm)]
    bycat = {}
    for c in channels:
        if c.get('typ') == 'radio': continue
        bycat.setdefault(c['cat'], []).append(c)
    hdr = [T('القناة'), 'English Name', T('التردد'), T('الاستقطاب'), T('الترميز'), T('الحالة')]
    for cat in CAT_ORDER:
        chs = bycat.get(cat)
        if not chs: continue
        story.append(Paragraph(T(cat), st_cat))
        story.append(Spacer(1, 2*mm))
        data = [hdr]
        for c in sorted(chs, key=lambda x: (x['f'], x['p'])):
            data.append([T(c['ar']), (c['en'] or '')[:28], str(c['f']), 'H' if c['p']=='H' else 'V',
                         str(c['sr'] or ''), T('مجانية') if c['free'] else T('مشفرة')])
        t = Table(data, colWidths=[52*mm, 44*mm, 22*mm, 20*mm, 20*mm, 20*mm], repeatRows=1)
        t.setStyle(TableStyle([
            ('FONTNAME', (0,0), (-1,0), 'ArB'), ('FONTNAME', (0,1), (0,-1), 'Ar'),
            ('FONTNAME', (1,1), (4,-1), 'Helvetica'), ('FONTNAME', (5,1), (5,-1), 'Ar'),
            ('FONTSIZE', (0,0), (-1,-1), 8.5), ('FONTSIZE', (0,0), (-1,0), 9.5),
            ('BACKGROUND', (0,0), (-1,0), DARK), ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.4, LINE),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f4f2ea')]),
            ('ALIGN', (2,0), (-1,-1), 'CENTER'),
            ('TOPPADDING', (0,0), (-1,-1), 3), ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(t)
        story.append(Spacer(1, 5*mm))
    doc.build(story)
    return path

import os
for slug in SAT_AR:
    d = json.load(open(f'data/sat_{slug}.json'))
    p = gen_pdf(slug, d['channels'], d['updated'])
    print(p, os.path.getsize(p))

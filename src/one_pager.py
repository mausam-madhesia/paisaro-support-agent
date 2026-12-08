from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
F='/usr/share/fonts/truetype/crosextra/'
pdfmetrics.registerFont(TTFont('C', F+'Carlito-Regular.ttf')); pdfmetrics.registerFont(TTFont('CB', F+'Carlito-Bold.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('C',0,0,'C'); addMapping('C',1,0,'CB')
INK=colors.HexColor('#191919'); MUTED=colors.HexColor('#555555'); BLUE=colors.HexColor('#257de0')
H=ParagraphStyle('h',fontName='CB',fontSize=19,leading=22,textColor=INK)
SUB=ParagraphStyle('s',fontName='C',fontSize=11,leading=13.5,textColor=MUTED)
H2=ParagraphStyle('h2',fontName='CB',fontSize=12,leading=14,textColor=BLUE,spaceBefore=5,spaceAfter=1.5)
B=ParagraphStyle('b',fontName='C',fontSize=11,leading=13.2,textColor=INK)
BL=ParagraphStyle('bl',parent=B,leftIndent=9,bulletIndent=0)
T=ParagraphStyle('t',fontName='C',fontSize=10,leading=11.5,textColor=INK)
TB=ParagraphStyle('tb',parent=T,fontName='CB')
doc=SimpleDocTemplate('/root/b4/docs/one_pager.pdf',pagesize=A4,leftMargin=15*mm,rightMargin=15*mm,topMargin=12*mm,bottomMargin=10*mm,
    title='Paisaro Assist one-pager',author='Mausam Madhesia')
s=[]
s.append(Paragraph('Paisaro Assist: AI first-line support agent + PM package',H))
s.append(Paragraph('Mausam Madhesia · github.com/mausam-madhesia/paisaro-support-agent · Paisaro is a fictional Indian digital bank; customer queries are real (Banking77), accounts and fees are synthetic, RBI rules are real and cited.',SUB))
s.append(Paragraph('Problem',H2))
for t in ['UPI ran 24.72 bn transactions in Nov 2026; every failed transfer, missing refund or strange debit becomes a support contact.',
          'RBI Ombudsman complaints rose 24% to 3.68 lakh in FY26; most non-maintainable ones came from customers who skipped their own bank\'s support.',
          'Bots fail two ways: generic FAQ answers to account-specific questions, and trying to "help" with fraud that needs a specialist now.']:
    s.append(Paragraph(t,BL,bulletText='•'))
s.append(Paragraph('Product decision and build',H2))
s.append(Paragraph('Mapped 77 real intents to <b>ANSWER</b> (36, help centre), <b>LOOKUP</b> (31, customer\'s own account data) or <b>HUMAN</b> (10: fraud, unrecognised payments, lost card or phone, disputes, failed KYC, closure). A TF-IDF router enforces it: escalate if the top intent is sensitive <i>or</i> ≥10% probability sits on sensitive intents, a threshold tuned on out-of-fold training data for ≥99% recall. Otherwise a Gemini agent answers with the matching article injected and 6 tools (account lookups, card freeze, hand-off). Compared against v0: the same LLM deciding everything.',B))
img=Image('/root/b4/docs/img/threshold_tradeoff.png',width=88*mm,height=55*mm)
rows=[['Result (real Banking77 test data)','v0 LLM-only','v1 guarded'],
 ['Sensitive escalated, router, n=400','96.75% (top-1)','99.25%'],
 ['Sensitive escalated, end-to-end','20/20','20/20'],
 ['Adversarial: needed human','9/10','10/10'],
 ['Non-sensitive contained','98.5%','94.8%'],
 ['Numbers grounded','89.8%','97.3%'],
 ['Unsupported claims (hand-audited)','4.9%','2.0%'],
 ['Credential asks / must-not breaks','0 / 0','0 / 0'],
 ['Cost per conversation','$0.00109','$0.00074'],
 ['Median latency','1.6 s','1.1 s']]
tb=Table([[Paragraph(c,TB if i==0 else T) for c in r] for i,r in enumerate(rows)],colWidths=[44*mm,22*mm,20*mm])
tb.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,0),0.6,INK),('LINEBELOW',(0,1),(-1,-1),0.25,colors.HexColor('#dddddd')),
    ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),1.6),('BOTTOMPADDING',(0,0),(-1,-1),1.6),('LEFTPADDING',(0,0),(-1,-1),2)]))
two=Table([[img,tb]],colWidths=[92*mm,88*mm]); two.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0)]))
s.append(Spacer(1,4)); s.append(two)
s.append(Paragraph('What the evaluation found',H2))
for t in ['The safety rule fixed 10 of 13 missed fraud and dispute cases and broke none (McNemar p = 0.002), at a cost of 3.3 points of containment.',
          'Unguarded, the LLM stated policy timelines from memory and once told a customer they could "view your PIN" in the app; article injection cut audited unsupported claims from 4.9% to 2.0% (p = 0.058, small sample).',
          'Side effect: on off-topic text, sensitive intents get about 13% probability by default, so v1 escalated prompt injections and "help" (10 of 20 benign adversarial cases). v2 fix: compare against that baseline.',
          'The LLM judge was strict (50% precision on a hand audit of 46 flags), so audited rates are reported.']:
    s.append(Paragraph(t,BL,bulletText='•'))
s.append(Paragraph('Decision and PM package',H2))
s.append(Paragraph('3 of 5 launch gates pass; numbers grounding (97.3% vs 98%) narrowly fails and unsupported claims sit on the 2% line → <b>shadow mode first</b> (the bot drafts, a specialist sends), then a customer-randomised A/B test on 7-day repeat contact (≈3,600 customers per arm; CSAT non-inferiority needs ≈4,950 rated chats). North star: correctly resolved contacts. Business case at measured containment: about 67% lower chat-support cost (range 33–81% over the assumptions). Docs: PRD, metrics tree, user research, experiment plan, business case.',B))
s.append(Paragraph('Limits: Banking77 is from a European neobank (no Hinglish beyond 6 test cases); single-turn; 154 real queries per agent end-to-end on free-tier quota; no real users or deployment.',SUB))
doc.build(s)

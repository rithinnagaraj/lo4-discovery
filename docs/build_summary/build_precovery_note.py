"""Builds docs/lo4_2015_precovery_candidate.pdf: a short note on the possible 2015 DECam precovery of 2026 LO4.
Reads figures from ../../lo4_reproduce/outputs (run ../../lo4_reproduce/run_offline.sh first)."""
import os, sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, CondPageBreak, Preformatted

HERE = Path(__file__).parent
KIT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / 'lo4_reproduce' / 'outputs'
OUTPDF = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / 'lo4_2015_precovery_candidate.pdf'
FD = os.environ.get('DEJAVU_DIR', '/usr/share/fonts/truetype/dejavu/')
for n, f in (('DV', 'DejaVuSans.ttf'), ('DVB', 'DejaVuSans-Bold.ttf'), ('DVI', 'DejaVuSans-Oblique.ttf'), ('DVBI', 'DejaVuSans-BoldOblique.ttf'), ('DVM', 'DejaVuSansMono.ttf')):
    pdfmetrics.registerFont(TTFont(n, FD + f))
registerFontFamily('DV', normal='DV', bold='DVB', italic='DVI', boldItalic='DVBI')
BLUE = colors.HexColor('#2a6fd6'); GRAY = colors.HexColor('#666666'); RULE = colors.HexColor('#cfd3d8'); LIGHT = colors.HexColor('#e6e8eb')
body = ParagraphStyle('body', fontName='DV', fontSize=8.9, leading=12, spaceAfter=4.5)
title = ParagraphStyle('title', fontName='DVB', fontSize=15.5, leading=19, spaceAfter=4)
auth = ParagraphStyle('auth', fontName='DV', fontSize=8.8, leading=11.5, textColor=colors.HexColor('#333333'), spaceAfter=2)
sub = ParagraphStyle('sub', fontName='DV', fontSize=8.2, leading=10.6, textColor=GRAY, spaceAfter=8)
h1 = ParagraphStyle('h1', fontName='DVB', fontSize=11.2, leading=14, textColor=BLUE, spaceBefore=8, spaceAfter=5)
bul = ParagraphStyle('bul', parent=body, leftIndent=10, spaceAfter=3.5)
cap = ParagraphStyle('cap', fontName='DV', fontSize=7.5, leading=9.6, textColor=GRAY, spaceBefore=3, spaceAfter=9)
cell = ParagraphStyle('cell', fontName='DV', fontSize=7.9, leading=10)
cellb = ParagraphStyle('cellb', parent=cell, fontName='DVB')
box = ParagraphStyle('box', parent=body, backColor=colors.HexColor('#fff4ec'), borderColor=colors.HexColor('#c2410c'), borderWidth=0.6, borderPadding=6, spaceBefore=4, spaceAfter=10)
mono = ParagraphStyle('mono', fontName='DVM', fontSize=6.3, leading=8.2, textColor=colors.HexColor('#333333'))
W = A4[0] - 2 * 52
S = []
def P(t, st=body): S.append(Paragraph(t, st))
def H(t): S.append(CondPageBreak(60)); S.append(Paragraph(t, h1))
def B(items):
    for lead, txt in items: S.append(Paragraph((f'<b>{lead}</b> ' if lead else '') + txt, bul, bulletText='•'))
def T(rows, widths, head=True):
    data = [[Paragraph(str(c), cellb if (head and i == 0) else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * W for w in widths], repeatRows=1 if head else 0)
    st = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
          ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3), ('LINEBELOW', (0, 1), (-1, -1), 0.4, LIGHT)]
    if head: st += [('LINEBELOW', (0, 0), (-1, 0), 0.8, RULE)]
    t.setStyle(TableStyle(st)); S.append(t); S.append(Spacer(1, 6))
def F(path, caption, frac=0.94):
    from PIL import Image as PI
    w, h = PI.open(path).size; ww = W * frac
    S.append(KeepTogether([Image(str(path), width=ww, height=ww * h / w), Paragraph(caption, cap)]))

P('An independent detection of 2026 LO4 in DECam imaging from 2015 September 3', title)
P('Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra', auth)
P('Note, 2 December 2026 · Analysis carried out with an AI research agent (Claude, Anthropic) and checked by the authors · '
  'Code and data: https://github.com/Lossfunk/lo4-discovery (folder lo4_reproduce/) · Discovery of 2026 LO4: Sheppard et al. 2026, arXiv:2612.00135', sub)
P('<b>Others reported this precovery first.</b> On 28 November 2026, Hirosh posted this detection to the Minor Planet Mailing List, found in the NOIRLab Source Catalog DR2, '
  'together with four frames from 2015 May 18; a fit to the May frames alone predicts the September position to 0.8″. Gioele measured these and three frames from '
  '2022 May 23 and 27 against Gaia DR3, and fitted all 8 positions with the 30 MPC observations (rms 0.08″): ' + 'https://groups.io/g/mpml/topic/2026_lo4_candidate_2015/122484050' + '. The precovery and its report '
  'to the MPC are theirs. We found the September 3 detection independently on 2 December, with our own search, and saw the thread afterwards. Our position agrees with '
  'Gioele’s to 0.02″ when tied to Legacy Survey DR10 (0.16″ on the archive WCS). This note records our search and tests as an independent check.', box)
P('<b>In brief.</b> In an archival DECam i-band exposure taken 11 years before 2026 LO4 was discovered, a faint trailed source lies on the line '
  'of possible positions predicted by the current orbit. It is 0.37″ from the line and 54″ (1.1σ) along it. Its trail length and direction match LO4’s '
  'predicted motion, and nothing that bright appears there in deep Legacy Survey images. No known asteroid is nearby. On our evidence alone we rated it '
  'about 90% likely; the measurements above confirm it.')

H('1. The exposure and the measurement')
T([['Item', 'Value'],
   ['Archive file', 'c4d_150903_234938_ooi_i_v1 (NSF NOIRLab Astro Data Archive, instcal), proposal 2015B-0314, CCD N20'],
   ['Observatory', 'CTIO Blanco 4 m, DECam (MPC code W84)'],
   ['Time', 'DATE-OBS 2015-09-03 23:47:42.70 UTC, exposure 60 s; mid-exposure <b>2015-09-03 23:48:12.70 UTC</b>'],
   ['Conditions', 'i band, airmass 2.12, seeing ≈ 1.9–2.2″ (empirical PSF from 13 stars), evening twilight'],
   ['Position', '<b>RA 205.274028°, Dec −9.692432°</b> (13ʰ41ᵐ05.77ˢ, −09°41′32.8″), ±0.25″ per axis. Trailed-PSF fit on the archive WCS. '
                'Three Legacy Survey DR10 sources nearby agree with that WCS to ≈ 0.15″; not yet re-reduced against Gaia DR3'],
   ['Brightness', 'i = 20.65 ± 0.15 (trailed-model fit, archive zero point MAGZERO = 29.423); signal-to-noise ≈ 11'],
   ['Trail', 'Best fit 2.47″ long (1σ range about 2.1–2.8″) at position angle ≈ 49° ± 10° east of north']], [0.18, 0.82])

H('2. What the orbit predicts for this exposure')
P('We drew 400 orbits from the covariance of JPL solution 1 (30 observations, 7 June – 27 September 2026) and integrated them with the Sun, '
  'eight planets and the Moon (REBOUND IAS15, DE421), with light-time and the observer at Cerro Tololo.')
T([['Quantity', 'Prediction', 'Candidate'],
   ['Nominal position', 'RA 205.268739°, Dec −9.678221° (JPL Horizons, 807: 205.268542°, −9.677778°; 1.7″ apart along the line, 0.1″ across)', '—'],
   ['Uncertainty region', 'A straight line: 1σ 48.6″ along it, 0.22″ across (3σ: 146″ × 0.66″; Horizons 144″ × 0.63″)', '54.4″ along (−1.12σ), 0.37″ across'],
   ['Motion during the exposure', '2.46″ per minute at PA 49°, so a 2.46″ trail', '2.47″ at the predicted angle'],
   ['Brightness', 'V = 20.75 (H = 18.98, G = 0.15; phase angle 102°, r = 0.743 au, Δ = 0.543 au, elongation 46°); i ≈ 20.3–20.5 for typical asteroid colours', 'i = 20.65']],
  [0.2, 0.54, 0.26])
F(KIT / 'fig_2015_search_line.png', '<b>Figure 1.</b> The CCD N20 cutout. Blue: where LO4 would be under each of 400 orbits consistent with the 2026 data. Only two sources lie '
  'within 3″ of the line: a round i = 19.5 star that is in DR10 (grey) and the candidate (orange).', frac=0.66)
F(KIT / 'fig_precovery_candidate.png', '<b>Figure 2.</b> The candidate (10″ box), the best-fitting model (the frame’s own star shape smeared by LO4’s predicted motion), '
  'the residual, and a fake LO4 planted at the same brightness elsewhere on the CCD. Lightly smoothed.')

H('3. Tests')
T([['Test', 'Result'],
   ['Chance alignment', 'Unrelated sources (i = 19–21.7) expected within ±0.4″ of the line over its full 3σ length: 0.19'],
   ['Trailed or point-like', 'A trail at LO4’s predicted length and angle fits better than a point source by Δχ² = 18.9, and better than the perpendicular trail by 40.2. '
    'At a fixed threshold (Δχ² ≥ 15 and ≥ 30), 49% of 150 planted fakes pass, against 1 of 62 real field sources of similar signal-to-noise'],
   ['Static counterpart', 'Legacy Survey DR10: nearest source is a galaxy (REX) of i = 23.67 at 0.93″, 16× fainter. Control: the 19.5-mag star on the line matches a DR10 '
    'point source (i = 19.60) at 0.17″'],
   ['Known asteroid', 'IMCCE SkyBoT at this epoch: nearest known object 68″ away; the field’s main-belt asteroids move about 0.9″/min in a different direction'],
   ['Detectability', 'Fakes planted along the line: 85–92% recovered at i = 20.0–21.0, 11% at i = 21.5'],
   ['Companion exposures', '2015-09-04 00:00:50 UTC (12.6 min later): both the predicted moving and static positions fall 3.5–4′ beyond the camera’s edge (prediction written '
    'down before the frame was opened). 2015-09-02 00:02:36 UTC: the matching position falls 7″ off its CCD. Neither can test the candidate'],
   ['Other archives', 'ZTF, 12 nights 2023–2025, stacked along the predicted motion: no detection, at depths just reaching the predicted brightness. '
    'DECam 2022: our cutout step reported LO4 off all working detectors. That was wrong: Gioele measured it on 2022 May 23 and 27. Our archive search also missed '
    'the 2015 May 18 frames that contain it']], [0.2, 0.8])

H('4. What it means')
B([('Arc.', 'With the mailing-list positions, the observed arc grows from 4 months to 11.4 years (2015 May 18 to 2026 Sep 27).'),
   ('Orbit.', 'A linear update moves the orbital elements by at most 1.3σ and shrinks future 3σ position errors about threefold (for example 3.4″ to 0.9″ on 15 December 2026).'),
   ('Brightness.', 'Our trailed-model magnitude suggests H is 0.2–0.4 mag fainter than 19.0, which would also explain the ZTF non-detections. The mailing-list magnitudes (i ≈ 21.1–21.2 on September 3) point the same way.')])

H('5. Confirmation')
B([('Done by others.', 'The four 2015 May 18 frames give a second night that predicts the September position to 0.8″, and Gioele’s 8-position fit has rms 0.08″. '
    'Our pre-registered test (P2: a refit after recovery places LO4 within 25″ of this source) is in effect already settled.'),
   ('Our search, independently.', 'This note documents an independent route to the same detection: an image search from our own ephemeris, a trailed-PSF fit, a deep-catalogue check and fake-asteroid tests.')])

H('6. Caveats')
B([('One frame.', 'A single position cannot show motion directly; the trail fit is the only motion evidence.'),
   ('Tests chosen after seeing the source.', 'The trail thresholds were set after the candidate was found. Calibrating them on fakes and field sources limits this bias but does not remove it.'),
   ('Astrometry.', 'Archive WCS only; to be re-reduced against Gaia DR3 before any report.'),
   ('Reproducibility.', 'All of the above reruns from the repository in about 30 seconds (lo4_reproduce/run_offline.sh).'),
   ('Our search was incomplete.', 'It missed the 2015 May 18 frames and wrongly reported LO4 off the detectors in 2022.')])

H('Appendix. Our measurement as an ADES record (not submitted; the MPC report belongs to the mailing-list authors)')
ades = [l for l in open(KIT / 'lo4_2015-09-03_DRAFT_ades.psv').read().splitlines() if l.startswith('      |')][0]
f = [x.strip() for x in ades.split('|')]
T([['Field', 'Value'], ['provID', f[1]], ['mode / stn', f'{f[3]} / {f[4]}'], ['obsTime', f[5]], ['ra, dec (deg)', f'{f[6]}, {f[7]}'],
   ['rmsRA, rmsDec (″)', f'{f[8]}, {f[9]}'], ['astCat', 'not set'], ['mag, rmsMag, band', f'{f[11]}, {f[12]}, {f[13]}'], ['notes', 's (streaked image)']], [0.3, 0.7])
P('The full draft record is lo4_reproduce/outputs/lo4_2015-09-03_DRAFT_ades.psv. astCat is left unset until the position is re-reduced against Gaia DR3.', cap)
P('Data: NSF NOIRLab Astro Data Archive (DECam); Legacy Surveys DR10; ZTF via NASA/IPAC IRSA; JPL SBDB and Horizons; IMCCE SkyBoT.', cap)

def deco(canvas, doc):
    canvas.saveState(); canvas.setFont('DV', 7.5); canvas.setFillColor(GRAY); canvas.drawCentredString(A4[0] / 2, 26, str(doc.page)); canvas.restoreState()
doc = BaseDocTemplate(str(OUTPDF), pagesize=A4, leftMargin=52, rightMargin=52, topMargin=48, bottomMargin=46,
                      title='An independent detection of 2026 LO4 in DECam imaging from 2015 September 3', author='Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra')
doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(52, 46, W, A4[1] - 94, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=deco)])
doc.build(S); print('wrote', OUTPDF)

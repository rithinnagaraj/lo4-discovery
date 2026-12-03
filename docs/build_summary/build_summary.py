"""Builds executive_summary_LO4_2026-12-02.pdf in the format of the 25 Nov 2026 summary (ReportLab, A4, DejaVu Sans)."""
import csv, sys
from pathlib import Path
from reportlab.lib.pagesizes import A4

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, CondPageBreak)

HERE = Path(__file__).parent
KIT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / 'lo4_reproduce' / 'outputs'
OUTPDF = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / 'executive_summary_LO4_2026-12-02.pdf'
import os
FD = os.environ.get('DEJAVU_DIR', '/usr/share/fonts/truetype/dejavu/')
for n, f in (('DV', 'DejaVuSans.ttf'), ('DVB', 'DejaVuSans-Bold.ttf'), ('DVI', 'DejaVuSans-Oblique.ttf'), ('DVBI', 'DejaVuSans-BoldOblique.ttf'), ('DVM', 'DejaVuSansMono.ttf')):
    pdfmetrics.registerFont(TTFont(n, FD + f))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('DV', normal='DV', bold='DVB', italic='DVI', boldItalic='DVBI')

BLUE = colors.HexColor('#2a6fd6'); GRAY = colors.HexColor('#666666'); RULE = colors.HexColor('#cfd3d8'); LIGHT = colors.HexColor('#e6e8eb')
body = ParagraphStyle('body', fontName='DV', fontSize=8.8, leading=11.9, spaceAfter=4.5)
title = ParagraphStyle('title', fontName='DVB', fontSize=16, leading=19.5, spaceAfter=4)
sub = ParagraphStyle('sub', fontName='DV', fontSize=8.2, leading=10.6, textColor=GRAY, spaceAfter=8)
h1 = ParagraphStyle('h1', fontName='DVB', fontSize=11.5, leading=14, textColor=BLUE, spaceBefore=9, spaceAfter=5)
bul = ParagraphStyle('bul', parent=body, leftIndent=10, bulletIndent=0, spaceAfter=3.5)
cap = ParagraphStyle('cap', fontName='DV', fontSize=7.5, leading=9.6, textColor=GRAY, spaceBefore=3, spaceAfter=9)
cell = ParagraphStyle('cell', fontName='DV', fontSize=7.8, leading=9.9)
cellb = ParagraphStyle('cellb', parent=cell, fontName='DVB')
refs = ParagraphStyle('refs', fontName='DV', fontSize=7.4, leading=9.6, textColor=colors.HexColor('#333333'))

W = A4[0] - 2 * 52
S = []
def P(t, st=body): S.append(Paragraph(t, st))
def H(t): S.append(CondPageBreak(60)); S.append(Paragraph(t, h1))
def B(items):
    for lead, txt in items:
        S.append(Paragraph((f'<b>{lead}</b> ' if lead else '') + txt, bul, bulletText='•'))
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

# ------------------------------------------------------------------ title
P("2026 LO4: the first known Venus co-orbital asteroid with its aphelion inside Earth's perihelion (an Atira)", title)
P('Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra (analysis with Claude, Anthropic, as an AI research agent)', ParagraphStyle('auth', parent=sub, textColor=colors.HexColor('#333333'), fontSize=8.8, spaceAfter=2))
P('Executive summary · orbital dynamics from public JPL and MPC orbits, plus a search of archival images · first issued 21 Nov 2026, '
  'rewritten 2 Dec 2026 · Precovery, predictions and figures 4–6: lo4_reproduce/ (code and data) · Dynamics: coorb/ (public since 27 Nov 2026) · '
  'Claim map: lo4_claim_graph.html · Updated 3 Dec 2026: the co-orbital result is confirmed but not novel (Sheppard et al. 2026, accepted by ApJ)', sub)
note = ParagraphStyle('note', parent=body, backColor=colors.HexColor('#fff4ec'), borderColor=colors.HexColor('#c2410c'), borderWidth=0.6, borderPadding=6, spaceBefore=4, spaceAfter=10)
P("<b>Update, 3 December 2026: confirmed, not novel.</b> The discovery team's paper, Sheppard et al., <i>Discovery of an Atira Class Venus Co-orbital Asteroid: 2026 LO4</i> "
  "(arXiv:2612.00135, posted 30 November), has been accepted by The Astrophysical Journal. It reports the same headline result: a Venus co-orbital with e = 0.19, an Atira that crosses neither Earth's nor Mercury's orbit, "
  "in a horseshoe–quasi-satellite-type orbit with a libration cycle of about 350 years. When we contacted them, the authors told us they recognised the co-orbital state within days of discovering LO4 in June "
  "and submitted the paper months ago. We therefore count C1 and C3 as confirmed but not novel. Our analysis, public on GitHub on 27 November (commit 352f64e; see PROVENANCE.md), reached them independently. "
  "Their dynamics (1,000 clones, ±10 Myr) agree with ours where they overlap: the current horseshoe–quasi-satellite state began about 4 kyr ago and lasts about 17 kyr more "
  "(our C6: 18 ± 1 kyr), with a brief circulating interval 4–7 kyr ago (ours: 3.5–6.5 kyr for the nominal orbit). Their “more than 250 kyr” counts time with the semimajor axis "
  "inside the co-orbital band 0.707–0.739 au, a broader definition than our libration-based episodes, so the two are consistent. They also find the argument of perihelion librating "
  "about 180° from −200 to +100 kyr (a Kozai–Lidov signature), which bears on our untested secular question. Their paper uses a 4-month arc and does not mention any precovery. "
  "What this document adds: an independent detection of the 2015 precovery (Section 3), dated predictions (Section 4), a hint that H is 0.2–0.4 mag fainter than 19.0 (C4), "
  "the chaos comparison with other Venus co-orbitals (C8) and the claim audit (Section 8). Also learned on 2 December: the 2015 precovery (Section 3) had been reported on the "
  "Minor Planet Mailing List on 28 November by Hirosh and measured, with two more nights, by Gioele. The credit for it is theirs; our detection is an independent confirmation.", note)

H('1. Summary')
P("2026 LO4 is an asteroid roughly half a kilometre across, discovered with the Dark Energy Camera (DECam) in Chile on 7 June 2026 and published "
  "by the Minor Planet Center on 21 October 2026 (MPEC 2026-U62). Its orbit lies entirely inside Earth's: its farthest point from the Sun "
  "(aphelion, Q = 0.862 au) is well inside Earth's closest point (perihelion, 0.983 au), which makes it an <b>Atira</b>. Its average distance "
  "from the Sun is within 0.002 au of Venus's. Integrating its orbit with the planets, together with its uncertainty, shows that "
  "<b>2026 LO4 is currently a co-orbital of Venus</b>: it shares Venus's orbital period and drifts back and forth relative to Venus instead of "
  "lapping it. All 100 orbits drawn from JPL's uncertainty do this over ±3 kyr. So do orbits from a 30× inflated uncertainty, the MPC's "
  "separate fit, a second integrator and a semi-analytic model of the 1:1 resonance. The pattern is a compound horseshoe–quasi-satellite orbit, "
  "the type known for 3753 Cruithne (Earth) and 2001 CK32 (Venus).")
P("That makes LO4 <b>the first known Venus co-orbital that is an Atira</b>. All 21 previously reported Venus co-orbitals reach Earth's orbit "
  "(Q ≥ 0.988 au). LO4's eccentricity, 0.19, is about half the previous minimum (0.362). It is the first observed member of the "
  "low-eccentricity population that Carruba et al. (2025) predicted exists but is hidden by observing bias, because such objects never stray "
  "far from the Sun in the sky. At H ≈ 19.0 (D ≈ 0.4–0.9 km) it is about as bright as the brightest known Venus co-orbital. Integrations over "
  "±1 Myr show the current co-orbital episode began 3–25 kyr ago and ends 18 ± 1 kyr from now, and no clone reaches Earth's orbit within "
  "200 kyr. During the episode the orbit shows no detectable chaos (MEGNO ⟨Y⟩ ≈ 2), unlike the five Earth-approaching Venus co-orbitals we "
  "tested (⟨Y⟩ = 37–151, Lyapunov times 66–302 yr).")
P('<b>New in this version.</b>')
B([('An audit of the argument.', "Every claim was mapped to the results and assumptions it rests on (a claim graph, Section 8). The audit narrowed "
    "two statements: C8 had compared LO4 with all 21 known Venus co-orbitals but measured only 5, and implication I2 cannot separate Earth "
    "encounters from high eccentricity. It also corrected the recovery window: LO4 is in the <b>morning</b> twilight sky, from mid-December 2026 "
    "to mid-April 2027, not in the evening sky."),
   ('A search of archival images (precovery).', "ZTF data from 12 nights were inconclusive. Our DECam search (1,898 nights) found LO4 "
    "<b>in a DECam image of 3 September 2015</b>: a faint source, trailed exactly as LO4 should be, on the orbit's predicted line (Section 3). "
    "Others had reported it first: Hirosh and Gioele, on the Minor Planet Mailing List on 28 November, with frames from 2015 May 18 and 2022 May 23 and 27 "
    "as well. Our detection is an independent confirmation, and our position agrees with Gioele's to 0.02″."),
   ('Dated predictions.', 'Six predictions registered on 2 December 2026, each with a failure condition (Section 4). They include where to '
    'recover LO4.')])
P("<b>Bottom line.</b> Everything rests on one orbit fitted to 30 observations over 112 days. Recovery between January and April 2027 is the "
  "decisive test. The archival positions found by others (2015 and 2022) already extend the arc to 11.4 years.")
P('<b>Terms used.</b>')
T([['Term', 'Meaning here'],
   ['Co-orbital', 'Shares a planet’s orbital period (1:1 resonance); the angle φ between asteroid and planet oscillates instead of circulating through 360°'],
   ['Horseshoe, quasi-satellite', 'Co-orbital patterns: a horseshoe swings back and forth on the far side of the planet; a quasi-satellite stays near the planet. A compound orbit alternates between them'],
   ['Atira', 'An asteroid whose whole orbit lies inside Earth’s (aphelion below 0.983 au)'],
   ['Clone', 'One of many orbits drawn at random from the orbit’s uncertainty (JPL covariance); a clone ensemble shows what the data allow'],
   ['3σ', 'Three standard deviations: the region that should contain the truth about 99.7% of the time'],
   ['MEGNO ⟨Y⟩', 'A chaos indicator: about 2 for regular orbits, growing for chaotic ones'],
   ['Precovery', 'A detection in images taken before the discovery'],
   ['Recovery', 'Finding the object again at its next observable window, which extends the arc and tests the orbit']], [0.2, 0.8])

F(HERE / 'f_orbit.png', '<b>Figure 1.</b> Resonant angle φ = λ − λ<sub>Venus</sub> (top) and semimajor axis (bottom) of 100 JPL-covariance clones over ±3 kyr '
  '(MERCURIUS, dt = 0.005 yr, Sun + 8 planets). Black: nominal orbit. The angle reverses on both sides of Venus (φ = 0) and passes around '
  'φ = ±180°: a compound horseshoe–quasi-satellite orbit.', frac=0.74)
H('2. Specific claims')
T([['#', 'Claim', 'Key evidence', 'Confidence'],
   ['C1', 'Currently a co-orbital of Venus in a compound horseshoe–quasi-satellite (H-QS) orbit',
    'a librates about a<sub>Venus</sub> (0.7210–0.7257 au) in 100/100 clones over ±3 kyr. Semi-analytic averaged disturbing function: QS well at σ ≈ −1°, barrier at +21°; the trajectory turns beside it (+19°/+25°) and passes through φ = 180° (Fig. 3). Turning points lie within ±4° of the barrier, so the H-QS label is marginal',
    'High (co-orbital; agrees with Sheppard et al. 2026); moderate (H-QS label)'],
   ['C2', 'Robust to orbit uncertainty and method',
    '100/100 clones at 1×, 10× and 30× the covariance; MPC orbit; Venus-plane frame (Δφ ≤ 0.7°); IAS15 vs MERCURIUS (Δφ ≤ 0.014°); dt 0.002 vs 0.005 yr. This covers random orbit error, not a wrong orbit (see C9 and P1)',
    'High (one-opposition arc)'],
   ['C3', 'First known Venus co-orbital that is an Atira',
    'Q = 0.862 au. All 21 previously reported have Q ≥ 0.988 au (Carruba et al. 2025, 2026; JPL orbits of the 20 we retrieved); only 2020 SB has e < 0.38 (Fig. 7)',
    'High; first reported by Sheppard et al. (2026)'],
   ['C4', 'About as bright as the brightest known Venus co-orbital',
    'H = 18.98 ± 0.29 (JPL) / 19.04 (MPC) from high-phase-angle data; 2001 CK32 has H = 19.23. New: the 2015 detection (i = 20.65 against 20.3–20.5 predicted) and the ZTF non-detections both suggest LO4 is 0.2–0.4 mag fainter',
    'Moderate; probably slightly fainter'],
   ['C5', 'Stays inside Earth’s orbit for ≥ 200 kyr',
    'Over ±50 kyr (48 clones) max Q = 0.954 au. Over ±1 Myr the first clone with Q > 0.983 au appears at +200 kyr (−252 kyr backwards); 0/32 before that (< 9% at 95% confidence); 14/32 forward clones never cross in 1 Myr',
    'High to 50 kyr; moderate beyond'],
   ['C6', 'The current episode began 3–25 kyr ago and ends 18 ± 1 kyr from now',
    'Backward co-orbital fraction ≤ 0.19 from −180 to −25 kyr; onset between −25 and −2.75 kyr; exit at 18 ± 1 kyr in 48/48 clones of the ±50 kyr run',
    'Moderate–high; agrees with Sheppard et al. (≈ −4 to +17 kyr)'],
   ['C7', 'Co-orbital for about half of the next Myr, in episodes at eccentricity minima',
    'Duty cycle 58% (future) / 32% (past), ±~10% from 32 clones; the asymmetry is unexplained. Clones exit as e rises to ≈ 0.3 and return at +85–105 kyr as e falls to ≈ 0.17: one coherent cycle (Fig. 9), unchanged with Yarkovsky drift',
    'Moderate (one cycle; chaotic beyond ~20 kyr)'],
   ['C8', '<b>Narrowed:</b> within the current episode the orbit is regular, unlike the five Earth-approaching Venus co-orbitals tested',
    'MEGNO ⟨Y⟩ = 2.00–2.16 at 10 kyr for the nominal and 7 clones; nominal ≈ 2.0 to +24 kyr, then 2.6 (+30 kyr) and 6.1 (−30 kyr). Comparators at 10 kyr: 2001 CK32 47, Zoozve 151, 2020 SB 41, 2020 CL1 98, 2024 AF6 37. Previously worded “unlike every other known”; 16 of the 21 were not computed',
    'High for LO4 (≤ 24 kyr); comparison covers 5 of 21'],
   ['C9', '<b>New:</b> LO4 is in a DECam image of 3 Sep 2015 (found independently; reported first on the Minor Planet Mailing List, 28 Nov)',
    'A trailed source 0.37″ from the predicted line and 1.1σ along it, with the predicted trail; absent from deep catalogues. Our position agrees with Gioele’s Gaia DR3 measurement to 0.02″; his fit of 8 archival positions (2015 and 2022) with the 30 MPC observations has rms 0.08″ (Section 3)',
    'High (confirmed by others’ measurements)']],
  [0.05, 0.24, 0.53, 0.18])
F(HERE / 'f_phase.png', '<b>Figure 2.</b> Left: nominal phase portrait over 700 yr. The angle reverses at φ ≈ +19° and +25°, on both sides of the Venus-side barrier, '
  'and sweeps through φ = ±180°. Right: 8-yr minimum distances to Venus and Earth over 800 yr. The closest Venus approach is 0.034 au (about 5 Venus Hill radii); '
  'Earth never comes within 0.25 au.')
F(HERE / 'f_semi.png', '<b>Figure 3.</b> Semi-analytic check (numerically averaged 1:1 disturbing function, as in Gallardo 2020 and Pan &amp; Gallardo 2025). Left: R(σ) '
  'has tadpole wells at ±62°, a quasi-satellite well at −1° and a barrier at +21°. Right: energy levels H(a,σ); the trajectory (blue) follows its energy level '
  '(orange) over the −18° peak and turns back at the +21° barrier, the compound horseshoe–quasi-satellite topology of Namouni (1999).')

H('3. Precovery: a search of archival images')
P("A precovery is a detection in images taken before an object's discovery. Finding LO4 years earlier, exactly where its 2026 orbit says it "
  "should have been, tests that orbit, which every claim above depends on. It also stretches the observed arc from 112 days to years.")
B([('Where to look.', "We drew 400 orbits from JPL's covariance and integrated them with the planets (REBOUND IAS15, DE421) to each "
    "candidate night, from the observatory's position (parallax shifts LO4 by about 20″ here). In 2015 the possible positions form a straight "
    "line about 4′ long and under 0.7″ wide (1σ along the line: 48.6″). Our predictions match JPL Horizons to about 0.1″ for 2026–27; for 2015 they differ by 1.7″ along the line (0.04σ) and 0.1″ across it."),
   ('ZTF (Palomar), 2018–2025.', "12 nights had LO4 in the field. Stacking each night along LO4's motion reaches r ≈ 20.35 (5σ) against a "
    "predicted r ≈ 20.2, and the 3σ ellipses are empty. That is inconclusive: a miss cannot tell a wrong orbit from an asteroid slightly "
    "fainter than predicted."),
   ('DECam (Cerro Tololo), 2012–2026.', "The NOIRLab archive was queried night by night (1,898 nights; 13 queries failed and are listed for "
    "a retry). It returned nine exposures: six from May 2022 and three from 2–4 September 2015. Our cutout step reported LO4 off every detector in "
    "the 2022 frames. That was wrong: Gioele measured LO4 on 2022 May 23 (g, r) and 27 (g), so the step has a bug we have not traced. Our search also "
    "missed four frames from 2015 May 18 that contain LO4, probably because the archive query returns a limited number of files per position.")])
P("On 3 September 2015 (60 s, i band) the entire uncertainty line lies on one detector (Fig. 4). Two sources lie within 3″ of it: a round "
  "19.5-mag source, which is a catalogued star, and a faint source 0.37″ from the line and 54″ (1.1σ) along it. Table 1 lists the tests "
  "applied to the faint source.")
T([['Test', 'Expected if it is LO4', 'Result'],
   ['Position', 'Within ~0.5″ of the line', '0.37″ across, 1.1σ along. Unrelated sources expected this close to the line by chance: 0.19'],
   ['Trail', '2.46″ long at the predicted angle (60 s at 2.46″/min)', 'Free fit: 2.47″ at the predicted angle (±10°). Fits Δχ² = 19 better than a point source and 40 better than a perpendicular trail. 49% of planted fake LO4s and 1 of 62 real field sources pass at this level'],
   ['Static counterpart', 'None at i ≈ 20.7', 'Legacy Survey DR10 shows only a galaxy of i = 23.7 at 0.9″ (16× fainter). Control: the 19.5-mag source matches a DR10 star (i = 19.60) at 0.17″'],
   ['Known asteroid', 'None', 'IMCCE SkyBoT: nearest known object 68″ away; local main-belt asteroids move ~0.9″/min in another direction'],
   ['Brightness', 'i ≈ 20.3–20.5 (V = 20.75, typical asteroid colours)', 'i = 20.65 ± 0.15 from the trailed-model fit (simple apertures give 21.0–21.3 because they miss trail light)'],
   ['Sensitivity', 'A real LO4 is detected', 'Fakes at i = 20–21 planted along the line: 85–92% recovered; at i = 21.5: 11%'],
   ['Second frame, 12.6 min later', 'The source has moved 31″ along LO4’s path', 'Void. Both positions fell 3.5–4′ beyond the camera’s edge (prediction written down before the frame was opened)'],
   ['Frame of 2 Sep 2015', 'LO4 at the matching position', 'Not testable: that position falls 7″ off the detector edge']],
  [0.17, 0.27, 0.56])
P("<b>Assessment.</b> Within our model, the chance that an unrelated object matches the position, trail and brightness is well under 1%; on our own "
  "evidence we put it at about 90%. Others have since settled it. On 28 November, Hirosh reported this detection on the Minor Planet Mailing List from the "
  "NOIRLab Source Catalog DR2, with four frames from 2015 May 18; a fit to the May frames alone predicts the September position to 0.8″. Gioele then measured "
  "these and three 2022 frames against Gaia DR3 and fitted all 8 positions with the 30 MPC observations (rms 0.08″; "
  "https://groups.io/g/mpml/topic/2026_lo4_candidate_2015/122484050). We found the thread only after our own detection. Our September 3 position agrees with Gioele's to 0.02″ "
  "when tied to Legacy Survey DR10 (0.16″ on the archive WCS). The precovery, and its report to the MPC, are theirs.")
P("<b>What it means.</b> The arc grows from 112 days to 11.4 years (2015 May 18 to 2026 Sep 27). Future 3σ errors shrink about 3× (for example 3.4″ to 0.9″ in mid-December 2026), "
  "and the orbital elements move by at most 1.3σ, as a true detection should. LO4 would also be 0.2–0.4 mag fainter than JPL's H, which would "
  "explain the ZTF non-detections (C4).")
F(KIT / 'fig_2015_search_line.png', '<b>Figure 4.</b> DECam, 3 Sep 2015 23:48 UTC, i band, 60 s (NOIRLab archive, proposal 2015B-0314, CCD N20). Blue: where LO4 would be '
  'under each of 400 orbits consistent with the 2026 data. Only two sources lie on the line: a catalogued star (grey) and the candidate (orange).', frac=0.72)
F(KIT / 'fig_precovery_candidate.png', '<b>Figure 5.</b> The candidate, the best-fitting model (the frame’s own star shape smeared by LO4’s predicted motion), the '
  'residual, and a fake LO4 planted at the same brightness elsewhere in the frame. 10″ boxes, lightly smoothed.')

H('4. Testable predictions (registered 2 December 2026)')
P('Each prediction names a measurable quantity and a failure condition (lo4_preregistered_predictions.csv). P1 can be scored within months; P2, about the 2015 detection, has in effect been settled by the mailing-list measurements (Section 3).')
pre = list(csv.DictReader(open(KIT / 'lo4_preregistered_predictions.csv')))
def pretty(t):
    for a, b in (('3-sigma', '3σ'), ('+-', '±'), ('phi =', 'φ ='), (' deg', '°'), ('Dec 2026 - Apr 2027', 'Dec 2026 – Apr 2027'), ('2036-2043', '2036–2043'),
                 ('0.04-0.09', '0.04–0.09'), ('0.2-0.4', '0.2–0.4'), ('20.3-20.5', '20.3–20.5'), ('3-5 arcsec', '3–5″'), ('25 arcsec', '25″'), ('0.7210-0.7257', '0.7210–0.7257'),
                 ('+17 to +25°', '+17° to +25°'), ('0.15-0.30', '0.15–0.30'), ('19-22', '19–22'), ('Venus Hill', 'Venus’s Hill'), ('> 40°', '> 40°'), ('-9.69241', '−9.69241'), ('~', '~')):
        t = t.replace(a, b)
    return t
T([['#', 'Prediction', 'Fails if']] + [[p['id'], pretty(f"<b>{p['prediction']}.</b> {p['statement']}"), pretty(p['fails_if'])] for p in pre], [0.05, 0.62, 0.33])
P("<b>Where to recover it.</b> LO4 is west of the Sun (morning twilight) throughout the window. The first version of this summary called it an evening "
  "window ending in March; it is a morning window that stays above 40° elongation until about mid-April 2027. Chile is best: LO4 stands about "
  "23–35° high when the Sun is 12° below the horizon. The 3σ position error stays at 2.6–4.1″, smaller than any camera's field, so recovery "
  "depends on depth in twilight (V ≈ 20.6–21.0), not on knowing where to point. The next window is March–June 2028, with errors of 13–43″ "
  "unless recovery succeeds first.")
rows = list(csv.DictReader(open(KIT / 'lo4_recovery_ephemeris_2026-12_2027-05.csv')))
keep = ('2026-12-20', '2027-01-19', '2027-02-18', '2027-03-20', '2027-04-19')
T([['Date (0h UTC)', 'RA (J2000)', 'Dec', 'V', 'Elongation', '3σ error', 'Altitude at CTIO*']] +
  [[r['date_utc'][:10], r['ra_hms'][:10], r['dec_dms'], r['V'], f"{float(r['elong_deg']):.0f}°", f"{r['unc3_major_arcsec']}″", f"{r['alt_deg_CTIO_sun_m12']}°"] for r in rows if r['date_utc'][:10] in keep],
  [0.16, 0.16, 0.14, 0.08, 0.14, 0.12, 0.2])
P('* LO4’s altitude when the Sun is 12° below the horizon at Cerro Tololo. Full table every 5 days: lo4_recovery_ephemeris_2026-12_2027-05.csv; 2028: lo4_next_window_ephemeris_2028.csv.', cap)
F(KIT / 'fig_observability.png', '<b>Figure 6.</b> Solar elongation, V magnitude and 3σ position error, Dec 2026 – Jan 2029, from 200 clones of the JPL orbit. '
  'Shaded: elongation above 40°, where twilight surveys can reach.', frac=0.8)

H('5. Novelty: how it was checked')
B([('Object-level search (20–25 Nov 2026, re-checked 30 Nov and 2 Dec; a deeper search on 2 Dec found the discovery paper).', 'Queries for “2026 LO4” with and without “Venus” and “co-orbital”, '
    'arXiv astro-ph.EP listings, journals (RNAAS, MNRAS, A&amp;A, Icarus, CMDA), X, Reddit, Bluesky, Mastodon, public Minor Planet Mailing List '
    'posts, forums and news, plus an independent reviewer agent. The only hits are database pages that list the orbit with no dynamical '
    'classification. The member-only MPML archive could not be checked.'),
   ('Population-level checks.', 'The latest compilations list 20 (Carruba et al. 2025; Pan &amp; Gallardo 2025) and then 21 (2025 TV10; '
    'Carruba et al. 2026, A&amp;A 706 L9) Venus co-orbitals, all with Q ≥ 0.988 au. Sheppard et al. (2022) found none in 624 deg² of DECam '
    'twilight data.'),
   ('Census (supporting only).', 'Our own screen of all near-Earth objects recovers 14/20 known Venus co-orbitals at t = 0, so C3 rests on the '
    'literature, not on the screen. An earlier Earth co-orbital candidate from the same screen had been reported online and was dropped, which '
    'is why social-media searches are part of the check.'),
   ('Not novel (learned 2–3 Dec 2026).', 'The discovery team recognised the co-orbital state within days of discovering LO4 in June, submitted their paper months ago, and it has been accepted by The Astrophysical Journal '
    '(Sheppard et al. 2026, arXiv:2612.00135, posted 30 November). Literature and social-media searches cannot see unpublished work, which is why our novelty checks found nothing. The claim-graph premise “nobody reported it first” (L11) has failed.')])
F(HERE / 'f_census.png', '<b>Figure 7.</b> Eccentricity and absolute magnitude of known Venus co-orbitals (JPL orbits, Nov 2026) and 2026 LO4. Left of the orange '
  'line (e ≈ 0.36 for a ≈ 0.723 au) the aphelion lies inside Earth’s perihelion. Before 2026 LO4 this region was empty.', frac=0.8)

H('6. Controls')
T([['Control', 'Expectation', 'Result'],
   ['Known co-orbitals of Earth, Venus and Mars (Cruithne, 2010 SO16, 2010 TK7, Zoozve, 2020 LE1, 2023 FW14, 2007 NS2, 2020 SB, 2020 CL1, 2001 CK32, Khufu)', 'Published states recovered', 'All 11 match'],
   ['All 20 known Venus co-orbitals inside the zone', 'Flagged as resonant', '14/20 at t = 0, 18/20 within ±3 kyr; the two misses have only short future episodes in the literature'],
   ['2021 PB2, an Atira with a similar orbit (a = 0.7175 au)', 'Not co-orbital', 'Circulating'],
   ['2025 LP, a DECam Atira with nearly the same aphelion (Q = 0.864 au)', 'Not co-orbital', 'Circulating in 100/100 clones over ±3 kyr; becomes Earth-crossing within 50 kyr'],
   ['Known Venus co-orbitals over ±3 kyr', 'Shorter coherence than LO4', 'They decorrelate within 1–2 kyr; LO4 clones stay within 1–2° (Fig. 8)'],
   ['MEGNO, 10 kyr', 'Regular for LO4; chaotic for Earth-approaching co-orbitals', 'LO4 2.00–2.16; comparators 37–151 (Lyapunov times 66–302 yr); the Atira control 2021 PB2 184 (60 yr)'],
   ['Yarkovsky drift ±4×10⁻⁴ au/Myr (16 clones each, 1 Myr)', 'Current episode unchanged', 'Exit ~18 kyr, return ~100 kyr; duty cycle 52%/58%; first Earth-crossing clone ≥ 218 kyr'],
   ['Precovery search: planted fakes and field sources (new)', 'Fakes found; field sources rarely LO4-like', 'Fakes 85–92% recovered; trail test passed by 77% of fakes and 3/62 field sources at a looser threshold'],
   ['Ephemeris against JPL Horizons (new)', 'Agreement well below the 3σ error', '2026–27: RA/Dec within ~0.1″, ellipse sizes within 0.05″ (three dates). 2015: 1.7″ along the line (0.04σ), 0.1″ across']],
  [0.4, 0.22, 0.38])
F(HERE / 'f_decor.png', '<b>Figure 8.</b> Median clone–nominal difference in φ. The four known Venus co-orbitals (grey), all of which encounter Earth, decorrelate within '
  '1–2 kyr. The LO4 clones (blue) stay phase-coherent through the ±3 kyr window.', frac=0.8)
F(HERE / 'f_myr.png', '<b>Figure 9.</b> ±1 Myr (32 forward + 32 backward clones; MERCURIUS with GR). Top: fraction of clones in a co-orbital state per 1.5-kyr window. '
  'Bottom: aphelion (1-kyr maximum). The first Earth-crossing clone appears at +200 kyr.', frac=0.8)

H('7. Verification ladder')
T([['Rung', 'Test', 'Outcome'],
   ['1', 'Census of all inner-planet NEOs with 30 clones each, then a state classifier', 'LO4 flagged (Venus, H-QS, 30/30)'],
   ['2', 'Classifier validated on 11 known co-orbitals of 3 planets', '11/11 correct'],
   ['3', '100 clones; dt 0.002 vs 0.005 yr', '100/100 H-QS; identical'],
   ['4', 'Covariance inflated 10× and 30×', '100/100 H-QS in both'],
   ['5', 'Independent orbit (MPC) and reference frame (Venus orbital plane)', 'H-QS; Δφ ≤ 0.72°'],
   ['6', 'Independent integrator (IAS15, ±1 kyr)', 'Δφ ≤ 0.014° from MERCURIUS'],
   ['7', 'Independent theory (averaged R(σ), energy levels)', 'Compound H-QS confirmed; pure horseshoe rejected'],
   ['8', '±50 kyr clones; ±1 Myr clones with GR', 'Episode end 18 ± 1 kyr (48/48); duty cycle and Earth decoupling quantified'],
   ['9', 'Yarkovsky bracketing; MEGNO', 'Unchanged; LO4 regular, comparators chaotic'],
   ['10', 'Adversarial reviews by independent agents', 'Removed or reworded five over-claims (Appendix A)'],
   ['11', '<b>New:</b> claim-by-claim audit (claim graph)', 'C8 narrowed; I2 confound flagged; recovery window corrected'],
   ['12', '<b>New:</b> ZTF precovery (12 nights, stacked)', 'Inconclusive at the predicted depth'],
   ['13', '<b>New:</b> DECam precovery (1,898 nights) and tests of the detection', 'Independent detection, 3 Sep 2015; confirmed by others’ measurements on three nights (rms 0.08″)'],
   ['14', '<b>New:</b> ephemeris check against JPL Horizons', '~0.1″ (2026–27); 0.04σ along the line (2015)']], [0.07, 0.55, 0.38])

H('8. How the argument hangs together (claim graph)')
P("We redrew the report as a dependency map (lo4_claim_graph.html; open it in any browser). Each claim points to the results it uses, and each "
  "result to the data and assumptions behind it. A separate layer of <b>bridging premises</b> marks each step from a computed result to a "
  "claim, the step most likely to need human judgement. Each premise is tagged by how it can be settled:")
B([('Open to verify:', 'a test can settle it. Example: “the 30 observations belong to one real object, with no systematic errors.” Recovery tests it, and so does the 2015 candidate.'),
   ('Judgement call:', 'no single test settles it. Example: “nobody reported it first,” which rests on searches that cannot be exhaustive.'),
   ('Convention:', 'a modelling or naming choice. Example: where the boundary of the H-QS label sits.')])
P("The audit found two places where a claim reached further than its evidence (C8 and I2, now narrowed). It also ranks the open tests by cost. "
  "Three need only hours of computing: MEGNO for the other 16 Venus co-orbitals, a run with Earth's mass set to zero, and a negative control "
  "within 0.002 au of Venus's semimajor axis. They have not been run yet.")

H('9. Limitations')
B([('One-opposition orbit.', '112-day arc, condition code 4, 30 observations. The co-orbital state survives a 30× larger covariance, but systematic astrometric errors or a mis-linked observation would not show up there. Recovery is the decisive test.'),
   ('Our precovery search was incomplete.', 'It missed the 2015 May 18 frames and wrongly reported LO4 off the detectors in 2022; others found LO4 in both. Several of our image tests were chosen after the source was seen.'),
   ('Model.', 'Dynamics: 8 planets with the Earth–Moon barycentre, point masses, solar GR; Yarkovsky drift only bracketed in the long runs. Precovery propagation: Sun, 8 planets and Moon from DE421 without GR, which differs from JPL Horizons by 1.7″ along the 2015 line (0.04σ).'),
   ('Chaos.', 'Clone phases decorrelate after about 18 kyr; beyond that, statements are ensemble statistics from 32 clones per direction.'),
   ('Classifier.', 'State labels come from reversal counting in 1–1.5-kyr windows; borderline windows can switch between H-QS, horseshoe and compound. The co-orbital versus circulating split, which carries the main claims, is robust.'),
   ('Untested here.', 'The behaviour of the argument of perihelion: Sheppard et al. (2026) find ω librating about 180° from −200 to +100 kyr, a Kozai–Lidov signature, while our 16 long runs showed mixed drift (forward clones advancing 140–360° over 250 kyr); that needs re-checking against theirs. Also the cause of the past/future duty-cycle asymmetry, and a close-in negative control.'),
   ('Size.', 'D ≈ 0.4–0.9 km comes from H alone (albedo 0.25–0.05), and H itself may be 0.2–0.4 mag fainter (C4).'),
   ('Reproducibility.', 'The precovery search and predictions are fully packaged (lo4_reproduce/). The dynamics code (coorb/) has been public since 27 Nov, but several scripts still contain absolute paths and the raw trajectories (about 1.2 GB) are not included, so no one outside the team has rerun the dynamics.'),
   ('Novelty.', 'The co-orbital result was known to the discovery team from June and is in their accepted paper. Our dynamical claims are an independent confirmation; where the two analyses overlap they agree.')])

H('10. Implications')
B([('First member of the hidden population.', 'Carruba et al. (2025) argued that low-eccentricity Venus co-orbitals exist but hide at small solar elongations. LO4 is the first found, about 0.17 in e below the previous minimum, and it came from a deep twilight survey at 40–50° elongation, as their bias argument expects. With n = 1, how common such objects are is unknown.'),
   ('A long-lived, Earth-decoupled member.', 'All previously known Venus co-orbitals could reach Earth on kyr timescales. LO4 stays decoupled for ≳ 10⁵ yr.'),
   ('Where the chaos comes from (weakened).', 'LO4 is regular while the Earth-approaching co-orbitals are chaotic. This <i>suggests</i> that Earth encounters drive their chaos (consistent with de la Fuente Marcos 2013). But for Venus co-orbitals, reaching Earth’s orbit and having e above ~0.36 are the same thing, and the Atira control 2021 PB2 is strongly chaotic without reaching Earth. A run with Earth’s mass set to zero would separate the two.'),
   ('Observing.', 'LO4 is a bright, well-placed reference object for testing how completely twilight surveys (Rubin, DECam) find Venus co-orbitals.')])

H('11. Next steps and who to contact')
B([('The discovery team (contacted 2 Dec).', 'They confirmed that their paper is accepted by The Astrophysical Journal and that they had known of the co-orbital state since June. Our dynamics agree with theirs; the photometric hint that H is 0.2–0.4 mag fainter (C4) bears on their size comparison with 2001 CK32.'),
   ('Minor Planet Center.', 'The archival positions are Gioele’s measurements; reporting them is for the authors of the mailing-list thread, not for us.'),
   ('Recovery observers, January–April 2027.', 'The natural first contact is the DECam twilight team that discovered LO4 (named in MPEC 2026-U62), who already followed it up with Magellan, LCO and Faulkes. Other NEO follow-up programmes with twilight access from Chile could also do it; the 5-day ephemeris gives everything needed.'),
   ('Watch for new observations.', 'Rubin Observatory’s twilight observations report to the MPC automatically. When JPL’s orbit for LO4 updates, rerun step 15 of the kit to score P1 and P2.'),
   ('Cheap computations still owed.', 'MEGNO for the other 16 Venus co-orbitals; the Earth-massless counterfactual; a close-in negative control (Section 8). Then remove the absolute paths in coorb/ so an outside group can rerun the dynamics without edits.')])

H('12. Method in brief and code')
P('<b>Dynamics.</b> JPL SBDB orbits and full covariances; REBOUND 4.4.10 (MERCURIUS and IAS15), REBOUNDx (GR, Yarkovsky-like drift); a state classifier based on '
  'counting reversals of φ; a numerically averaged 1:1 disturbing function. Code in coorb/ (public in the repository since 27 Nov 2026). <b>Precovery and predictions</b> (lo4_reproduce/): '
  '400 covariance clones propagated with REBOUND IAS15 against DE421, with light-time and observer parallax; NOIRLab Astro Data Archive and IRSA '
  'queries; ZTF shift-and-stack; source detection and an empirical-PSF trailed fit with photutils; injection tests; Legacy Survey DR10 and SkyBoT '
  'cross-checks; a linear covariance update for the “if confirmed” forecasts. The offline steps rerun in about two minutes on a laptop, from data included in the kit.')

H('13. Key references')
P('Namouni, Icarus 137:293 (1999) · Mikkola et al., MNRAS 351:L63 (2004) · Brasser et al., Icarus 171:102 (2004) · Morais &amp; Morbidelli, Icarus 185:29 (2006) · '
  'de la Fuente Marcos &amp; de la Fuente Marcos, MNRAS 432:886 (2013) · Pokorný &amp; Kuchner, ApJL 873:L16 (2019) · Gallardo (2020), as implemented by Pan &amp; Gallardo (2025) · '
  'Sheppard et al., AJ 164:168 (2022) · Carruba et al., A&amp;A (2025; “The invisible threat”) · Carruba, Sfair &amp; Winter, A&amp;A 706:L9 (2026; 2025 TV10) · '
  'Carruba et al., CMDA (2026; ZLK) · Bolin et al., arXiv:2611.09884 (2026) · Rein &amp; Liu, A&amp;A 537:A128 (2012; REBOUND) · Rein et al., MNRAS 485:5490 (2019; MERCURIUS) · '
  'Tamayo et al., MNRAS 491:2885 (2020; REBOUNDx) · Sheppard et al., arXiv:2612.00135 (2026; accepted to ApJ; discovery of 2026 LO4) · Flaugher et al., AJ 150:150 (2015; DECam) · Bellm et al., PASP 131:018002 (2019; ZTF) · Dey et al., AJ 157:168 (2019; '
  'Legacy Surveys) · Berthier et al., ASP Conf. Ser. 351:367 (2006; SkyBoT) · MPEC 2026-U62.', refs)

H('Appendix A. Adversarial review summary')
B([('Plan review (co-orbital census).', 'Required JPL-covariance clones, classifier validation on known co-orbitals of three planets, and social-media novelty checks. An Earth co-orbital candidate was dropped as already reported online.'),
   ('Results review.', 'Rejected an initial “first Venus horseshoe” reading (the semi-analytic model showed a compound orbit), flagged “largest” as within the H error, and asked for covariance stress tests and long runs with GR and Yarkovsky drift. All done.'),
   ('Final-draft review (25 Nov).', 'Estimated P(C1 and C3 survive a second opposition) ≈ 0.8 and judged scooping the main risk; required the MEGNO, wording and counting fixes now in the text.'),
   ('Claim-graph audit (30 Nov – 2 Dec, new).', 'Mapped each claim to its evidence. Narrowed C8 (5 of 21 measured) and weakened I2 (the eccentricity confound), corrected the recovery window to morning twilight ending mid-April, and turned the precovery idea into the search in Section 3, with predictions written down before the data were opened (one void, one pending). On 2–3 Dec the premise “nobody reported it first” failed: the discovery team had recognised the co-orbital state in June, and their paper is accepted by ApJ.')])

H('Appendix B. Human vs AI contribution')
P('<b>Humans (Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra):</b> set the goal and the novelty bar, provisioned compute, required pivots after earlier non-novel results, ran the archive queries and '
  'downloads on their own machine, asked for the claim graph and the precovery test, and chose the vocabulary of the claim graph. <b>AI (Claude):</b> chose the '
  'co-orbital census, wrote all code, identified 2026 LO4, designed and ran the verification ladder and novelty searches, built the claim graph, designed the '
  'precovery search and its tests, analysed the images, wrote the pre-registered predictions and this report. An independent reviewer agent critiqued the '
  'earlier drafts.')

def deco(canvas, doc):
    canvas.saveState(); canvas.setFont('DV', 7.5); canvas.setFillColor(GRAY)
    canvas.drawCentredString(A4[0] / 2, 26, str(doc.page)); canvas.restoreState()
doc = BaseDocTemplate(str(OUTPDF), pagesize=A4, leftMargin=52, rightMargin=52, topMargin=48, bottomMargin=46,
                      title='2026 LO4: an Atira co-orbital of Venus — executive summary (2 Dec 2026)', author='Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra (with Claude)')
doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(52, 46, W, A4[1] - 94, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=deco)])
doc.build(S); print('wrote', OUTPDF)

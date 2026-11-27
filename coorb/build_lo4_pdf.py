#!/usr/bin/env python
"""Build the 2026 LO4 executive summary PDF (reportlab Platypus). Run from report_lo4/. Numbers come from lo4_numbers.json."""
import os, json, matplotlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Table, TableStyle, Image, KeepTogether, PageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
fd = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
for n, f in (('DV', 'DejaVuSans.ttf'), ('DVB', 'DejaVuSans-Bold.ttf'), ('DVI', 'DejaVuSans-Oblique.ttf'), ('DVM', 'DejaVuSansMono.ttf')):
    pdfmetrics.registerFont(TTFont(n, os.path.join(fd, f)))
registerFontFamily('DV', normal='DV', bold='DVB', italic='DVI', boldItalic='DVB')
INK = colors.HexColor('#0b0b0b'); INK2 = colors.HexColor('#52514e'); BLUE = colors.HexColor('#2a78d6'); RULE = colors.HexColor('#d9d7d0')
S = dict(
    title=ParagraphStyle('t', fontName='DVB', fontSize=14.5, leading=18, textColor=INK, spaceAfter=3),
    sub=ParagraphStyle('s', fontName='DV', fontSize=8.5, leading=11, textColor=INK2, spaceAfter=6),
    h=ParagraphStyle('h', fontName='DVB', fontSize=10.5, leading=13, textColor=BLUE, spaceBefore=7, spaceAfter=3),
    b=ParagraphStyle('b', fontName='DV', fontSize=8.4, leading=11.2, textColor=INK, spaceAfter=3),
    bl=ParagraphStyle('bl', fontName='DV', fontSize=8.4, leading=11.2, textColor=INK, leftIndent=10, bulletIndent=2, spaceAfter=1.5),
    cap=ParagraphStyle('c', fontName='DV', fontSize=7.3, leading=9.4, textColor=INK2, spaceAfter=6),
    tc=ParagraphStyle('tc', fontName='DV', fontSize=7.2, leading=9, textColor=INK),
    th=ParagraphStyle('th', fontName='DVB', fontSize=7.2, leading=9, textColor=INK),
)
P = lambda t, s='b': Paragraph(t, S[s])
def bullets(items): return [Paragraph(i, S['bl'], bulletText='•') for i in items]
def table(rows, widths, head=True):
    data = [[Paragraph(str(c), S['th'] if (head and r == 0) else S['tc']) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    t.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, 0), 0.8, INK2), ('LINEBELOW', (0, 1), (-1, -1), 0.3, RULE),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 2.2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
                           ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3)]))
    return t
def fig(path, w_cm, cap):
    from PIL import Image as PI
    im = PI.open(path); r = im.size[1] / im.size[0]
    return KeepTogether([Image(path, width=w_cm * cm, height=w_cm * cm * r), P(cap, 'cap')])

N = json.load(open('lo4_numbers.json'))
F = 'figs/'
st = []
st += [P('2026 LO4: the first known Venus co-orbital asteroid with its aphelion inside Earth\'s perihelion (an Atira)', 'title'),
       P('Executive summary · numerical and semi-analytic orbital dynamics of public astrometric orbits (JPL SBDB, MPC) · 21 Nov 2026, updated 25 Nov 2026 · '
         'Code: <font name="DVM">coorb/</font> in this repository (not yet public)', 'sub')]

st += [P('1. Summary', 'h'),
       P('We screened every known near-Earth object with a semimajor axis inside the co-orbital zones of Mercury, Venus, Earth and Mars, using JPL covariance clones and an '
         'unwrapped-angle state classifier validated on 11 known co-orbitals. The screen flagged one object that has not been reported: <b>2026 LO4</b>, an Atira asteroid '
         'discovered with DECam on 2026 June 7 and published only in a Minor Planet Center daily orbit update (MPEC 2026-U62, 21 Oct 2026). '
         '<b>2026 LO4 is currently a co-orbital of Venus</b>, in a compound horseshoe–quasi-satellite orbit of the type known for 3753 Cruithne (Earth) and 2001 CK32 (Venus). '
         'All 100 covariance clones show the same state over ±3 kyr, as do clones from a covariance inflated 10× and 30×, the independent MPC orbit, a second integrator, and a semi-analytic model of the 1:1 resonance. '
         f'Its aphelion (Q = 0.862 au) lies well inside Earth\'s perihelion (0.983 au), making it the <b>first known Venus co-orbital that is an Atira</b>. '
         'Every previously reported Venus co-orbital comes close to Earth\'s orbit. Carruba et al. (2025) note that only one of the 20 then known had e &lt; 0.38 '
         '(2020 SB: e = 0.362, Q = 0.988 au), and the 21st (2025 TV10) has Q = 1.01 au. LO4\'s e = 0.19 is about half the previous minimum. '
         'It is the first observed member of the low-eccentricity population that Carruba et al. (2025) predicted to exist but to be hidden by observing bias. '
         f'At H ≈ 19.0 (D ≈ 0.4–0.9 km) it is comparable in brightness to the brightest known Venus co-orbital, 2001 CK32 (H = 19.2). '
         f'Long integrations (±1 Myr, 8 planets + GR) show the ensemble entering its current co-orbital phase 3–25 kyr ago, after about 150 kyr of near-continuous circulation. '
         f'The current episode ends about 18 ± 1 kyr from now in every clone. Co-orbital episodes then recur for about {N["duty_fwd_pct"]}% of the next Myr, '
         f'and none of the 32 forward clones becomes Earth-crossing within {N["firstQ_min_kyr"]} kyr. '
         + N['summary_extra']),
       fig(F + 'fig1_phi_clones.png', 14.2, '<b>Figure 1.</b> Resonant angle φ = λ − λ<sub>Venus</sub> (top) and semimajor axis (bottom) of 100 JPL-covariance clones over ±3 kyr (MERCURIUS, dt = 0.005 yr, '
           'Sun + 8 planets from Horizons). Black: nominal orbit. The angle reverses on both sides of Venus (φ = 0) and passes around φ = ±180°: a compound horseshoe–quasi-satellite orbit.')]

st += [P('2. Specific claims', 'h'),
       table([['#', 'Claim', 'Key evidence', 'Confidence'],
              ['C1', '2026 LO4 is currently a co-orbital of Venus in a compound horseshoe–quasi-satellite (H-QS) orbit', 'a librates about a<sub>Venus</sub> (0.7210–0.7257 au) in 100/100 clones over ±3 kyr. Semi-analytic averaged disturbing function: QS well at σ ≈ −1°, '
               'highest maximum (barrier) at +21°. The trajectory cannot cross that barrier, so it reverses next to it (raw +19°/+25°, 5-yr-smoothed 17–18°/21–23°) and passes through the QS well and φ = 180° (Fig. 3). '
               'The H-QS label is marginal (turning points within ±4° of the barrier); the co-orbital status is not', 'High (co-orbital); moderate (H-QS label)'],
              ['C2', 'The state is robust to orbit uncertainty and method', '100/100 clones at 1×, 10× and 30× the JPL covariance; MPC orbit; Venus-plane frame (Δφ ≤ 0.7°); IAS15 vs MERCURIUS (Δφ ≤ 0.014°); dt 0.002 vs 0.005 yr', 'High (one-opposition arc)'],
              ['C3', 'It is the first known Venus co-orbital with Q &lt; Earth\'s perihelion (an Atira)', 'Q = 0.862 au. Literature: of the 20 known up to 2025 only 2020 SB has e &lt; 0.38 (Q = 0.988 au; Carruba et al. 2025); 2025 TV10 has Q = 1.01 au. '
               'JPL orbits of the 20 we retrieved: all Q ≥ 0.988 au, e ≥ 0.362 (Fig. 4)', 'High'],
              ['C4', 'It is comparable in brightness to the brightest known Venus co-orbital', 'H = 18.98 ± 0.29 (JPL) / 19.04 (MPC), from high-phase-angle data, so the true error is probably ≥ 0.5 mag; 2001 CK32 has H = 19.23', 'Moderate'],
              ['C5', 'Its orbit stays inside Earth\'s for ≥ 200 kyr in the ensemble', f'Over ±50 kyr (48 clones) max Q = 0.954 au. In the ±1 Myr runs the first clone to reach Q &gt; 0.983 au does so at +{N["firstQ_min_kyr"]} kyr (forward) and −{N["firstQ_bck_kyr"]} kyr (backward). '
               f'0/32 cross before 200 kyr (&lt; 9% at 95% confidence); {N["never_fwd"]}/32 forward clones never cross in 1 Myr', 'High for 50 kyr; moderate beyond'],
              ['C6', 'Its current co-orbital phase began recently and has a predictable end', 'Co-orbital fraction of backward clones ≤ 0.19 from −180 to −25 kyr. Phase onset ranges from about −25 kyr (first clones) to −2.75 kyr (nominal H-QS; the nominal also circulates briefly at −13 to −10 and −6.5 to −3.5 kyr). '
               'Exit at 18 ± 1 kyr in 48/48 clones of the ±50 kyr run', 'Moderate–high'],
              ['C7', 'It spends about half of the next Myr co-orbital, in episodes that coincide with eccentricity minima', f'Duty cycle {N["duty_fwd_pct"]}% (future) / {N["duty_bck_pct"]}% (past), ±~10% from 32 clones; the asymmetry is unexplained. All clones exit as e rises to ≈ 0.3 and return at +85–105 kyr as e falls to ≈ 0.17. This is one coherent cycle (Fig. 6). '
               + N['c7_extra'], 'Moderate (one cycle; chaotic beyond ~20 kyr)']] + N.get('extra_claims', []),
             [0.8 * cm, 5.0 * cm, 8.0 * cm, 2.4 * cm])]

st += [fig(F + 'fig2_phase.png', 14.2, '<b>Figure 2.</b> Left: nominal phase portrait over 700 yr. The angle reverses at φ ≈ +19° and +25°, on both sides of the Venus-side barrier, and sweeps through φ = ±180°. '
           'Right: 8-yr minimum distances to Venus and Earth over 800 yr. The closest Venus approach is 0.034 au, about 5 Venus Hill radii; Earth never comes within 0.25 au.'),
       fig(F + 'fig6_semianalytic.png', 14.2, '<b>Figure 3.</b> Semi-analytic check (numerically averaged 1:1 disturbing function, Gallardo 2020 style, epoch elements). Left: R(σ) has tadpole wells at ±62°, a quasi-satellite well at −1° '
           'and a barrier at +21°. Blue lines mark the smoothed trajectory\'s turning points. Right: energy levels H(a,σ); the trajectory (blue) follows the level at its energy (orange), '
           'which passes over the −18° peak and turns back at the +21° barrier: the compound horseshoe–quasi-satellite topology of Namouni (1999).')]

st += [P('3. Novelty: how it was checked', 'h')] + bullets([
    '<b>Object-level search (Exa web search, 20–25 Nov 2026).</b> Queries covered "2026 LO4", "2026 LO4 Venus" and "co-orbital", plus arXiv astro-ph.EP listings through Nov 2026, X/Twitter, the Minor Planet Mailing List, '
    'the astrogalaxy forum, and news sites. The only hits are database pages (MPC Atira list, asteroidtoday, in-space.ru) that list the orbit with no dynamical classification. '
    'Searches were repeated on 21 and 25 Nov. The 25 Nov round was about 15 direct searches plus a research-agent sweep of about 60 searches. It covered arXiv, the journals (RNAAS, MNRAS, A&amp;A, Icarus, CMDA), X, Reddit, Bluesky, Mastodon, MPML, forums and news. It found no new hit. The orbit is unchanged (JPL solution 1, last observation 27 Sep 2026).',
    '<b>Population-level checks.</b> The most recent compilations list 20 (Carruba et al. 2025; Pan &amp; Gallardo 2025) and then 21 (2025 TV10; Carruba et al. 2026, A&amp;A 706 L9) Venus co-orbitals. '
    'All have Q ≥ 0.988 au. Carruba et al. 2025 state that only one has e &lt; 0.38; Sheppard et al. 2022 found no Venus co-orbital in 624 deg² of DECam twilight data. '
    'The 2026 ZLK study (Carruba et al., CMDA) analyses the same 20 objects and notes that low-e Venus co-orbitals "might simply be too ... faint to have been detected".',
    '<b>Census (supporting only).</b> Our screen of all NEOs flagged no other Atira as a Venus co-orbital, but it recovers only 14/20 known Venus co-orbitals at t = 0, so C3 rests on the literature. '
    'The one Atira with a similar orbit just outside the screen window (2025 LP, Q = 0.864 au) was integrated separately and circulates (Controls). '
    'An earlier by-product, an Earth co-orbital candidate (NE203), turned out to have been reported online (a Jongma preprint and a forum post), so we dropped it. This is why we treat social-media and forum searches as mandatory.',
    '<b>Independent check.</b> A separate reviewer agent repeated the searches on 21 Nov 2026 and found no prior report. Its MPML archive search was blocked (HTTP 402). The 25 Nov sweep covered only publicly indexed MPML and social-media posts, so member-only or deleted posts remain unchecked.',
    '<b>Scoop risk (high).</b> The object was followed up from June (Magellan, LCO, Faulkes) but published only 4.5 months later. The DECam twilight team includes a Venus co-orbital theorist (Pokorný), so a paper from them may well be in preparation. No announcement had appeared as of 25 Nov 2026.'])

st += [fig(F + 'fig3_e_H.png', 14.2, '<b>Figure 4.</b> Eccentricity and absolute magnitude of the known Venus co-orbitals (JPL orbits, Nov 2026) and 2026 LO4. The 20 shown include 2025 TV10; the remaining one of the 21 reported is covered by the Carruba et al. (2025) statement that only 2020 SB has e &lt; 0.38. '
           'Left of the orange line (e ≈ 0.36 for a ≈ 0.723 au) the aphelion lies inside Earth\'s perihelion. Before 2026 LO4 this region was empty.')]

st += [P('4. Testable predictions', 'h')] + bullets([
    '<b>Recovery confirms the state.</b> Observations in the Dec 2026 – Mar 2027 evening window (elongation 40–47°, V ≈ 20.6–21.0, 3σ position uncertainty ≤ 5″; Fig. 7) will extend the arc past one year. '
    'With the improved orbit, every clone stays in the compound horseshoe–quasi-satellite state over ±3 kyr. We predict the reversal points φ ≈ +17–25° and the a-oscillation 0.7210–0.7257 au over a ~300-yr libration.',
    '<b>Precoveries exist.</b> LO4 (V ≲ 21 near greatest elongation) should appear in archival DECam twilight and other low-elongation images. The orbit predicts where to look.',
    '<b>Venus encounters.</b> Close approaches to Venus of 0.04–0.09 au in 2036–2043, never inside the Hill sphere during the episode (min 0.034 au over 800 yr).',
    '<b>The hidden population.</b> If LO4 is typical, deep twilight surveys (DECam, Rubin twilight micro-survey, a future Venus-trailing space telescope) will find more Atira Venus co-orbitals with e ≈ 0.15–0.30 and H ≈ 19–22.',
    '<b>Physical properties.</b> At H ≈ 19 and V ≈ 21, LO4 is bright enough for colours from an 8-m telescope (as done for 2025 SC79). Measuring them would test a main-belt origin against an inner-planet source.'])

st += [P('5. Controls', 'h'),
       table([['Control', 'Expectation', 'Result'],
              ['Known co-orbitals of Earth, Venus and Mars (Cruithne, 2010 SO16, 2010 TK7, Zoozve, 2020 LE1, 2023 FW14, 2007 NS2, 2020 SB, 2020 CL1, 2001 CK32, Khufu)', 'Published states recovered',
               'All 11 match: H-QS, HS, L4, QS, QS, L4, L5, H-QS, H-QS, compound, circulating'],
              ['All 20 known Venus co-orbitals inside the zone', 'Flagged as resonant', '14/20 at t = 0 and 18/20 within ±3 kyr. The misses (2014 JU15, 2019 HH3) have only short future episodes in the literature'],
              ['2021 PB2, an Atira with a similar orbit (a = 0.7175)', 'Not co-orbital', 'Circulating'],
              ['2025 LP, a DECam Atira with nearly the same aphelion (a = 0.7437, Q = 0.864), just outside the screen window', 'Not co-orbital',
               'Circulating: 100/100 clones over ±3 kyr (φ drifts −23.9°/yr) and 8/8 over ±50 kyr. It becomes Earth-crossing within 50 kyr (Q<sub>max</sub> 1.03–1.06)'],
              ['Known Venus co-orbitals over ±3 kyr (Zoozve, 2020 SB, 2020 CL1, 2001 CK32)', 'Shorter coherence than LO4 (Earth encounters)', 'They decorrelate within 1–2 kyr; LO4 clones stay within 1–2° (Fig. 5)'],
              ['Chaos indicator (MEGNO, IAS15 variational equations, 10 kyr)', 'Larger Lyapunov time for LO4 than Earth-crossing co-orbitals', N['megno_row']],
              ['Yarkovsky drift bracketing (±4×10⁻⁴ au/Myr, 16 clones each, 1 Myr)', 'Current episode unchanged', N['yark_row']]],
             [5.4 * cm, 3.6 * cm, 7.2 * cm])]

st += [fig(F + 'fig4_divergence.png', 13, '<b>Figure 5.</b> Median clone–nominal difference in φ. The four known Venus co-orbitals (gray), all of which encounter Earth, decorrelate within 1–2 kyr. '
           'The LO4 clones (blue) stay phase-coherent through the whole ±3 kyr window.'),
       fig(F + 'fig7_longterm.png', 14.2, '<b>Figure 6.</b> ±1 Myr (32 forward + 32 backward clones; MERCURIUS with GR). Top: fraction of clones in any co-orbital state per 1.5-kyr window. '
           'Almost none were co-orbital from −180 to −25 kyr; all are now. All leave at about +18 kyr and return at +85–105 kyr. Bottom: aphelion (1-kyr maximum). The first Earth-crossing clone appears at +200 kyr.'),
       fig(F + 'fig5_observability.png', 12.5, '<b>Figure 7.</b> Observability (JPL Horizons). Solar elongation and V magnitude through the next recovery window.')]

st += [P('6. Verification ladder', 'h'),
       table([['Rung', 'Test', 'Outcome'],
              ['1', 'Census of all inner-planet NEOs with 30 clones each, then a state classifier', 'LO4 flagged (Venus, H-QS, 30/30)'],
              ['2', 'Classifier validated on 11 known co-orbitals of 3 planets', '11/11 correct'],
              ['3', '100 clones; dt 0.002 vs 0.005 yr', '100/100 H-QS; identical'],
              ['4', 'Covariance inflated 10× and 30×', '100/100 H-QS in both'],
              ['5', 'Independent orbit (MPC) and reference frame (Venus orbital plane)', 'H-QS; Δφ ≤ 0.72°'],
              ['6', 'Independent integrator (IAS15, adaptive, ±1 kyr); fully independent code (JPL Horizons osculating elements: DE441, 16 perturbers, GR; 1600–2500)', 'Δφ ≤ 0.014° from MERCURIUS; Horizons vs our run Δφ ≤ 0.056°, a 0.7210–0.7257 au, same turning points (+18–19°, +23–24°; ~330-yr libration)'],
              ['7', 'Independent theory (semi-analytic averaged R(σ), energy levels)', 'Compound H-QS topology confirmed; a pure-horseshoe reading was rejected'],
              ['8', '±50 kyr clones; ±1 Myr clones with GR', 'Episode end at 18 ± 1 kyr (48/48); duty cycle and Earth decoupling quantified'],
              ['9', 'Yarkovsky drift bracketing; MEGNO', N['ladder_9']],
              ['10', 'Adversarial reviews by independent agents (plan, results, final draft)', 'Removed "first Venus horseshoe", "largest", e-folding and "captured" claims; added the semi-analytic check, stress tests, clone MEGNO and recalibrated wording']],
             [1.1 * cm, 8.6 * cm, 6.5 * cm])]

st += [P('7. Limitations', 'h')] + bullets([
    '<b>One-opposition orbit</b> (112-day arc, condition code 4, 30 observations). The state is insensitive to a 30× larger covariance, but systematic astrometric errors or a mis-linkage would not be captured. Recovery in Dec 2026 – Mar 2027 is the decisive test.',
    '<b>Model.</b> 8 planets with the Earth–Moon barycentre (no separate Moon), point masses, GR for the Sun. No Yarkovsky in the short runs; it is bracketed separately in the long runs. The Earth–Moon split matters little because LO4 stays more than 0.25 au from Earth.',
    '<b>Chaos.</b> Clone phases decorrelate after about 18 kyr. Statements beyond that (duty cycle, capture epoch, Earth decoupling) are ensemble statistics from 32 clones per direction, not deterministic predictions.',
    '<b>Classifier.</b> State labels come from reversal counting in 1–1.5-kyr windows; borderline windows can switch between H-QS, HS and compound labels. The co-orbital/circulating split, which carries the main claims, is robust.',
    '<b>Secular state untested.</b> The argument of perihelion precesses only ≲ 1.3°/kyr (8+8 clones, ±250 kyr), and its behaviour is mixed: forward clones advance 140–360° in 250 kyr, backward clones about 140°. Carruba et al. (2026) predict ZLK-type libration around 0°/180° for low-e Venus co-orbitals, and testing that needs Myr runs that record ω. The ~80–125-kyr eccentricity cycle that coincides with the episodes is not yet tied to a specific secular frequency.',
    '<b>Controls.</b> The negative controls (2021 PB2, 2025 LP) are 0.006 and 0.020 au from a<sub>Venus</sub>. No circulating object within 0.002 au was tested.',
    '<b>Size.</b> D ≈ 0.4–0.9 km is from H alone (albedo 0.25–0.05); there is no physical characterisation.',
    '<b>Scoop risk.</b> The discovery team or the co-orbital community may publish independently. The claims rest on public data and are easy to reproduce.'])

st += [P('8. Implications', 'h')] + bullets([
    '<b>First member of the hidden population.</b> Carruba et al. (2025) argued that low-e Venus co-orbitals exist but are hidden at small solar elongation. LO4 is the first found, about 0.17 in e below the previous minimum. It came from a deep twilight survey at 40–50° elongation, which supports their bias argument.',
    '<b>Population diversity.</b> All known Venus co-orbitals were potential Earth-crossers on kyr timescales. LO4 shows that the population also contains large members decoupled from Earth for ≳ 10<super>5</super> yr. With n = 1, its frequency is unknown.',
    '<b>Dynamics.</b> LO4 combines a co-orbital state with no detectable chaos over at least 10 kyr. The Earth-crossing members, by contrast, have Lyapunov times of centuries. This suggests that Earth encounters, not Venus, cause the chaos and short lifetimes of known Venus co-orbitals, consistent with de la Fuente Marcos (2013). LO4 is not part of the primordial stable population of Pokorný &amp; Kuchner (2019) (e, i too high).',
    '<b>Observing.</b> LO4 is a bright, well-placed reference object for testing twilight-survey completeness for Venus co-orbitals (Rubin, DECam).'])

st += [P('9. Method in brief and code', 'h'),
       P('<b>Data.</b> JPL SBDB orbits and full covariances (non-gravitational rows dropped); Horizons planetary states at each orbit epoch; MPC orbit for the independent check. '
         '<b>Integration.</b> REBOUND 4.4.10, MERCURIUS (dt 0.002–0.005 yr) and IAS15; REBOUNDx 4.4.1 gr_potential and modify_orbits_forces (Yarkovsky-like drift). '
         '<b>Classification.</b> φ unwrapped per window; libration is detected by zig-zag reversal counting; the state follows from which of φ = 0° and 180° lie inside the libration range. '
         '<b>Semi-analytic.</b> R(σ) averaged numerically over 2000 Venus longitudes; H(a,σ) = −μ/2a − n_V√(μa) − R(σ). '
         '<b>Code</b> (<font name="DVM">coorb/</font>): coorb_clones2.py (clones), coorb_state.py (classifier), coorb_lt_inner.py (Myr, GR, drift), coorb_megno.py, coorb_secular.py, '
         'lo4_semianalytic.py, lo4_altchecks.py, lt_analyze.py, make_lo4_figs.py, fig7.py, build_lo4_pdf.py. Compute: one 32-vCPU cloud VM.')]

st += [P('10. Key references', 'h'),
       P('Namouni, Icarus 137:293 (1999) · Mikkola et al., MNRAS 351:L63 (2004; Zoozve) · Brasser et al., Icarus 171:102 (2004; 2001 CK32) · Morais &amp; Morbidelli, Icarus 185:29 (2006) · '
         'de la Fuente Marcos &amp; de la Fuente Marcos, MNRAS 432:886 (2013) · Pokorný &amp; Kuchner, ApJL 873:L16 (2019) · Pokorný, Kuchner &amp; Sheppard (2020; DECam Venus co-orbital limits) · Gallardo (2020), as implemented by Pan &amp; Gallardo (2025) · '
         'Sheppard et al., AJ 164:168 (2022) · Carruba et al., RNAAS 8:213 (2024) · Carruba et al., A&amp;A (2025; "The invisible threat") ·'
         'Carruba et al., A&amp;A 706:L9 (2026; 2025 TV10) · Carruba et al., CMDA (2026; ZLK) · Bolin et al., arXiv:2611.09884 (2026) · Rein &amp; Liu, A&amp;A 537:A128 (2012; REBOUND) · '
         'Rein et al., MNRAS 485:5490 (2019; MERCURIUS) · Tamayo et al., MNRAS 491:2885 (2020; REBOUNDx) · MPEC 2026-U62.', 'cap')]

st += [P('Appendix A (optional). Adversarial review summary', 'h')] + bullets(N['review_bullets'])
st += [P('Appendix B (optional). Human vs AI contribution', 'h'),
       P('<b>Human (user):</b> set the goal and the novelty bar (including social-media checks), provisioned the VM, required pivots after earlier non-novel results, and authorised unattended overnight computation. '
         '<b>AI (Claude):</b> chose the co-orbital census after earlier pivots, wrote all code, ran the census, identified 2026 LO4, designed and ran the verification ladder, ran novelty searches, ran an independent reviewer agent, '
         'revised claims in response, and wrote this report. The pivot history before this project: a genetic-code project (prior X post found, so the claim was downgraded) and an Earth co-orbital candidate (scooped).')]

doc = SimpleDocTemplate('executive_summary_LO4.pdf', pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.4 * cm, bottomMargin=1.4 * cm,
                        title='2026 LO4: an Atira co-orbital of Venus — executive summary', author='Claude (with the user)')
def foot(c, d):
    c.saveState(); c.setFont('DV', 7); c.setFillColor(INK2); c.drawRightString(A4[0] - 1.6 * cm, 0.8 * cm, f'{d.page}'); c.restoreState()
doc.build(st, onFirstPage=foot, onLaterPages=foot)
from pypdf import PdfReader
print('pages', len(PdfReader('executive_summary_LO4.pdf').pages))

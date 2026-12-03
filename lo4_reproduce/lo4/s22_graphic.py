"""Step 22. One-page graphic: what was done, the 2015 detection, dated predictions, and next steps.
Writes outputs/lo4_precovery_and_predictions.html and, if Playwright + Chrome/Chromium are available, .png and .pdf."""
from common import *
import csv, base64, html
def img64(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
rows = list(csv.DictReader(open(OUT / 'lo4_recovery_ephemeris_2026-12_2027-05.csv')))
pick = [r for r in rows if r['date_utc'][:10] in ('2026-12-20', '2027-01-04', '2027-01-19', '2027-02-03', '2027-02-18', '2027-03-05', '2027-03-20', '2027-04-04', '2027-04-19')]
trs = ''.join(f"<tr><td>{r['date_utc'][:10]}</td><td>{r['ra_hms'][:10]}</td><td>{r['dec_dms']}</td><td>{r['V']}</td><td>{float(r['elong_deg']):.0f}°</td><td>{r['unc3_major_arcsec']}″</td><td>{r['alt_deg_CTIO_sun_m12']}°</td></tr>" for r in pick)
pre = list(csv.DictReader(open(OUT / 'lo4_preregistered_predictions.csv')))
pre_html = ''.join(f"<li><b>{p['id']} · {html.escape(p['prediction'])}.</b> {html.escape(p['statement'])}</li>" for p in pre[:3])
H = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>2026 LO4: an independent 2015 sighting and dated predictions</title>
<style>
:root{{--ink:#1d1d1f;--muted:#5b5f66;--line:#e3e5e8;--blue:#2a6fd6;--orange:#c2410c;--bg:#ffffff;--panel:#f6f7f9}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 "DejaVu Sans",Helvetica,Arial,sans-serif}}
.page{{width:1200px;padding:40px 44px 28px}}
h1{{font-size:31px;line-height:1.15;margin:0 0 6px;letter-spacing:-.3px}} .sub{{color:var(--muted);font-size:14.5px;margin-bottom:22px}}
h2{{font-size:17px;margin:0 0 10px;color:var(--blue);letter-spacing:.1px}}
.grid{{display:grid;gap:18px}} .g2{{grid-template-columns:1fr 1fr}} .g3{{grid-template-columns:repeat(3,1fr)}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px}}
.step b{{display:block;font-size:15px;margin-bottom:3px}} .step span{{color:var(--muted);font-size:13.5px}}
.num{{display:inline-block;width:22px;height:22px;border-radius:50%;background:var(--blue);color:#fff !important;font-weight:700;font-size:12.5px;text-align:center;line-height:22px;margin-right:6px}}
img{{width:100%;display:block;border-radius:6px;border:1px solid var(--line);background:#fff}}
ul{{margin:0;padding-left:0;list-style:none}} li{{margin:0 0 7px;padding-left:24px;position:relative;font-size:13.8px}}
li.y:before{{content:"✓";position:absolute;left:2px;color:#1a7f37;font-weight:700}} li.n:before{{content:"✗";position:absolute;left:3px;color:var(--orange);font-weight:700}}
li.d:before{{content:"→";position:absolute;left:2px;color:var(--blue);font-weight:700}}
.verdict{{margin-top:10px;padding:10px 12px;border-left:4px solid var(--orange);background:#fff;font-size:14px}}
table{{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}} th{{text-align:left;color:var(--muted);font-weight:600;border-bottom:1px solid #cfd3d8;padding:5px 6px}}
td{{padding:4px 6px;border-bottom:1px solid var(--line)}} .note{{color:var(--muted);font-size:12.5px;margin-top:8px}}
.foot{{color:var(--muted);font-size:11.8px;margin-top:18px;border-top:1px solid var(--line);padding-top:10px}}
.pre li{{padding-left:0}} .who b{{color:var(--ink)}}
</style></head><body><div class="page">
<h1>2026 LO4, a Venus co-orbital asteroid: an independent sighting from 2015, and dated predictions</h1>
<div class="sub"><b style="color:#1d1d1f">Rithin Nagaraj, Yeshodhara Baskaran, Paras Chopra</b> · AI-assisted analysis of public archives · 2 December 2026 · Status: <b>LO4, confirmed by others’ measurements</b> · Code and data: lo4_reproduce/<br>Discovered by Sheppard et al. (DECam, June 2026), whose paper on its co-orbital state is accepted by ApJ (arXiv:2612.00135). Our analysis confirms it independently. This page adds a search of archival images and dated predictions.</div>
<div class="grid g3" style="margin-bottom:18px">
 <div class="card step"><b><span class="num">1</span>Start from the orbit</b><span>JPL’s orbit rests on 112 days of 2026 observations. We drew 400 orbits from its uncertainty and ran them back in time with the planets.</span></div>
 <div class="card step"><b><span class="num">2</span>Search old images</b><span>1,898 nights of DECam (Chile) and 12 nights of ZTF (California). ZTF stacks were empty but not deep enough to tell. Three DECam frames from Sept 2015 covered the predicted path.</span></div>
 <div class="card step"><b><span class="num">3</span>Test what was found</b><span>One faint, trailed source sits on the predicted line on 3 Sept 2015. We tested it against stars, galaxies, known asteroids and planted fakes.</span></div>
</div>
<div class="grid g2" style="grid-template-columns:0.9fr 1.1fr;margin-bottom:18px">
 <div class="card"><h2>Where the orbit says LO4 must be (3 Sep 2015)</h2><img src="{img64(OUT / 'fig_2015_search_line.png')}">
  <div class="note" style="font-size:13.5px;color:var(--ink)">Each blue dot is where LO4 would have been under one of 400 orbits that fit the 2026 observations. They form a line about 0.7″ wide and 4′ long, entirely on this detector. Only two sources lie on it: a star that is in deep catalogues, and the candidate.</div>
  <div class="note" style="font-size:13.5px;color:var(--ink)">Why it matters: the 2026 orbit was fitted to 112 days of data. Finding LO4 where that orbit predicts, 11 years earlier, would test the orbit that every claim about this asteroid rests on.</div></div>
 <div class="card"><h2>The candidate up close</h2><img src="{img64(OUT / 'fig_precovery_candidate.png')}">
  <ul style="margin-top:12px">
   <li class="y">On the line: 0.37″ from it, 54″ (1.1σ) along it</li>
   <li class="y">Trail 2.47″ at the predicted angle; LO4 predicted 2.46″. Only 1 of 62 real field sources matches this well; half of planted fakes do</li>
   <li class="y">Not a star or galaxy: deep Legacy Survey images show only a galaxy 16× fainter, 0.9″ away</li>
   <li class="y">Not a known asteroid (IMCCE SkyBoT); brightness i ≈ 20.65 vs predicted 20.3–20.5</li>
   <li class="y">A miss would have counted: fakes at this depth were found 85–92% of the time</li>
   <li class="n">The confirming frame 12.6 min later missed: LO4’s spot was off the camera</li>
   <li class="y">Confirmed by others: reported on the Minor Planet Mailing List on 28 Nov (Hirosh), and measured with 2015 May and 2022 frames (Gioele; 8 positions, rms 0.08″). Our position matches theirs to 0.02″</li>
  </ul>
  <div class="verdict"><b>Verdict:</b> it is LO4. Others reported this precovery first, on 28 Nov, with more nights; our search found the same detection independently. Thread: groups.io/g/mpml, “2026 LO4: candidate 2015 DECam precoveries”.</div>
 </div>
</div>
<div class="grid g2" style="margin-bottom:18px">
 <div class="card"><h2>Prediction: where to recover it (morning twilight)</h2>
  <table><tr><th>Date (0h UTC)</th><th>RA</th><th>Dec</th><th>V</th><th>Elong.</th><th>3σ error</th><th>Alt. at CTIO*</th></tr>{trs}</table>
  <div class="note">Geocentric J2000. Agrees with JPL Horizons to ~0.1″. *LO4’s altitude when the Sun is 12° below the horizon, Cerro Tololo. Full 5-day table: lo4_recovery_ephemeris_2026-12_2027-05.csv. Next window: Mar–Jun 2028.</div>
 </div>
 <div class="card"><h2>Pre-registered tests (made 2 Dec 2026)</h2>
  <ul class="pre">{pre_html}</ul>
  <div class="note">Full list with pass/fail criteria: lo4_preregistered_predictions.csv. P2 is the decisive one for the 2015 candidate: recovery should shrink the 2015 uncertainty from ±49″ to about ±7–13″ (1σ).</div>
 </div>
</div>
<div class="card who"><h2>Next steps and who to contact</h2>
 <ul>
  <li class="d"><b>The discovery team (Sheppard et al.).</b> Share our independent analysis, ask how they would like it framed, and point them to the mailing-list precovery thread.</li>
  <li class="d"><b>Minor Planet Center.</b> The archival positions are Gioele’s measurements; reporting them belongs to the authors of the mailing-list thread.</li>
  <li class="d"><b>Recovery, Jan–Apr 2027.</b> Chile is best: about 30° altitude at nautical twilight, V ≈ 20.6–21.0. The discovery team, who followed LO4 up with Magellan, LCO and Faulkes, is best placed to do it.</li>
  <li class="d"><b>Watch the MPC and JPL for new LO4 observations</b> (e.g. from Rubin’s twilight observations, which report to the MPC automatically). When the orbit updates, rerun step 15 of the kit to score P2.</li>
 </ul>
</div>
<div class="foot">Data: NSF NOIRLab Astro Data Archive (DECam, proposal 2015B-0314); ZTF via NASA/IPAC IRSA; Legacy Surveys DR10; JPL Small-Body Database and Horizons; IMCCE SkyBoT. Analysis: REBOUND (IAS15) with DE421 planets, photutils, astropy. The 2015 and 2022 precoveries were first reported on the Minor Planet Mailing List (Hirosh, Gioele; 28 Nov 2026).</div>
</div></body></html>"""
(OUT / 'lo4_precovery_and_predictions.html').write_text(H)
try:
    from playwright.sync_api import sync_playwright
    import shutil
    exe = next((shutil.which(b) for b in ('google-chrome', 'chromium', 'chromium-browser') if shutil.which(b)), None)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 900}, device_scale_factor=2)
        pg.goto((OUT / 'lo4_precovery_and_predictions.html').as_uri()); pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / 'lo4_precovery_and_predictions.png'), full_page=True)
        h = pg.evaluate('document.body.scrollHeight'); pg.pdf(path=str(OUT / 'lo4_precovery_and_predictions.pdf'), width='1200px', height=f'{h+2}px', print_background=True)
        b.close()
    print('wrote lo4_precovery_and_predictions .html .png .pdf')
except Exception as ex:
    print('wrote the .html; PNG/PDF need Playwright and Chrome/Chromium:', type(ex).__name__, ex)

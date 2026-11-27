# Problem statement: a Rubin-era census of the planets' co-orbital companions

*Drafted 2026-11-20 after a broad literature, preprint and social-media search (Exa agent and searches, X).*

## 1. Domain in one paragraph

A **co-orbital** is a small body in 1:1 mean-motion resonance with a planet: it shares the planet's orbital period.
Its planet-relative mean longitude φ = λ − λ_p **librates** instead of circulating. The resonance has four classic
states:
- **L4 or L5 Trojan (tadpole):** φ librates about ±60°.
- **Horseshoe (HS):** φ librates about 180°, enclosing both L4 and L5.
- **Quasi-satellite (QS):** φ librates about 0°, so the body appears to circle the planet without being bound to it.
- **Compound or jumping states:** combinations of the above.

Retrograde bodies can also be co-orbital, in the 1:−1 resonance. Co-orbitals are probes of capture and
planet-migration history, lunar ejecta (Kamoʻoalewa), and Earth-impact hazard (Venus co-orbitals). They are also
the lowest-Δv mission targets.

## 2. State of the art (what is already known)

| Planet | Known co-orbitals (latest census) | Latest systematic census |
|---|---|---|
| Mercury | none | — |
| Venus | 21, all transient (Carruba et al. 2024; 2025 TV10, 2026) | Pan & Gallardo 2025 (data from July 2024) plus single-object notes |
| Earth | 67 currently co-orbital in Alessi & Jedicke 2026, including atypical L5 tadpoles 2005 UH6 and 2005 QQ87 and the L4 candidate 2024 JR16 | Alessi & Jedicke, *Icarus* 2026 (JPL data from **19 Nov 2025**); Fenucci et al. 2026 (low *e* and *i* only, NEOCC data from Jan 2026) |
| Mars | 48–54 (Eureka family; 2023 FW14 is the second L4) | Pan & Gallardo (July 2024); Christou et al. 2025 (AstDyS, Sep 2024) |
| Saturn | 4 transient (2019 UO14 L4; 1999 RG33; 2001 BL41; 2017 SV13) | Pan & Gallardo (July 2024) |
| Uranus | 8 transient, of which L4 Trojans 2011 QF99 and 2014 YX49. **No L5 Trojan known** | Pan & Gallardo (July 2024) |
| Neptune | about 38 (Trojans plus others); new Rubin L5 Trojans 2025 MH348 and 2025 NN80; Jongma's L4 Trojan A108661 (Nov 2026) | Pan & Gallardo (July 2024); Jongma 2026 (Neptune L4 only) |
| Retrograde (1:−1), any planet except Jupiter | **No secure case.** Candidates only: 2006 RJ2, 2017 SV13 and 2005 TJ50 for Saturn (Li et al. 2018/2019) | Li, Huang & Gong, A&A 2019 (data from April 2019) |

There is **no operational classifier** that runs a continuously maintained N-body classification of resonant angles:
- MPC, Rubin Prompt Processing, ESA NEOCC and Sormano classify by orbital elements only.
- MPC's Earth, Mars and Uranus Trojan lists require long-term integrations, and its **Uranus list is empty**.

## 3. The gap

The last whole-Solar-System dynamical census used orbits from **July 2024**.

Since then, the discovery pool has changed:
- Rubin's Science Validation and early surveys delivered **more than 11,000 new objects** (MPC, April 2026). These
  include 380 TNOs, centaurs, NEOs and three Neptune Trojans.
- The **LSST** survey itself started in June/July 2026.
- Many older objects gained precoveries and multi-opposition arcs.

As of 20 Nov 2026, the JPL catalogue holds about 2,400 objects inside the co-orbital zones of Venus to Neptune.
About 430 of them were first observed after July 2024, and 26 are retrograde. Single-object papers (Carruba;
de la Fuente Marcos; Jongma) pick off individual objects, but nobody has re-run the census on the post-Rubin
catalogue.

## 4. Questions

- **Q1. Census update.** Which objects in the November-2026 catalogue are currently co-orbital with each planet
  (Venus to Neptune), and which of these were never reported as co-orbital?
- **Q2. Missing classes.** Does the updated catalogue contain any of the classes still missing:
  - a Uranus L5 Trojan;
  - a second Saturn Trojan, or a Saturn quasi-satellite;
  - a secure retrograde (1:−1) co-orbital of Saturn, Uranus or Neptune;
  - a Venus horseshoe (none known per Carruba et al. 2026)?
- **Q3. Population change.** How did the Rubin era change the population counts and the L4/L5 ratios? Do new
  objects follow known families, such as the Eureka family at Mars L5?

## 5. Approach

1. **Candidate pool.**
   - Take every JPL SBDB object with *a* inside each planet's maximum resonance width, prograde and retrograde.
   - Use JPL orbits plus the MPC orbit as an independent second solution.
2. **Screen.**
   - Integrate each nominal orbit with REBOUND (MERCURIUS) for ±(5–10) libration periods with all planets. For
     Saturn to Neptune, fold the inner planets into the Sun.
   - Classify φ in sliding windows at two scales: about 2.5 libration periods, and about 1 period to catch short
     episodes.
   - A state requires at least two turning points of the smoothed φ.
3. **Verification ladder.** Applied to every object that would be new:
   1. 100–300 clones drawn from the full JPL covariance matrix. The current state must hold in at least 90% of
      clones.
   2. A second integrator (IAS15) on nominal orbits.
   3. The MPC orbit solution as a second, independent orbit.
   4. Orbit-quality cuts: condition code ≤ 5 and an arc of at least one opposition. Single-opposition objects are
      reported only as candidates.
   5. Robustness to step size and to window length.
4. **Controls.**
   - Positive controls: every co-orbital in Pan & Gallardo 2025 and Alessi & Jedicke 2026 must be recovered. Report
     the recovery rate.
   - Negative controls: objects in the zone with circulating φ; plus a shifted-epoch test, where planets are taken
     from a wrong epoch and libration should vanish.
5. **Novelty check for each object that would be new.**
   - Search ADS/arXiv, RNAAS, the MPC lists, Wikipedia and Johnston's archive.
   - Search **X and other social media**, and the Minor Planets mailing list where it is public.
   - Repeat the check immediately before publishing.

## 6. Early results (pipeline shake-down, 20 Nov 2026)

- **Positive controls:**
  - 2011 QF99: L4 in 60/60 clones.
  - 2014 YX49: L4 in 60/60 clones, in the current state since about −40 kyr, which agrees with the literature
    (about −60 kyr).
- **Known failure mode:** Crantor's short horseshoe/quasi-satellite episodes are missed at 15-kyr windows, so the
  multi-scale pass is needed.
- **Pilot candidates rejected by the clone ladder:**
  - **2023 UV10** looked like L5 in a 4-kyr pilot. With 300 clones it is a horseshoe (HS) in 100% of them, and
    Pan & Gallardo already list it as a jumping co-orbital.
  - **2021 DB17** looked like L4 in the pilot. With 300 clones it circulates; it is not co-orbital.

## 7. What would count as a result

- **Minimum:** at least one object, never before reported as co-orbital, that is co-orbital in at least 90% of
  covariance clones under both orbit solutions, with condition code ≤ 5. The headline value grows if it fills a
  missing class (Q2).
- **Census paper:** the full November-2026 list, the recovery rate of known objects, new members, the effect of
  Rubin on the counts, and a public, re-runnable pipeline.
- **Explicitly not enough:** recovering known objects, or reporting short-arc candidates as discoveries.

## 8. Risks

- **Competition.** Carruba et al. publish single-object notes within weeks of discovery; de la Fuente Marcos does
  too; independent AI-assisted researchers (Jongma, Cerati) are active on Neptune Trojans.
  - Mitigation: speed, breadth (all planets plus retrograde), and a novelty re-check immediately before release.
- **Orbit quality.** Many Rubin objects are single-opposition.
  - Mitigation: report them as candidates with clone fractions, never as confirmed.
- **Classification ambiguity.** Different groups label the same orbit differently (for example "jumping" versus
  HS).
  - Mitigation: publish the φ(t) plots and the clone fractions, not just labels.

## Key references

- Pan & Gallardo 2025, *CMDA*, arXiv:2410.20015.
- Alessi & Jedicke 2026, *Icarus* 455, 117109, arXiv:2604.13296.
- Fenucci et al. 2026, arXiv:2605.27683.
- Carruba et al. 2024, *RNAAS* 8, 213.
- Carruba, Sfair & Winter 2026, *A&A* (2025 TV10), arXiv:2601.21554.
- Carruba et al. 2026, *CMDA* (ZLK co-orbitals).
- de la Fuente Marcos & de la Fuente Marcos 2025, *RNAAS* 9, 235 (2025 PN7).
- Hui et al. 2024 (2019 UO14), arXiv:2409.19725.
- Schwamb et al. 2026, *ApJL* 1010, L36.
- Jongma 2026, arXiv:2611.16046.
- Cerati 2026, arXiv:2611.14330.
- Li, Huang & Gong 2019, *A&A* 630, A60.
- Li et al. 2018, *A&A* (Saturn 1:−1 candidates).
- Christou et al. 2025, *A&A* (Mars Trojan clusters).
- Ding et al. 2023, *MNRAS* 526, 600.
- Rubin Observatory press release, 2 Apr 2026.

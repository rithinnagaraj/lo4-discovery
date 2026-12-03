Rebuilds ../executive_summary_LO4_2026-12-02.pdf. Needs reportlab and the DejaVu fonts (set DEJAVU_DIR if they are not in /usr/share/fonts/truetype/dejavu/).
  cd docs/build_summary && python build_summary.py
It reads figures 4-6 and the prediction tables from ../../lo4_reproduce/outputs (run ../../lo4_reproduce/run_offline.sh first).
f_*.png are the dynamics figures (1-3, 7-9), made by ../../coorb/make_lo4_figs.py and copied from the 25 Nov 2026 summary.

build_precovery_note.py rebuilds ../lo4_2015_precovery_candidate.pdf the same way:  python build_precovery_note.py

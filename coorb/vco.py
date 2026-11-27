import json, urllib.request, urllib.parse
L = ["2001 CK32","2002 VE68","2012 XE133","2013 ND15","2015 WZ12","2020 BT2","2020 SV5","2022 BL5","2022 CD","2020 CL1","2021 XA1","2020 QU5","2020 SB","2024 AF6","2023 BB1","2022 UA13","2014 JU15","2019 HH3","2021 XO3","2025 TV10","2026 LO4"]
for d in L:
    try:
        j = json.load(urllib.request.urlopen('https://ssd-api.jpl.nasa.gov/sbdb.api?'+urllib.parse.urlencode({'sstr':d,'phys-par':1}),timeout=60))
        el = {e['name']:e['value'] for e in j['orbit']['elements']}; H=[p['value'] for p in j.get('phys_par',[]) if p['name']=='H']
        print(f"{d:12s} e={float(el['e']):.3f} a={float(el['a']):.4f} i={float(el['i']):5.1f} Q={float(el['ad']):.3f} H={H[0] if H else None} cc={j['orbit']['condition_code']} arc={j['orbit']['data_arc']}")
    except Exception as ex: print(d, 'ERR', ex)

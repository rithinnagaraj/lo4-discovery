import urllib.request, urllib.parse, sys
p = {'format':'text','COMMAND':"'DES=2026 LO4;'",'EPHEM_TYPE':'OBSERVER','CENTER':"'500@399'",
     'START_TIME':"'2026-11-20'",'STOP_TIME':"'2028-12-31'",'STEP_SIZE':"'10 d'",'QUANTITIES':"'1,9,23,36'",'OBJ_DATA':'NO'}
t = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(p), timeout=120).read().decode()
open('/home/rithin_nagaraj/coorb/lo4_eph.txt','w').write(t)
s = t.split('$$SOE')[1].split('$$EOE')[0] if '$$SOE' in t else t[:2000]
print(t.split('$$SOE')[0][-600:]); print(s)

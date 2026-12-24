#!/usr/bin/env python3
"""Rezept-Werkzeug für die Fitness-Tracker-App.

Nährwerte werden NICHT geschätzt, sondern aus der Tabelle N berechnet (pro 100 g).
  python3 tools/rezepte.py list              -> vorhandene Rezepte (Name, Kategorie, kcal, Protein)
  python3 tools/rezepte.py add neue.json     -> berechnet Nährwerte, hängt Rezepte an LIB in index.html an,
                                                setzt "added" auf heute und erhöht APP_V und den Cache in sw.js

Format von neue.json (Liste):
  [{"lib":"eindeutige-id","name":"…","cat":"Frühstück|Hauptgericht|Snack","time":20,"portions":2,"icon":"🍛",
    "ingredients":[["Tofu natur",400,"g"],["Paprikapulver edelsüß",1,"TL"]],
    "steps":["…","…"],"tip":"optional"}]
Einheiten: g, ml, Stk, EL, TL. Jede Zutat muss in N (Nährwerte) oder SP (Gewürze, 0 kcal) stehen;
neue Zutaten mit seriösen Durchschnittswerten (z. B. BLS/USDA) in N ergänzen: (kcal, Protein, g/Stk, g/EL, g/TL).
"""
import json, re, sys, datetime, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
N={
'Magerquark':(67,12),'Skyr':(63,11),'Körniger Frischkäse':(90,12),'Eier':(137,12.5,58),'Eiklar':(48,11),
'Milch 1,5 %':(47,3.4),'Haferflocken':(370,13.5),'Whey Vanille':(380,75),'Whey Schoko':(380,72),
'Vollkorntoast':(245,9,28),'Vollkornbrötchen':(250,9,60),'Burger-Brötchen':(270,9,60),'Vollkornbrot (Scheiben)':(220,7,50),
'Basmatireis':(350,8),'Vollkornnudeln':(350,13),'Vollkornspaghetti':(350,13),'Linsennudeln':(340,24),'Lasagneplatten':(350,12),
'Risottoreis':(350,7),'Milchreis':(350,7),'Mehl (Type 405)':(340,10),
'Tofu natur':(125,13),'Räuchertofu':(160,17),'Sojaschnetzel (trocken)':(340,50),'Sojagranulat (trocken)':(340,50),
'Veggie-Hack':(180,18),'Veggie-Schnitzel':(210,16,90),'Veggie-Nuggets':(230,14),'Veggie-Burger-Patties':(220,17,100),
'Veggie-Gyros (Seitan)':(160,24),'Kidneybohnen (abgetropft)':(110,8),'Schwarze Bohnen (abgetropft)':(110,8),
'Kichererbsen (abgetropft)':(125,7),'Edamame (TK, geschält)':(125,11.5),'Mais (abgetropft)':(80,3),'Erbsen (TK)':(75,5.5),
'Paprika':(30,1,160),'Zwiebel':(32,1.2,80),'Rote Zwiebel':(32,1.2,80),'Knoblauchzehen':(0,0,4),'Zucchini':(19,1.6,250),
'Brokkoli':(34,3),'Asia-Gemüse (TK)':(30,1.8),'Blattspinat (TK)':(23,2.9),'Tomaten':(18,0.9,100),'Cherrytomaten':(20,1),
'Champignons':(22,3),'Möhren':(37,1,80),'Gurke':(13,0.6),'Salat':(15,1.3),'Frühlingszwiebeln':(30,1.8,15),
'Passierte Tomaten':(35,1.4),'Tomatenmark':(80,4,None,15),'Kokosmilch light':(70,0.7),'Kochcreme 7 %':(100,3),
'Frischkäse light':(120,9),'Reibekäse light':(260,30),'Mozzarella light':(160,19,125),'Parmesan':(390,33),
'Pesto grün':(480,5),'Olivenöl':(884,0,None,10,5),'Rapsöl':(884,0,None,10,5),'Sesamöl':(884,0,None,10,5),
'Sojasauce':(60,8,None,15,5),'Teriyaki-Sauce':(120,4,None,18,6),'Sweet-Chili-Sauce':(220,0.5,None,18,6),
'BBQ-Sauce':(150,1,None,18,6),'Honig':(330,0.3,None,20,8),'Ahornsirup':(260,0,None,20,7),
'Tortilla-Wraps':(310,8.5,62),'Dürüm-Fladen':(300,9,90),'Banane':(95,1.1,120),'Beeren (TK)':(45,1),'Apfel':(55,0.3,150),
'Kakao (entölt)':(360,20,None,7,3),'Speisestärke':(350,0.4,None,10,4),'Zartbitterschokolade':(560,9),'Popcornmais':(375,12),
'Kartoffeln':(70,2),'Süßkartoffeln':(86,1.6),'Erdnussbutter':(600,25,None,16,6),'Limette':(30,0.5,50),
'Zitronensaft':(25,0.4,None,10,5),'Gemüsebrühe':(2,0.1),'Butterkekse':(450,7,5),'Speisestärke ':(350,0.4,None,10,4),
}
SP={'Paprikapulver edelsüß','Paprikapulver geräuchert','Knoblauchpulver','Zwiebelpulver','Oregano','Basilikum','Petersilie',
'Schnittlauch','Currypulver','Ingwer (frisch)','Zimt','Backpulver','Chiliflocken (optional)','Sriracha (optional)','Kurkuma (optional)',
'Süßstoff (optional)','Vanillearoma','Muskat','Senf (optional)','Essig','Salz & Pfeffer'}
def macro(name,amt,unit):
    if name in SP: return 0,0
    v=N[name]; k,p=v[0],v[1]
    if unit in('g','ml'): g=amt
    elif unit=='Stk': g=amt*v[2]
    elif unit=='EL': g=amt*(v[3] if len(v)>3 and v[3] else 15)
    elif unit=='TL': g=amt*(v[4] if len(v)>4 and v[4] else 5)
    else: raise Exception(unit)
    return k*g/100,p*g/100

def load_html():
    return (ROOT / 'index.html').read_text()
def get_lib(h):
    s = h.index('const LIB = ') + len('const LIB = '); e = h.index(';\n', s)
    return json.loads(h[s:e].replace('<\\/', '</')), s, e
def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'
    h = load_html(); lib, s, e = get_lib(h)
    if cmd == 'list':
        for x in lib: print(f"{x['lib']:16} {x['cat']:12} {x['kcal']:4} kcal {x['protein']:3} g  {x['name']}")
        print(len(lib), 'Rezepte'); return
    if cmd != 'add': sys.exit(__doc__)
    new = json.load(open(sys.argv[2])); ids = {x['lib'] for x in lib}; names = {x['name'].lower() for x in lib}
    today = datetime.date.today().isoformat()
    for r in new:
        assert r['lib'] not in ids and r['name'].lower() not in names, 'Doppelt: ' + r['name']
        assert r['cat'] in ('Frühstück', 'Hauptgericht', 'Snack'), r['cat']
        K = P = 0; ings = []
        for n, a, u in r['ingredients']:
            if n not in N and n not in SP: sys.exit(f'Unbekannte Zutat: {n!r} – bitte in N oder SP ergänzen')
            k, p = macro(n, a, u); K += k; P += p; ings.append({'name': n, 'amount': a, 'unit': u})
        x = {'lib': r['lib'], 'name': r['name'], 'cat': r['cat'], 'time': r['time'], 'portions': r['portions'],
             'kcal': round(K / r['portions']), 'protein': round(P / r['portions']), 'ingredients': ings,
             'steps': r['steps'], 'icon': r['icon'], 'added': today}
        if r.get('tip'): x['tip'] = r['tip']
        lib.append(x); ids.add(x['lib']); names.add(x['name'].lower())
        print(f"+ {x['cat']:12} {x['kcal']:4} kcal {x['protein']:3} g  {x['time']:3} min  {x['name']}")
    h = h[:s] + json.dumps(lib, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + h[e:]
    h = re.sub(r"const APP_V = '[^']+';", f"const APP_V = '{today}.{datetime.datetime.now():%H%M}';", h, count=1)
    (ROOT / 'index.html').write_text(h)
    sw = (ROOT / 'sw.js').read_text(); sw = re.sub(r"const CACHE = 'ft-v(\d+)';", lambda m: f"const CACHE = 'ft-v{int(m.group(1)) + 1}';", sw)
    (ROOT / 'sw.js').write_text(sw)
    print(len(lib), 'Rezepte gesamt')
if __name__ == '__main__': main()

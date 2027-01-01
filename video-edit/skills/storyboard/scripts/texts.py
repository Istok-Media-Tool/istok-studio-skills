"""The page's own words (everything Claude doesn't write into shots.json), in the language of the script.

set_lang("sr")                     Serbian is built in, English is the source
set_lang("it", {"Needs": ...})     any other language: "translations" in shots.json
tr("Needs")                        -> "Potrebno"; what has no translation is kept in MISSING
"""
import re

SR = {
 "W": "PRIČA", "TWIST": "OBRT", "V": "VIZUAL", "DO": "RADNJA", "PROOF": "DOKAZ", "ON SCREEN": "NA EKRANU", "GRAPHIC": "GRAFIKA",
 "Needs": "Potrebno", "Talk about": "Pričajte o", "In the edit, not filmed": "U montaži, ne snima se", "Before the shoot": "Pre snimanja",
 "Scenario": "Scenario", "Storyboard": "Storyboard", "Shoot plan": "Plan snimanja", "Lists": "Liste", "Prep": "Priprema",
 "Planned attention": "Planirana pažnja", "story": "priča", "visual": "vizual", "both": "oba", "skip line": "linija odustajanja",
 "attention curve": "kriva pažnje",
 "Floor plan seen from above": "Tlocrt, pogled odozgo", "Top-down setup seen from the side": "Snimanje odozgo, gledano sa strane",
 "Your hands and the object, over the table - the close-up is only of them.": "Tvoje ruke i predmet, iznad stola. U krupnom planu su samo oni.",
 "A small table with the props, inside the picture, in the order they appear.": "Stočić sa rekvizitima, u kadru, poređanim redom kojim se pojavljuju.",
 "COB light turned AWAY from you, into the white wall behind the phone. The whole wall lights you: big and soft.": "COB svetlo okrenuto OD tebe, u beli zid iza telefona. Ceo zid te osvetljava: veliko i meko svetlo.",
 "COB light pointing straight UP at a white ceiling, a little in front of you. The ceiling becomes the light.": "COB svetlo okrenuto pravo GORE, u beli plafon, malo ispred tebe. Plafon postaje svetlo.",
 "COB light with a softbox, 45° in front of you, pointing at you (no white wall needed).": "COB svetlo sa softboksom, 45° ispred tebe, okrenuto ka tebi (beli zid nije potreban).",
 "Optional: a backlight behind you - light on the hair, long shadows on the table.": "Po želji: svetlo iza tebe, za kosu i duge senke na stolu.",
 "A laptop / screen next to the phone mirroring the iPhone: you see yourself while filming.": "Laptop ili ekran pored telefona prikazuje sliku sa iPhone-a: vidiš sebe dok snimaš.",
 "Optional: a projector light throws leaf / window shadows on the background.": "Po želji: projektorsko svetlo baca senke lišća ili prozora na pozadinu.",
 "Soft light from the side or above - turn it until your hand throws no shadow on the table.": "Meko svetlo sa strane ili odozgo. Okreći ga dok ruka više ne baca senku na sto.",
 "Your hands work in the middle of the table; only the table and hands are in the picture.": "Ruke rade na sredini stola. U kadru su samo sto i ruke.",
 "captions go here": "ovde idu titlovi", "red = never for this": "crveno = nikad za ovo",
 "back camera": "zadnja kamera", "lock focus + exposure: hold your finger on you": "zaključaj fokus i ekspoziciju: drži prst na sebi",
 "lav mic in the shirt opening": "bubica u otvoru košulje",
 "Seen from above, to scale. Circled: you, the iPhone, the COB light, the monitor.": "Pogled odozgo, u razmeri. Zaokruženi su: ti, iPhone, COB svetlo i monitor.",
 "What you see on the iPhone": "Šta vidiš na iPhone-u", "Seen from the side": "Pogled sa strane", "Seen from above · drawn to scale": "Pogled odozgo · u razmeri",
 "white wall": "beli zid", "big hands, bent face": "velike ruke, krivo lice", "step back and zoom 2-3×": "odmakni se i zumiraj 2-3×",
 "screen": "ekran", "mirror the iPhone": "slika sa iPhone-a", "lav mic": "bubica", "shirt colour": "u boji košulje", "no box": "bez kutije", "on the chest": "na grudima",
 "1 · One big soft light": "1 · Jedno veliko meko svetlo", "2 · Step back and zoom": "2 · Odmakni se i zumiraj", "3 · Close-ups the same way": "3 · Krupni planovi isto tako",
 "4 · See yourself while you film": "4 · Gledaj sebe dok snimaš", "5 · Hide the microphone": "5 · Sakrij mikrofon", "6 · The phone, before you press record": "6 · Telefon, pre nego što pritisneš snimanje",
 "A COB light pointed AWAY from you, at a white wall (or the white ceiling). The whole wall becomes the light: big, soft, beautiful skin and colours.": "COB svetlo okrenuto OD tebe, ka belom zidu (ili belom plafonu). Ceo zid postaje svetlo: veliko, meko, koža i boje izgledaju lepo.",
 "No white wall? Put a softbox on the COB and point it at you from 45° in front.": "Nemaš beli zid? Stavi softboks na COB i okreni ga ka sebi, 45° ispred.",
 "A small ring light or a lamp is not enough - the bigger the light source, the better.": "Malo ring svetlo ili lampa nisu dovoljni. Što je izvor svetla veći, to bolje.",
 "Optional later: a backlight behind you (hair, long shadows on the table).": "Kasnije, po želji: svetlo iza tebe (kosa, duge senke na stolu).",
 "Never the 1× (default) or the selfie camera for you - hands grow bigger than the head and everything bends.": "Sebe nikad ne snimaj na 1× ni selfi kamerom: ruke postanu veće od glave i sve se krivi.",
 "Tap 2× (or 3×) and move the phone back 2-3 m - about 3 m for the wide shot. At least 1.6×; anything less still bends.": "Pritisni 2× (ili 3×) i odmakni telefon 2-3 m, za širi kadar oko 3 m. Najmanje 1,6×, ispod toga se i dalje krivi.",
 "Camera on a tripod at your eye level. It does not move - the stillness is part of the film look.": "Kamera je na stativu, u visini očiju. Ne pomera se: mirna slika je deo filmskog izgleda.",
 "Everything smaller than ~50 cm is invisible in the wide shot - it needs its own close-up.": "Sve manje od oko 50 cm ne vidi se u širem kadru i traži svoj krupni plan.",
 "Do NOT bring the phone up to the object: the phone stays 2-3 m away and you zoom 3× (or more).": "NE prinosi telefon predmetu: telefon ostaje na 2-3 m, a ti zumiraj 3× (ili više).",
 "Film the close-ups after the wide shot, with the same light. The voice from the wide shot stays in the edit.": "Krupne planove snimi posle šireg, sa istim svetlom. Glas iz šireg kadra ostaje u montaži.",
 "The face close-up is made in the edit (zoom ≥30%), so film the wide shot in 4K.": "Krupni plan lica pravi se u montaži (zum bar 30%), zato širi kadar snimi u 4K.",
 "Mirror the iPhone to a laptop or a small wireless screen next to the camera.": "Prebaci sliku sa iPhone-a na laptop ili mali bežični ekran pored kamere.",
 "You see where you are, how high to lift a prop, and keep props out of the caption area.": "Vidiš gde si i koliko visoko da podigneš rekvizit, a da ne uđe u prostor za titlove.",
 "A lav mic on a cable (into a Rode / DJI transmitter), clipped in the opening of the shirt where a button would be.": "Bubica na kablu (u Rode ili DJI predajnik), zakačena u otvoru košulje, tamo gde bi bilo dugme.",
 "Black mic on a dark shirt, white on a light one. Never the black box clipped under your face.": "Crna bubica na tamnoj košulji, bela na svetloj. Nikad crna kutija zakačena ispod lica.",
 "Settings › Camera › Record Video: 4K at 25 fps (Europe, 50 Hz lamps) or 30 fps. Turn on Grid.": "Settings › Camera › Record Video: 4K, 25 fps (Evropa, lampe na 50 Hz) ili 30 fps. Uključi Grid.",
 "Back camera, phone vertical on the tripod, lens wiped clean, airplane mode, 30+ GB free.": "Zadnja kamera, telefon uspravno na stativu, obrisan objektiv, režim rada u avionu, bar 30 GB slobodno.",
 "Hold your finger on yourself on the screen until AE/AF LOCK appears - focus and brightness stay put.": "Drži prst na sebi na ekranu dok se ne pojavi AE/AF LOCK: fokus i osvetljenje se više ne menjaju.",
 "Record 3 s of silence before and after; the whole script 2-3 times.": "Snimi 3 s tišine pre i posle, a ceo tekst 2-3 puta.",
 "How to film it: the basics": "Kako se snima: osnove",
 "Cartoon of the setup from above": "Crtež postavke, pogled odozgo", "BACK WALL": "ZADNJI ZID", "WHITE WALL": "BELI ZID", "backlight (optional)": "svetlo iza (po želji)",
 "YOUR HANDS": "TVOJE RUKE", "YOU": "TI", "IPHONE": "IPHONE", "COB LIGHT": "COB SVETLO", "MONITOR": "MONITOR", "into the wall, not at you": "u zid, ne u tebe", "close to you": "blizu tebe",
 "Change frame {}:": "Izmeni na slici {}:", "Double-click to change this frame": "Dupli klik da izmeniš ovu sliku", "Want a frame to be different? Double-click its picture.": "Hoćeš da neka slika bude drugačija? Klikni dvaput na nju.",
 "Copied: “{}” Paste it in the chat and add what you want.": "Kopirano: „{}“ Nalepi u čet i dopiši šta hoćeš.", "Write in the chat: “{}” and what you want.": "Napiši u četu: „{}“ i šta hoćeš.",
}
SEAT = {"in the armchair": "u fotelji", "on the sofa": "na kauču", "at the table": "za stolom", "at the desk": "za radnim stolom", "standing": "stojeći", "": ""}
# sentences with a number in them
SR_RX = [
 (r"You ?(.*), facing the phone\. The background stays 1-1\.5 m behind you \(depth\)\.", lambda m: f"Ti{' ' + SEAT.get(m[1], m[1]) if m[1] else ''}, okrenuto lice ka telefonu. Pozadina je 1-1,5 m iza tebe (dubina)."),
 (r"The iPhone on a tripod, (.*)\. Zoom (.*)× \(not 1×\), (.*) m away\. It never moves\.", lambda m: f"iPhone na stativu, {'u visini očiju' if m[1] == 'eye level' else m[1]}. Zum {m[2]}× (ne 1×), na {m[3]} m. Ne pomera se."),
 (r"The iPhone on an arm, (.*) m above the table, looking straight down, zoom (.*)×\. Phone exactly level\.", lambda m: f"iPhone na kraku, {m[1]} m iznad stola, gleda pravo nadole, zum {m[2]}×. Telefon je potpuno vodoravan."),
 (r"picture ≈ (.*) m wide", lambda m: f"kadar ≈ {m[1]} m širine"),
 (r"tap (.*)×", lambda m: f"pritisni {m[1]}×"), (r"iPhone zoom (.*)×", lambda m: f"iPhone zum {m[1]}×"), (r"tripod · zoom (.*)×", lambda m: f"stativ · zum {m[1]}×"),
 (r"iPhone screen, zoom (.*)x", lambda m: f"ekran iPhone-a, zum {m[1]}x"),
 (r"skip line (\S+)", lambda m: f"linija odustajanja {m[1]}"), (r"lowest (\S+)", lambda m: f"najniže {m[1]}"),
 (r"(\d+) lifts \((\d+) story · (\d+) visual · (\d+) both\) · a big lift every (.*) s · lowest attention (.*)", lambda m: f"Liftova: {m[1]} (priča {m[2]} · vizual {m[3]} · oba {m[4]}) · veliki lift na svakih {m[5]} s · najniža pažnja {m[6]}"),
]
# the sentences with numbers, as a pattern to translate: {} stands for what changes
TEMPLATES = ["You {}, facing the phone. The background stays 1-1.5 m behind you (depth).", "The iPhone on a tripod, {}. Zoom {}× (not 1×), {} m away. It never moves.",
 "The iPhone on an arm, {} m above the table, looking straight down, zoom {}×. Phone exactly level.", "picture ≈ {} m wide", "tap {}×", "iPhone zoom {}×", "tripod · zoom {}×",
 "iPhone screen, zoom {}x", "skip line {}", "lowest {}", "{} lifts ({} story · {} visual · {} both) · a big lift every {} s · lowest attention {}"]

LANG, EXTRA, MISSING = "en", {}, []
OWN = {**{k: re.compile("^" + re.escape(k).replace(r"\{\}", "(.*)") + "$") for k in TEMPLATES}}

def guess(text):
    """sr when the spoken lines are Serbian in Latin script; anything else has to be said with "lang"."""
    if re.search(r"[čćžšđ]", text, re.I): return "sr"
    w = re.findall(r"[a-z']+", text.lower())
    return "en" if not w or sum(x in {"the", "a", "is", "to", "of", "and", "you", "it", "this", "in"} for x in w) / len(w) > .12 else None

def set_lang(lang, extra=None):
    global LANG, EXTRA
    LANG, EXTRA = lang, extra or {}; MISSING.clear()

def tr(s):
    s = str(s)
    if LANG == "en": return s
    if s in EXTRA: return EXTRA[s]
    if LANG == "sr":
        if s in SR: return SR[s]
        for rx, f in SR_RX:
            m = re.fullmatch(rx, s)
            if m: return f(m)
        return s
    if s in SR:
        if s not in MISSING: MISSING.append(s)
        return s
    for k, rx in OWN.items():
        m = rx.match(s)
        if m:
            if k in EXTRA: return EXTRA[k].format(*m.groups())
            if k not in MISSING: MISSING.append(k)
            return s
    return s

"""Sample Cairo Metro data for the route finder.

The station names and their order match the real network: Line 1 (Helwan to
New El-Marg), Line 2 (Shubra El-Kheima to El-Mounib) and Line 3 (Adly Mansour
to Rod El Farag Corridor / Cairo University, which splits at Kit Kat).

Travel times are rough averages for a class project. They are NOT official
timetables. Treat every minute in this file as an estimate.
"""

# One entry per track segment. Line 3 is listed three times because it has a
# trunk plus two branches; the trunk and each branch share the "Kit Kat" node,
# so a train can be modelled as running through it.
LINES = [
    {
        "name": "Line 1",
        "stations": [
            "Helwan",
            "Ain Helwan",
            "Capital University",
            "Wadi Hof",
            "Hadayek Helwan",
            "El-Maasara",
            "Tora El-Asmant",
            "Kozzika",
            "Tora El-Balad",
            "Sakanat El-Maadi",
            "Maadi",
            "Hadayek El-Maadi",
            "Dar El-Salam",
            "El-Zahraa",
            "Mar Girgis",
            "El-Malek El-Saleh",
            "Al-Sayeda Zeinab",
            "Saad Zaghloul",
            "Sadat",
            "Nasser",
            "Orabi",
            "Al-Shohadaa",
            "Ghamra",
            "El-Demerdash",
            "Manshiet El-Sadr",
            "Kobri El-Qobba",
            "Hammamat El-Qobba",
            "Saray El-Qobba",
            "Hadayeq El-Zaitoun",
            "Helmeyet El-Zaitoun",
            "El-Matareyya",
            "Ain Shams",
            "Ezbet El-Nakhl",
            "El-Marg",
            "New El-Marg",
        ],
    },
    {
        "name": "Line 2",
        "stations": [
            "Shubra El-Kheima",
            "Kolleyyet El-Zeraa",
            "Mezallat",
            "Khalafawy",
            "St. Teresa",
            "Road El-Farag",
            "Masarra",
            "Al-Shohadaa",
            "Attaba",
            "Mohamed Naguib",
            "Sadat",
            "Opera",
            "Dokki",
            "El Bohoth",
            "Cairo University",
            "Faisal",
            "El Giza",
            "Omm El-Masryeen",
            "Sakiat Mekky",
            "El-Mounib",
        ],
    },
    {
        # Line 3 trunk: Adly Mansour down to Kit Kat.
        "name": "Line 3",
        "stations": [
            "Adly Mansour",
            "El Haykestep",
            "Omar Ibn El-Khattab",
            "Qobaa",
            "Hesham Barakat",
            "El-Nozha",
            "Nadi El-Shams",
            "Alf Maskan",
            "Heliopolis Square",
            "Haroun",
            "Al-Ahram",
            "Koleyet El-Banat",
            "Stadium",
            "Fair Zone",
            "Abbassia",
            "Abdou Pasha",
            "El Geish",
            "Bab El Shaaria",
            "Attaba",
            "Nasser",
            "Maspero",
            "Safaa Hegazy",
            "Kit Kat",
        ],
    },
    {
        # Line 3 branch to the north-west (Rod El Farag corridor).
        "name": "Line 3",
        "stations": [
            "Kit Kat",
            "Sudan",
            "Imbaba",
            "El-Bohy",
            "El-Qawmia",
            "Ring Road",
            "Rod El Farag Corridor",
        ],
    },
    {
        # Line 3 branch to Cairo University.
        "name": "Line 3",
        "stations": [
            "Kit Kat",
            "Tawfikia",
            "Wadi El Nile",
            "Gamet El Dowal",
            "Boulak El Dakrour",
            "Cairo University",
        ],
    },
]

# Minutes between two neighbouring stations. Anything not listed uses the
# default. The longer hops are the Nile crossings and the outer suburbs.
DEFAULT_HOP_MINUTES = 2

HOP_MINUTES = {
    frozenset(("Ain Helwan", "Capital University")): 3,
    frozenset(("Wadi Hof", "Hadayek Helwan")): 3,
    frozenset(("Ain Shams", "El-Matareyya")): 3,
    frozenset(("Ezbet El-Nakhl", "Ain Shams")): 3,
    frozenset(("El-Marg", "Ezbet El-Nakhl")): 3,
    frozenset(("New El-Marg", "El-Marg")): 3,
    frozenset(("Shubra El-Kheima", "Kolleyyet El-Zeraa")): 3,
    frozenset(("El Giza", "Omm El-Masryeen")): 3,
    frozenset(("Opera", "Dokki")): 4,          # Nile crossing
    frozenset(("Kit Kat", "Sudan")): 4,        # Nile crossing
    frozenset(("Kit Kat", "Tawfikia")): 3,
    frozenset(("Nasser", "Maspero")): 3,
    frozenset(("Maspero", "Safaa Hegazy")): 3,
    frozenset(("Boulak El Dakrour", "Cairo University")): 3,
    frozenset(("Adly Mansour", "El Haykestep")): 3,
    frozenset(("Ring Road", "Rod El Farag Corridor")): 3,
}

# Walking + waiting time when you change line at an interchange.
TRANSFER_MINUTES = 4

# Spellings people actually type, mapped to the name used in LINES above.
# Keys are normalised with normalise_name() before lookup.
ALIASES = {
    "tahrir": "Sadat",
    "el tahrir": "Sadat",
    "el sadat": "Sadat",
    "ramses": "Al-Shohadaa",
    "shohada": "Al-Shohadaa",
    "shohadaa": "Al-Shohadaa",
    "ataba": "Attaba",
    "el ataba": "Attaba",
    "gamal abdel nasser": "Nasser",
    "gamal abd el nasser": "Nasser",
    "abdel nasser": "Nasser",
    "moneeb": "El-Mounib",
    "mounib": "El-Mounib",
    "giza": "El Giza",
    "el gize": "El Giza",
    "bohooth": "El Bohoth",
    "bohoth": "El Bohoth",
    "heliopolis": "Heliopolis Square",
    "fair ground": "Fair Zone",
    "ard el maared": "Fair Zone",
    "stadium": "Stadium",
    "el estad": "Stadium",
    "marg": "El-Marg",
    "new marg": "New El-Marg",
    "kitkat": "Kit Kat",
    "kit kat": "Kit Kat",
    "cairo uni": "Cairo University",
    "university": "Cairo University",
}


def normalise_name(name):
    """Lower-case a station name and drop punctuation and a leading el/al."""
    text = name.lower().replace("-", " ").replace("_", " ").replace(".", " ")
    text = " ".join(text.split())
    for prefix in ("el ", "al ", "el-"):
        if text.startswith(prefix):
            text = text[len(prefix):]
            break
    return text.strip()


def all_station_names():
    """Every station name in the network, once each, in line order."""
    seen = []
    for line in LINES:
        for station in line["stations"]:
            if station not in seen:
                seen.append(station)
    return seen


def line_names_for_station(station):
    """Which lines call at a station, e.g. ['Line 1', 'Line 2']."""
    names = []
    for line in LINES:
        if station in line["stations"] and line["name"] not in names:
            names.append(line["name"])
    return names

"""Controlled, German-labelled filter and subject vocabularies (V7).

Identifiers denote concepts, labels are presentation text. Alias equivalence is
not a unit conversion and animal parenthood is deliberately one-way.
"""

TOPICS = {
    'fertilisation': 'Düngung und Nährstoffe',
    'plant_protection': 'Pflanzenschutz',
    'mowing': 'Mahd und Schnitt',
    'grazing': 'Beweidung',
    'livestock_husbandry': 'Tierhaltung und Tierbesatz',
    'pond_management': 'Teiche und Fischbesatz',
    'tree_management': 'Bäume und Streuobst',
    'hedge_management': 'Hecken und Gehölze',
    'soil_management': 'Bodenbearbeitung und Bodenschutz',
    'sowing': 'Aussaat und Begrünung',
    'crop_management': 'Kulturen und Fruchtfolge',
    'grassland_management': 'Grünlanderhalt und Umbruch',
    'fallow_management': 'Brache und Stilllegung',
    'harvest_management': 'Ernte und Aufwuchsverwertung',
    'habitat_conservation': 'Lebensräume und Artenschutz',
    'water_management': 'Gewässer und Wasserhaushalt',
    'spatial_distances': 'Abstände und Abstandszonen',
    'terrain': 'Hangneigung und Höhenlage',
    'area_geometry': 'Flächen, Breiten und Längen',
    'land_use': 'Nutzungsarten und Flächenkulissen',
    'organic_farming': 'Ökologischer Landbau',
    'machinery': 'Technik und Geräte',
    'management_timing': 'Bewirtschaftungszeiten und Ruhezeiten',
    'commitment': 'Verpflichtung und Laufzeit',
    'eligibility': 'Antragsberechtigung und Betrieb',
    'applications': 'Anträge und Bewilligung',
    'documentation': 'Nachweise, Meldungen und Aufzeichnungen',
    'approvals': 'Beratung und Genehmigungen',
    'payments': 'Prämien, Beträge und Ausgaben',
    'funding_combinations': 'Kombinationen und Grundleistungen',
    'controls': 'Kontrollen und Prüfungen',
    'funding_reductions': 'Kürzungen und Förderfolgen',
    'legal_sanctions': 'Strafrechtliche Ausschlussgrenzen',
    'legal_framework': 'Rechtsgrundlagen und Begriffsbestimmungen',
    'temporal_details': 'Weitere Termine und Zeitangaben',
    'quantitative_details': 'Weitere Mengen und Anteile',
    'other': 'Weitere Originalbezüge',
}

ACTIONS = {
    'fertilise': 'Düngen', 'lime': 'Kalken', 'apply_pesticides': 'Pflanzenschutzmittel einsetzen',
    'mow': 'Mähen', 'graze': 'Beweiden', 'sow': 'Aussäen', 'harvest': 'Ernten',
    'mulch': 'Mulchen', 'remove_cuttings': 'Mähgut abfahren', 'till': 'Boden bearbeiten',
    'fallow': 'Brachlegen', 'renew_grassland': 'Grünland erneuern',
    'stock_fish': 'Fische besetzen', 'feed_animals': 'Tiere zufüttern',
    'maintain': 'Erhalten', 'plant': 'Pflanzen', 'document': 'Dokumentieren',
    'apply_for_funding': 'Förderung beantragen', 'report': 'Melden',
    'drain': 'Entwässern', 'irrigate': 'Bewässern', 'roll': 'Walzen',
}

OBJECTS = {
    'grass_strip': 'Grünstreifen', 'arable_land': 'Ackerfläche',
    'grassland': 'Grünland', 'permanent_grassland': 'Dauergrünland',
    'meadow': 'Wiese', 'pasture': 'Weidefläche', 'land_parcel': 'Maßnahmenfläche / Feldstück',
    'holding': 'Landwirtschaftlicher Betrieb', 'distance_zone': 'Abstandszone',
    'livestock': 'Tierbestand', 'pond': 'Teich', 'fish_stock': 'Fischbestand',
    'orchard_tree': 'Streuobstbaum', 'tree_stock': 'Baumbestand', 'hedge': 'Hecke / Gehölz',
    'reed_bed': 'Röhricht', 'seed_mixture': 'Saatgutmischung', 'soil': 'Boden',
    'crop_stand': 'Pflanzenbestand', 'main_crop': 'Hauptfruchtart',
    'fertiliser': 'Düngemittel', 'plant_protection_product': 'Pflanzenschutzmittel',
    'funding_application': 'Förderantrag', 'administrative_record': 'Aufzeichnung / Nachweis',
    'payment': 'Zuwendung / Zahlung', 'machine': 'Maschine / Gerät',
    'person': 'Person', 'feed': 'Futtermittel',
}

PROPERTIES = {
    'distance': 'Abstand', 'slope': 'Hangneigung', 'height': 'Höhe', 'width': 'Breite',
    'length_extent': 'Länge', 'area_size': 'Flächengröße', 'share': 'Anteil',
    'count': 'Anzahl', 'stocking_density': 'Besatzdichte', 'density_per_area': 'Anzahl je Fläche', 'amount': 'Geldbetrag',
    'date': 'Zeitpunkt', 'duration': 'Dauer', 'frequency': 'Häufigkeit', 'mass': 'Masse',
    'species_count': 'Artenzahl', 'composition': 'Zusammensetzung',
    'soil_quality': 'Ertragsmesszahl', 'growth_capability': 'Wuchseigenschaft',
    'technical_capability': 'Technische Eignung', 'circumference': 'Umfang',
}

REFERENCES = {
    'bank_top': 'Böschungsoberkante', 'water_body': 'Gewässer',
    'sea_level': 'Meeresspiegel (NN)', 'ground_level': 'Bodenoberfläche',
}

DIMENSIONS = {
    'animal_count': 'Tierzahl', 'livestock_units': 'Großvieheinheiten',
    'area': 'Fläche', 'stocking_density': 'Besatzdichte', 'date': 'Datum',
    'duration': 'Dauer', 'percentage': 'Anteil', 'length': 'Länge / Breite',
    'count': 'Anzahl', 'frequency': 'Häufigkeit', 'nutrient': 'Nährstoffmenge',
    'mass': 'Masse', 'volume': 'Volumen', 'crop_species_count': 'Zahl der Hauptfruchtarten',
    'soil_quality': 'Ertragsmesszahl', 'application_count': 'Zahl der Anträge',
    'funding_amount': 'Mindestförderbetrag', 'investment_amount': 'Investitionsbetrag',
    'distance': 'Entfernung', 'calendar_year': 'Kalenderjahr eines Vorgangs',
    'administrative_publication': 'Veröffentlichung von Förderangaben',
    'width_ratio': 'Breitenverhältnis', 'area_share': 'Flächenanteil',
    'density': 'Dichte / Aufwand je Fläche', 'grant_amount': 'Zuwendungsbetrag',
    'machine_capability': 'Technische Eignung der Maschine',
    'manure_equivalent_density': 'Wirtschaftsdünger je Fläche',
    'manure_reference_stocking': 'Tierbesatz als Bezug für Wirtschaftsdünger',
    'mass_per_area': 'Menge je Fläche', 'organism_density': 'Nützlinge je Fläche',
    'payment_threshold': 'Zahlungsgrenze', 'quantity': 'Menge',
    'species_growth_capability': 'Wuchseigenschaft der Art', 'tree_density': 'Baumdichte',
    'employee_count': 'Beschäftigtenzahl', 'feed_composition': 'Futterzusammensetzung',
    'fertilizer_composition': 'Düngemittelzusammensetzung', 'money': 'Geldbetrag',
    'nutrient_application': 'Nährstoffausbringung',
    'payment_discrepancy': 'Abweichung beim Zahlungsbetrag', 'payment_rate': 'Fördersatz',
    'payment_reduction': 'Kürzung der Zahlung', 'slope': 'Hangneigung',
    'payment_area_band': 'Flächenstaffel der Zahlung', 'payment_deduction': 'Prämienabzug',
    'planting_year': 'Pflanzjahr', 'payment_amount': 'Prämienbetrag',
    'legal_penalty_amount': 'Geldbußenschwelle für Förderausschluss',
    'legal_penalty_duration': 'Dauer einer Freiheitsstrafe als Ausschlussgrenze',
    'legal_penalty_count': 'Anzahl Tagessätze als Ausschlussgrenze',
    'control_share': 'Kontrollanteil', 'width': 'Streifenbreite',
    'canopy_share': 'Beschirmungsanteil', 'sanction_rate': 'Sanktionssatz',
    'action': 'Tätigkeiten', 'category': 'Kategorien / Merkmale',
}
DIMENSION_ALIASES = {
    'livestock_units': ['animal_equivalent'],
    'crop_species_count': ['crop_count'],
}

ANIMALS = [
    {'id': 'sheep', 'label': 'Schaf', 'aliases': ['Schaf', 'Schafe'], 'parents': []},
    {'id': 'mother_sheep', 'label': 'Mutterschaf', 'aliases': ['Mutterschaf', 'Mutterschafe', 'ewe', 'ewes'], 'parents': ['sheep']},
    {'id': 'goat', 'label': 'Ziege', 'aliases': ['Ziege', 'Ziegen'], 'parents': []},
    {'id': 'mother_goat', 'label': 'Mutterziege', 'aliases': ['Mutterziege', 'Mutterziegen'], 'parents': ['goat']},
    {'id': 'cattle', 'label': 'Rind', 'aliases': ['Rind', 'Rinder'], 'parents': []},
    {'id': 'dairy_cow', 'label': 'Milchkuh', 'aliases': ['Milchkuh', 'Milchkühe'], 'parents': ['cattle']},
    {'id': 'suckler_cow', 'label': 'Mutterkuh', 'aliases': ['Mutterkuh', 'Mutterkühe'], 'parents': ['cattle']},
    {'id': 'horse', 'label': 'Pferd', 'aliases': ['Pferd', 'Pferde'], 'parents': []},
    {'id': 'donkey', 'label': 'Esel', 'aliases': ['Esel'], 'parents': []},
    {'id': 'water_buffalo', 'label': 'Wasserbüffel', 'aliases': ['buffalo', 'Wasserbüffel', 'Wasserbueffel'], 'parents': []},
    {'id': 'camel', 'label': 'Kamelartige', 'aliases': ['Kamelartige', 'Kamelartigen'], 'parents': []},
    {'id': 'fish', 'label': 'Fisch', 'aliases': ['Fisch', 'Fische'], 'parents': []},
    {'id': 'carp', 'label': 'Karpfen', 'aliases': ['Karpfen'], 'parents': ['fish']},
    {'id': 'tench', 'label': 'Schleie', 'aliases': ['Schleie', 'Schleien'], 'parents': ['fish']},
    {'id': 'bee', 'label': 'Biene', 'aliases': ['Biene', 'Bienen'], 'parents': []},
    {'id': 'pig', 'label': 'Schwein', 'aliases': ['Schwein', 'Schweine'], 'parents': []},
]

UNITS = {
    'ha': 'ha', 'ar': 'ar', 'm2': 'm²', 'head': 'Tiere', 'rgv': 'RGV', 'gv': 'GV',
    'rgv/ha': 'RGV/ha', 'gv/ha': 'GV/ha', 'tree': 'Bäume',
    'm': 'm', 'cm': 'cm', 'mm': 'mm', 'km': 'km', 'operation': 'Betrieb',
    'percent': '%', 'cost': 'Förderfähige Kosten', 'day': 'Tage', 'week': 'Wochen',
    'month': 'Monate', 'year': 'Jahre', 'date': 'Datum', 'count': 'Stück',
    'hour': 'Stunden', 'minute': 'Minuten', 'kg/ha': 'kg/ha', 'kgN/ha': 'kg N/ha',
    't/ha': 't/ha', 'm3': 'm³', 'l': 'Liter', 'tree/ha': 'Bäume/ha',
    'head/ha': 'Tiere/ha', 'head/100m2': 'Tiere/100 m²', 'kg': 'kg', 't': 't',
    'kg/rgv': 'kg/RGV', 'g/m2': 'g/m²', 'kg/m3': 'kg/m³',
    'cut': 'Schnitte', 'event': 'Vorgänge', 'working_day': 'Arbeitstage',
    'EUR': '€', 'EMZ': 'Ertragsmesszahl (EMZ)', 'factor': 'Faktor',
    'period': 'Perioden', 'summer': 'Sommer', 'crop_species': 'Kulturarten',
    'person': 'Personen', 'calendar_year': 'Kalenderjahr', 'daily_fine_unit': 'Tagessätze',
    'kg_P2O5/ha/year': 'kg P₂O₅/ha/Jahr', 'kg_N/ha/year': 'kg N/ha/Jahr',
    'kg_N/year': 'kg N/Jahr', 'EUR/year': '€/Jahr', 'EUR/ha/year': '€/ha/Jahr',
    'EUR/ha': '€/ha', 'EUR/m2': '€/m²', 'EUR/tree': '€/Baum',
    'month_day': 'Kalendertag (ohne Jahr)',
}
UNIT_ALIASES = {
    'head': ['animal'], 'gv': ['GV', 'GVE', 'gve'], 'rgv': ['RGV', 'RGVE', 'rgve'],
    'gv/ha': ['GV/ha', 'GVE/ha', 'gve/ha'],
    'rgv/ha': ['RGV/ha', 'RGVE/ha', 'rgve/ha'],
    'm2': ['m²'], 'm3': ['m³'], 'percent': ['%'], 'EUR': ['€'],
}


def subject_vocabulary():
    def rows(values):
        return [{'id': key, 'label': label} for key, label in values.items()]
    return {'version': '1', 'topics': rows(TOPICS), 'actions': rows(ACTIONS),
            'objects': rows(OBJECTS), 'properties': rows(PROPERTIES),
            'references': rows(REFERENCES)}


def filter_vocabulary():
    return {
        'dimensions': [{'id': key, 'label': label, 'aliases': DIMENSION_ALIASES.get(key, [])}
                       for key, label in DIMENSIONS.items()],
        'animals': ANIMALS,
        'units': [{'id': key, 'label': label, 'aliases': UNIT_ALIASES.get(key, [])}
                  for key, label in UNITS.items()],
    }

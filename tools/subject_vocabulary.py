"""Authoritative controlled subject concepts and filter vocabularies (V2).

Identifiers denote concepts, labels are presentation text. Alias equivalence is
not a unit conversion and animal parenthood is deliberately one-way.
"""
from functools import lru_cache
import re
import unicodedata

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
    'electric_voltage': 'Elektrische Spannung',
    'agricultural_comparative_value': 'Landwirtschaftliche Vergleichszahl (LVZ)',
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
    {'id': 'chicken', 'label': 'Huhn', 'aliases': ['Huhn', 'Hühner', 'Huehner', 'chickens'], 'parents': []},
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
    'mg/kg': 'mg/kg',
    'cut': 'Schnitte', 'event': 'Vorgänge', 'working_day': 'Arbeitstage',
    'EUR': '€', 'EMZ': 'Ertragsmesszahl (EMZ)', 'factor': 'Faktor',
    'period': 'Perioden', 'summer': 'Sommer', 'crop_species': 'Kulturarten',
    'person': 'Personen', 'calendar_year': 'Kalenderjahr', 'daily_fine_unit': 'Tagessätze',
    'kg_P2O5/ha/year': 'kg P₂O₅/ha/Jahr', 'kg_N/ha/year': 'kg N/ha/Jahr',
    'kg_N/year': 'kg N/Jahr', 'EUR/year': '€/Jahr', 'EUR/ha/year': '€/ha/Jahr',
    'EUR/ha': '€/ha', 'EUR/m2': '€/m²', 'EUR/tree': '€/Baum',
    'month_day': 'Kalendertag (ohne Jahr)', 'species': 'Arten',
    # FAKT II 2026 uses these distinct denominators in animal-welfare rules.
    # They are source units, not aliases or automatic reciprocal conversions.
    'm2/head': 'm²/Tier', 'ha/rgv': 'ha/RGV', 'kg/m2': 'kg/m²',
    'head/m2': 'Tiere/m²', 'g/day': 'g/Tag', 'degree': '°',
    'm/1000head': 'm/1000 Tiere', '100_head': '100 Tiere',
    'V': 'V',
    # Niedersachsen GN 4 pays per hectare and individually assessed point.
    # These denominators must not be converted to a flat hectare rate.
    'point': 'Punkte', 'ha_point': '(ha × Punkt)',
    'EUR/ha_point': '€/(ha × Punkt)',
    'g': 'g',
    'count/ha': 'Stück/ha',
    # Rheinland-Pfalz uses shoots per square metre and hectares per dairy cow.
    # Preserve these source denominators without reciprocal conversions.
    'shoot/m2': 'Triebe/m²', 'ha/head': 'ha/Tier',
    # A litter and a daily irrigation depth have distinct source denominators.
    'litter': 'Würfe', 'mm/day': 'mm/Tag',
    'ha_variety': '(ha × Sorte/Art)',
    # Keep the source word Werktage distinct from existing Arbeitstage records.
    'workday': 'Werktage',
    # Historical HIAP/AGZ uses a dimensionless regional LVZ, a relative
    # interest margin and an individual contract; none is a conversion alias.
    'lvz': 'LVZ', 'percentage_point': 'Prozentpunkte',
    'contract': 'Vertrag', 'calendar_week': 'Kalenderwoche',
}
UNIT_ALIASES = {
    'head': ['animal'], '100_head': ['100 head'], 'gv': ['GV', 'GVE', 'gve'], 'rgv': ['RGV', 'RGVE', 'rgve'],
    'gv/ha': ['GV/ha', 'GVE/ha', 'gve/ha'],
    'rgv/ha': ['RGV/ha', 'RGVE/ha', 'rgve/ha'],
    'm2': ['m²'], 'm3': ['m³'], 'percent': ['%'], 'EUR': ['€'],
    'V': ['Volt'],
}


# NiB-AUM 2021 preserves quantity denominators and ordinal commitment years.
FILTER_TERM_METADATA = {}
UNITS['EUR/gv/year'] = '€/GVE/Jahr'
FILTER_TERM_METADATA[('units', 'EUR/gv/year')] = {'definition': 'Jährlicher Fördersatz für die nachgewiesene Wirtschaftsdüngermenge entsprechend einer Standard-Großvieheinheit.', 'scope_note': 'Der BV2-Satz bezieht sich auf ein Güllemengenäquivalent; keine Zahlung allein für den Tierbestand.'}
UNITS['m3/year'] = 'm³/Jahr'
FILTER_TERM_METADATA[('units', 'm3/year')] = {'definition': 'Volumen innerhalb eines Jahres.', 'scope_note': 'Jährliche Ausbringungs- oder Erzeugungsmenge; nicht automatisch Hektarbezug.'}
UNITS['gv/head'] = 'GVE/Tier'
FILTER_TERM_METADATA[('units', 'gv/head')] = {'definition': 'Umrechnungsfaktor einer in der Quelle abgegrenzten Tiergruppe in Großvieheinheiten je Tier.', 'scope_note': 'Berechnungsfaktor, weder Bestandsgröße noch Tierhaltungspflicht.'}
UNITS['m3/gv/year'] = 'm³/GVE/Jahr'
FILTER_TERM_METADATA[('units', 'm3/gv/year')] = {'definition': 'Jährlicher Standard-Wirtschaftsdüngeranfall in Kubikmetern je Großvieheinheit.', 'scope_note': 'Der Standardanfall bleibt von GVE je Tier und tatsächlich ausgebrachter Menge getrennt.'}
DIMENSIONS['commitment_year'] = 'Verpflichtungsjahr'
FILTER_TERM_METADATA[('dimensions', 'commitment_year')] = {'definition': 'Ordinale Nummer eines Jahres innerhalb der Verpflichtung oder ihrer Umstellungsphase.', 'scope_note': 'Keine Dauer und kein Kalenderjahr; zum Beispiel Umstellungsjahre 1–2 oder 3–5.'}

def filter_vocabulary():
    return {
        'dimensions': [{'id': key, 'label': label, 'aliases': DIMENSION_ALIASES.get(key, []), **FILTER_TERM_METADATA.get(('dimensions', key), {})}
                       for key, label in DIMENSIONS.items()],
        'animals': ANIMALS,
        'units': [{'id': key, 'label': label, 'aliases': UNIT_ALIASES.get(key, []), **FILTER_TERM_METADATA.get(('units', key), {})}
                  for key, label in UNITS.items()],
    }

# Recurrent activities are separate from modality, source scope and conditions.
# Neither a source mention nor a material's origin asserts the activity itself.
ACTIONS.update({
    'resow': 'Nachsäen', 'organic_management': 'Ökologisch bewirtschaften',
    'convert_grassland': 'Grünland umbrechen oder umwandeln',
    'convert_arable_to_grassland': 'Ackerland in Grünland umwandeln',
    'prune': 'Bäume oder Gehölze schneiden', 'drain_pond': 'Teich ablassen',
    'refill_pond': 'Teich bespannen', 'harvest_fish': 'Abfischen',
    'summer_dry_pond': 'Teich sömmern', 'maintain_pasture': 'Weidepflege durchführen',
    'control_problem_plants': 'Problempflanzen bekämpfen',
    'observe_rest_period': 'Bewirtschaftungsruhe einhalten',
    'retain_documents': 'Unterlagen aufbewahren', 'obtain_approval': 'Zustimmung einholen',
    'request_payment': 'Auszahlung beantragen', 'repay_funding': 'Zuwendungen zurückzahlen',
    'use_biomass': 'Aufwuchs nutzen', 'herd': 'Tiere behirten',
    'crop_diversity': 'Kulturarten diversifizieren',
})

MATERIALS = {
    'fertiliser_material': 'Düngemittel als Stoff',
    'organic_fertiliser': 'Organische Düngemittel', 'farm_manure': 'Wirtschaftsdünger',
    'solid_manure': 'Festmist', 'slurry': 'Gülle',
    'liquid_organic_fertiliser': 'Flüssige organische Düngemittel',
    'mineral_fertiliser': 'Mineralische Düngemittel',
    'chemical_synthetic_fertiliser': 'Chemisch-synthetische Düngemittel',
    'mineral_supplement': 'Mineralische Ergänzungsdünger',
    'nitrogen_fertiliser': 'Stickstoffdünger',
    'mineral_nitrogen_fertiliser': 'Mineralische Stickstoffdünger',
    'phosphate_fertiliser': 'Phosphathaltige Düngemittel',
    'sulphur_fertiliser': 'Schwefeldünger', 'lime_material': 'Kalk als Betriebsmittel',
    'sewage_sludge': 'Klärschlamm', 'poultry_manure': 'Geflügelmist',
    'digestate': 'Gärreste', 'poultry_droppings': 'Geflügelkot', 'pesticide': 'Pflanzenschutzmittel als Stoff',
    'chemical_pesticide': 'Chemische Pflanzenschutzmittel',
    'herbicide': 'Herbizide', 'fungicide_seed_treatment': 'Fungizide Saatgutbeizen',
    'rodenticide': 'Rodentizide', 'straw_hay_bales': 'Stroh- oder Heuballen',
}
METHODS = {
    'spot_treatment': 'Einzelpflanzenbehandlung', 'blanket_application': 'Flächige Behandlung',
    'shepherding': 'Hüteschafhaltung', 'penning': 'Pferchung',
    'mechanical': 'Mechanisch', 'non_mechanical': 'Nichtmechanisch',
    'thermal': 'Thermisch', 'manual': 'Handarbeit',
    'mulch_sowing': 'Mulchsaat', 'direct_sowing': 'Direktsaat',
    'inversion_tillage': 'Wendende Bodenbearbeitung',
    'loosening_tillage': 'Lockernde Bodenbearbeitung',
    'bar_mower': 'Mahd mit Balken- oder Messermähwerk',
    'double_knife_mower': 'Mahd mit Doppelmessermähwerk',
    'sectional_mowing': 'Abschnittweise Mahd',
}
EVENTS = {
    'first_mowing': 'Erster Schnitt', 'second_mowing': 'Zweiter Schnitt',
    'mowing_event': 'Mahdereignis', 'mulching': 'Mulchereignis',
    'fertilizer_application': 'Düngemittelausbringung',
    'winter_or_spring_planting': 'Winter- oder Frühjahrspflanzung',
    'first_commitment_year_start': 'Beginn des ersten Verpflichtungsjahres',
    'extension_application': 'Erweiterungsantrag', 'fish_stocking': 'Fischbesatzereignis',
    'annual_fish_harvest': 'Jährliches Abfischen', 'application': 'Antragstellung',
    'approval_event': 'Bewilligung', 'payment_event': 'Auszahlung',
    'commitment_start': 'Verpflichtungsbeginn', 'commitment_end': 'Verpflichtungsende',
    'project_completion': 'Abschluss des Vorhabens', 'sowing_event': 'Aussaatereignis',
    'planting_event': 'Pflanzereignis', 'harvest_event': 'Ernteereignis',
    'main_crop_harvest': 'Ernte der Hauptkultur', 'grant_award': 'Gewährung der Beihilfe',
    'last_renewal_period_end': 'Ende der letzten Erneuerungsperiode',
}
BASES = {
    'agricultural_area': 'Landwirtschaftlich genutzte Fläche',
    'main_fodder_area': 'Hauptfutterfläche', 'arable_area': 'Ackerfläche als Bezugsbasis',
    'permanent_grassland_area': 'Dauergrünlandfläche als Bezugsbasis',
    'grazing_area': 'Beweidete Fläche als Bezugsbasis',
    'eligible_pond_area': 'Förderfähige Teichfläche',
    'land_use_parcel': 'Nutzungsschlag als Bezugsbasis',
    'each_subparcel': 'Einzelne Teilfläche als Bezugsbasis',
    'same_area': 'Dieselbe Fläche', 'seed_mixture_total': 'Gesamte Saatmischung',
    'one_tree': 'Ein einzelner Baum', 'requested_area': 'Beantragte Fläche',
    'land_parcel_area': 'Fläche des einzelnen Feldstücks', 'funded_area': 'Geförderte Fläche',
    'tree_row_spacing': 'Abstand der Baumreihen', 'measure_area': 'Maßnahmenfläche als Bezugsbasis',
    'permanent_crop_area': 'Dauerkulturfläche als Bezugsbasis',
}

# Definition texts describe this project's retrieval concepts, not new official
# taxonomies. Source-specific legal definitions and scope remain on each fact.
TOPIC_DEFINITIONS = {
    'fertilisation': 'Aussagen über Düngung, Düngemittel, Nährstoffe und deren Mengen oder zeitliche Begrenzung.',
    'plant_protection': 'Aussagen über Pflanzenschutz, Bekämpfung schädlicher Organismen und dazu eingesetzte Mittel oder Verfahren.',
    'mowing': 'Aussagen über Mahd, Schnittfolgen, Schnitttermine und unmittelbar zugehörige Auflagen.',
    'grazing': 'Aussagen über die Nutzung von Flächen durch weidende Tiere und die Durchführung der Beweidung.',
    'livestock_husbandry': 'Aussagen über Tierhaltung, Tierbestand, Besatz, Fütterung und Tiergruppen.',
    'pond_management': 'Aussagen über Teichbewirtschaftung, Fischbesatz und den Wasser- oder Vegetationszustand von Teichen.',
    'tree_management': 'Aussagen über Bäume, Streuobstbestände, Pflanzung, Pflege und Erhaltung.',
    'hedge_management': 'Aussagen über Hecken, Gehölze und deren Anlage, Pflege oder Beseitigung.',
    'soil_management': 'Aussagen über Bodenbearbeitung, Bodeneigenschaften und Schutz vor Bodenschäden.',
    'sowing': 'Aussagen über Aussaat, Saatgut, Saatmischungen und die Herstellung einer Begrünung.',
    'crop_management': 'Aussagen über Kulturarten, Anbau, Fruchtfolgen und die Zusammensetzung des Anbaus.',
    'grassland_management': 'Aussagen über Erhalt, Erneuerung, Entstehung und Umbruch von Grünland.',
    'fallow_management': 'Aussagen über Brache, Stilllegung und deren Bewirtschaftung.',
    'harvest_management': 'Aussagen über Ernte, Aufwuchs, Erntegut und dessen Nutzung oder Verwertung.',
    'habitat_conservation': 'Aussagen über Lebensräume, Arten und naturschutzfachliche Ziele oder Bedingungen.',
    'water_management': 'Aussagen über Gewässer, Wasserhaushalt, Bewässerung und Entwässerung.',
    'spatial_distances': 'Aussagen über Abstände und räumliche Abstandszonen.',
    'terrain': 'Aussagen über Hangneigung, Höhenlage und weitere Geländeeigenschaften.',
    'area_geometry': 'Aussagen über Flächengröße, Breite, Länge und andere räumliche Abmessungen.',
    'land_use': 'Aussagen über Nutzungsarten, konkrete Nutzcodes und die räumliche Förderkulisse.',
    'organic_farming': 'Aussagen über die ökologische Bewirtschaftung und ihre programmspezifischen Anforderungen.',
    'machinery': 'Aussagen über Maschinen, Geräte und technische Eignung.',
    'management_timing': 'Aussagen über Bewirtschaftungszeiträume, Ruhezeiten und zeitlich begrenzte Nutzung.',
    'commitment': 'Aussagen über Verpflichtungen, deren Laufzeit, Bindung oder Beendigung.',
    'eligibility': 'Aussagen über antragsberechtigte Personen oder Betriebe und deren Voraussetzungen.',
    'applications': 'Aussagen über Antragstellung, Antragsbestandteile, Auswahl und Bewilligung.',
    'documentation': 'Aussagen über Aufzeichnungen, Meldungen, Nachweise und Unterlagen.',
    'approvals': 'Aussagen über erforderliche Beratung, Abstimmung, Zustimmung oder Genehmigung.',
    'payments': 'Aussagen über Prämien, Förderbeträge, förderfähige Ausgaben und Auszahlung.',
    'funding_combinations': 'Aussagen über Kombination, Ausschluss und Abhängigkeit von Förderleistungen.',
    'controls': 'Aussagen über Kontrollen, Prüfungshandlungen und Mitwirkung bei der Kontrolle.',
    'funding_reductions': 'Aussagen über Kürzung, Nichtauszahlung, Rückforderung und andere Förderfolgen.',
    'legal_sanctions': 'Aussagen über strafrechtliche oder bußgeldbezogene Ausschlussgrenzen.',
    'legal_framework': 'Aussagen über Rechtsgrundlagen, Begriffsbestimmungen und Geltungsregeln.',
    'temporal_details': 'Zeitliche Angaben, deren spezifischer fachlicher Tätigkeitsbezug noch nicht zugeordnet ist.',
    'quantitative_details': 'Mengen- oder Anteilsangaben, deren spezifischer fachlicher Gegenstand noch nicht zugeordnet ist.',
    'other': 'Originalbezug, für den noch keine hinreichend sichere thematische Zuordnung vorliegt.',
}
ACTION_DEFINITIONS = {
    'fertilise': 'Düngemittel gezielt auf oder in eine bewirtschaftete Fläche beziehungsweise einen Teich ausbringen.',
    'lime': 'Kalk auf eine Fläche oder in einen Teich ausbringen; Wirkungszweck und Kalkart bleiben quellengebunden.',
    'apply_pesticides': 'Pflanzenschutzmittel auf Pflanzen, Saatgut oder eine behandelte Fläche anwenden.',
    'mow': 'Pflanzlichen Aufwuchs durch Mahd oder einen ausdrücklich als Mahd bezeichneten Schnitt abtrennen.',
    'graze': 'Flächenaufwuchs durch weidende Tiere nutzen lassen.',
    'sow': 'Saatgut ausbringen, um einen Pflanzenbestand anzulegen.',
    'harvest': 'Pflanzlichen Aufwuchs oder Erntegut durch eine Erntetätigkeit gewinnen.',
    'mulch': 'Aufwuchs zerkleinern und als Mulch auf der Fläche belassen beziehungsweise verteilen.',
    'remove_cuttings': 'Abgemähten Aufwuchs von der Fläche entfernen.',
    'till': 'Boden durch eine ausdrücklich geregelte Bearbeitung mechanisch verändern.',
    'fallow': 'Eine Fläche als Brache bewirtschaften beziehungsweise aus der produktiven Nutzung nehmen.',
    'renew_grassland': 'Eine vorhandene Grünlandnarbe erneuern, ohne damit eine dauerhafte Umwandlung in Ackerland zu behaupten.',
    'stock_fish': 'Fische in ein bewirtschaftetes Gewässer einsetzen.',
    'feed_animals': 'Tieren zusätzliches Futter bereitstellen.',
    'maintain': 'Einen ausdrücklich bezeichneten Gegenstand oder Zustand erhalten.',
    'plant': 'Pflanzen oder Gehölze durch Pflanzung etablieren.',
    'document': 'Einen Sachverhalt in einem Nachweis oder einer Aufzeichnung dokumentieren.',
    'apply_for_funding': 'Einen Antrag auf Gewährung einer Förderung stellen.',
    'report': 'Einen Sachverhalt an die in der Quelle bezeichnete Stelle melden.',
    'drain': 'Wasser aus einer Fläche ableiten beziehungsweise den Wasserstand durch Entwässerung senken.',
    'irrigate': 'Einer bewirtschafteten Fläche gezielt Wasser zuführen.',
    'roll': 'Eine Fläche mit einer Walze bearbeiten.',
    'resow': 'In einen bestehenden oder zu erneuernden Pflanzenbestand nachsäen.',
    'organic_management': 'Nach den in der Quelle bezeichneten Regeln des ökologischen Landbaus wirtschaften.',
    'convert_grassland': 'Grünland umbrechen oder in eine andere Nutzung umwandeln.',
    'convert_arable_to_grassland': 'Eine als Acker genutzte Fläche in Grünland umwandeln.',
    'prune': 'Bäume oder Gehölze durch einen Pflege-, Erziehungs- oder vergleichbaren Gehölzschnitt bearbeiten.',
    'drain_pond': 'Einen Teich durch Ablassen des Wassers entleeren.',
    'refill_pond': 'Einen Teich durch Bespannung mit Wasser füllen beziehungsweise gefüllt halten.',
    'harvest_fish': 'Fische durch Abfischen aus einem Gewässer entnehmen.',
    'summer_dry_pond': 'Einen Teich während der in der Quelle bezeichneten Sommerperiode trockenlegen beziehungsweise trocken halten.',
    'maintain_pasture': 'Ausdrücklich als Weidepflege geregelte Pflegearbeiten durchführen.',
    'control_problem_plants': 'Als problematisch bezeichnete Pflanzen bekämpfen oder entfernen.',
    'observe_rest_period': 'Während einer geregelten Ruhephase die ausdrücklich betroffenen Bewirtschaftungen unterlassen.',
    'retain_documents': 'Vorgeschriebene Unterlagen über eine bezeichnete Frist verfügbar aufbewahren.',
    'obtain_approval': 'Die erforderliche Zustimmung oder Genehmigung einer bezeichneten Stelle einholen.',
    'request_payment': 'Die Auszahlung einer Förderleistung beantragen.',
    'repay_funding': 'Erhaltene Fördermittel gemäß der bezeichneten Rückzahlungspflicht zurückzahlen.',
    'use_biomass': 'Aufwuchs einer ausdrücklich geregelten Nutzung zuführen.',
    'herd': 'Weidetiere durch ausdrücklich geregeltes Personal beaufsichtigen und führen.',
    'crop_diversity': 'Mehrere Kulturarten nach den ausdrücklich geregelten Vorgaben anbauen beziehungsweise ihre Vielfalt gestalten.',
}
OBJECT_DEFINITIONS = {
    'grass_strip': 'Ein in der Quelle als Grünstreifen bezeichneter Flächenteil.',
    'arable_land': 'Eine in der Quelle als Ackerfläche oder Ackerland bezeichnete Fläche.',
    'grassland': 'Eine in der Quelle allgemein als Grünland bezeichnete Fläche.',
    'permanent_grassland': 'Eine ausdrücklich als Dauergrünland bezeichnete Fläche.',
    'meadow': 'Eine als Wiese bezeichnete Nutzungsfläche.',
    'pasture': 'Eine als Weidefläche bezeichnete Nutzungsfläche.',
    'land_parcel': 'Das einzelne Feldstück beziehungsweise die konkret bezeichnete Maßnahmenfläche.',
    'holding': 'Der landwirtschaftliche Betrieb als Gegenstand einer Aussage.',
    'distance_zone': 'Ein durch einen Abstand oder ein Abstandsintervall definierter räumlicher Bereich.',
    'livestock': 'Der ausdrücklich bezeichnete Tierbestand ohne automatische Auflösung in Einzelarten.',
    'pond': 'Ein als Teich bezeichnetes bewirtschaftetes Gewässer.',
    'fish_stock': 'Der ausdrücklich bezeichnete Bestand oder Besatz von Fischen.',
    'orchard_tree': 'Ein ausdrücklich als Streuobstbaum bezeichneter Baum.',
    'tree_stock': 'Eine Gruppe oder Gesamtheit von Bäumen als Gegenstand der Aussage.',
    'hedge': 'Eine ausdrücklich bezeichnete Hecke oder Gehölzstruktur.',
    'reed_bed': 'Ein in der Quelle als Röhricht bezeichneter Vegetationsbestand.',
    'seed_mixture': 'Eine Mischung von Saatgut mehrerer Komponenten.',
    'soil': 'Der Boden einer Fläche als bearbeiteter oder gemessener Gegenstand.',
    'crop_stand': 'Ein auf einer Fläche wachsender Pflanzenbestand.',
    'main_crop': 'Die als Hauptfrucht bezeichnete Kulturart oder Kulturgruppe.',
    'fertiliser': 'Düngemittel als Gegenstand einer Aussage, etwa ihrer Zusammensetzung oder Menge.',
    'plant_protection_product': 'Pflanzenschutzmittel als Gegenstand einer Aussage.',
    'funding_application': 'Ein Antrag auf Förderung einschließlich seiner ausdrücklich geregelten Bestandteile.',
    'administrative_record': 'Ein Nachweis oder eine Aufzeichnung als dokumentarischer Gegenstand.',
    'payment': 'Eine Zuwendung oder Zahlung als finanzieller Gegenstand.',
    'machine': 'Eine bezeichnete Maschine oder ein Gerät.',
    'person': 'Eine ausdrücklich bezeichnete Person oder Personengruppe.',
    'feed': 'Futtermittel als Gegenstand der Aussage, etwa ihrer Zusammensetzung.',
}
PROPERTY_DEFINITIONS = {
    'distance': 'Räumlicher Abstand zwischen dem Gegenstand und einem bezeichneten Bezugspunkt.',
    'slope': 'Neigung einer Fläche; räumlicher Messbereich und Einheit bleiben gesondert.',
    'height': 'Vertikale Ausdehnung oder Lage relativ zum jeweils bezeichneten Höhenbezug.',
    'width': 'Breite des bezeichneten Gegenstands.',
    'length_extent': 'Längenausdehnung des bezeichneten Gegenstands.',
    'area_size': 'Größe einer bezeichneten Fläche.',
    'share': 'Anteil eines bezeichneten Teils an einer gesondert zu bestimmenden Grundgesamtheit.',
    'count': 'Anzahl ausdrücklich bezeichneter Gegenstände oder Vorgänge.',
    'stocking_density': 'Tierbesatz relativ zur in der Quelle festgelegten Bezugsfläche.',
    'density_per_area': 'Anzahl bezeichneter Gegenstände je Bezugsfläche.',
    'amount': 'Geldbetrag einer ausdrücklich bezeichneten Zahlung, Ausgabe oder Schwelle.',
    'date': 'Zeitpunkt oder kalendarischer Termin eines bezeichneten Ereignisses.',
    'duration': 'Dauer eines bezeichneten Zustands, Vorgangs oder Zeitraums.',
    'frequency': 'Häufigkeit eines Vorgangs innerhalb des bezeichneten Bezugszeitraums.',
    'mass': 'Masse des bezeichneten Stoffes oder Gegenstands.',
    'species_count': 'Zahl unterschiedlicher Arten oder ausdrücklich definierter Kulturarten.',
    'composition': 'Zusammensetzung eines bezeichneten Materials oder einer Mischung.',
    'soil_quality': 'In der Quelle verwendete Ertragsmesszahl oder entsprechend bezeichnete Bodengüte.',
    'growth_capability': 'Eine ausdrücklich geregelte Wuchseigenschaft einer Art.',
    'technical_capability': 'Eine ausdrücklich geregelte Eignung oder Fähigkeit einer Maschine.',
    'circumference': 'Umfang eines Gegenstands an der bezeichneten Messposition.',
}
REFERENCE_DEFINITIONS = {
    'bank_top': 'Die in der Quelle bestimmte Böschungsoberkante als räumlicher Messbezug.',
    'water_body': 'Das bezeichnete Gewässer als räumlicher Messbezug; eine genauere Uferlinie folgt nur aus der Quelle.',
    'sea_level': 'Der ausdrücklich bezeichnete Höhenbezug NN; keine automatische Gleichsetzung mit anderen Höhensystemen.',
    'ground_level': 'Die Bodenoberfläche als Bezug einer Höhenmessung.',
}
MATERIAL_DEFINITIONS = {
    'fertiliser_material': 'Als Düngemittel bezeichnete Stoffgruppe ohne Festlegung auf eine konkrete Unterart.',
    'organic_fertiliser': 'In der Quelle als organische Düngemittel bezeichnete Stoffgruppe.',
    'farm_manure': 'Nach der jeweiligen Quelle zur Kategorie Wirtschaftsdünger gehörende Düngemittel.',
    'solid_manure': 'Als Festmist bezeichneter fester Wirtschaftsdünger.',
    'slurry': 'Als Gülle bezeichneter flüssiger Wirtschaftsdünger.',
    'liquid_organic_fertiliser': 'Ausdrücklich als flüssig und organisch bezeichnete Düngemittel.',
    'mineral_fertiliser': 'Als mineralisch bezeichnete Düngemittel.',
    'chemical_synthetic_fertiliser': 'Ausdrücklich als chemisch-synthetisch bezeichnete Düngemittel; keine Gleichsetzung mit sämtlichen mineralischen Düngemitteln.',
    'mineral_supplement': 'Als mineralische Ergänzungsdünger bezeichnete Mittel.',
    'nitrogen_fertiliser': 'Ausdrücklich als Stickstoffdünger bezeichnete Mittel ohne Festlegung auf ihre Herkunft.',
    'mineral_nitrogen_fertiliser': 'Ausdrücklich als mineralische Stickstoffdünger bezeichnete Mittel.',
    'phosphate_fertiliser': 'Ausdrücklich phosphathaltige Düngemittel; Schwellenwerte bleiben am Fakt.',
    'sulphur_fertiliser': 'Mittel, die in der Aussage ausdrücklich der Schwefeldüngung dienen.',
    'lime_material': 'Als Kalk oder Kalkdünger bezeichnetes Betriebsmittel.',
    'sewage_sludge': 'Als Klärschlamm bezeichnetes Material.',
    'poultry_manure': 'Aus der Quelle als Geflügelmist bezeichnetes Material.',
    'digestate': 'Als Gärreste bezeichnetes Material.',
    'poultry_droppings': 'Als Geflügelkot bezeichnetes Material ohne automatische Gleichsetzung mit eingestreutem Geflügelmist.',
    'pesticide': 'Als Pflanzenschutzmittel bezeichnete Stoffgruppe ohne Spezialisierung auf einen Wirkzweck.',
    'chemical_pesticide': 'Ausdrücklich als chemisch bezeichnete Pflanzenschutzmittel.',
    'herbicide': 'Ausdrücklich als Herbizide bezeichnete Pflanzenschutzmittel.',
    'fungicide_seed_treatment': 'Ausdrücklich fungizide Mittel zur Saatgutbehandlung.',
    'rodenticide': 'Ausdrücklich als Rodentizide bezeichnete Bekämpfungsmittel.',
    'straw_hay_bales': 'Die in der Quelle gemeinsam genannte Materialgruppe Stroh- oder Heuballen.',
}
METHOD_DEFINITIONS = {
    'spot_treatment': 'Behandlung einzelner Pflanzen als ausdrücklich begrenzte Anwendungsmethode.',
    'blanket_application': 'Eine ausdrücklich flächige Behandlung im Gegensatz zur Einzelpflanzenbehandlung.',
    'shepherding': 'Beweidung durch die ausdrücklich genannte Hüteschafhaltung.',
    'penning': 'Zeitweiliges Zusammenhalten von Weidetieren in einem Pferch als ausdrücklich genannte Methode.',
    'mechanical': 'Durch mechanische Einwirkung durchgeführtes Verfahren.',
    'non_mechanical': 'Ausdrücklich als nichtmechanisch bezeichnetes Verfahren; keine automatische Festlegung auf Chemie.',
    'thermal': 'Durch Wärmeeinwirkung durchgeführtes Verfahren.',
    'manual': 'In Handarbeit ausgeführtes Verfahren.',
    'mulch_sowing': 'Ausdrücklich als Mulchsaat bezeichnetes Aussaatverfahren.',
    'direct_sowing': 'Ausdrücklich als Direktsaat bezeichnetes Aussaatverfahren.',
    'inversion_tillage': 'Ausdrücklich wendende Bodenbearbeitung.',
    'loosening_tillage': 'Ausdrücklich lockernde Bodenbearbeitung.',
    'bar_mower': 'Mahd mit dem ausdrücklich bezeichneten Balken- oder Messermähwerk.',
    'double_knife_mower': 'Mahd mit einem ausdrücklich bezeichneten Doppelmessermähwerk.',
    'sectional_mowing': 'Räumlich abschnittweise durchgeführte Mahd; Lage, Umfang und zeitlicher Wechsel bleiben an der Aussage.',
}
EVENT_DEFINITIONS = {
    'first_mowing': 'Das erste Mahd- beziehungsweise Schnittgeschehen des bezeichneten Bezugszeitraums.',
    'second_mowing': 'Das zweite Mahd- beziehungsweise Schnittgeschehen des bezeichneten Bezugszeitraums.',
    'mowing_event': 'Ein Mahdgeschehen ohne festgelegte Schnittnummer.',
    'mulching': 'Das als zeitlicher Bezug genannte Mulchgeschehen.',
    'fertilizer_application': 'Das als zeitlicher Bezug genannte Ausbringen von Düngemitteln.',
    'winter_or_spring_planting': 'Die ausdrücklich genannte Pflanzung im Winter oder Frühjahr als zeitlicher Bezug.',
    'first_commitment_year_start': 'Beginn des ersten Verpflichtungsjahres der bezeichneten Verpflichtung.',
    'extension_application': 'Stellung des ausdrücklich genannten Erweiterungsantrags.',
    'fish_stocking': 'Ein Fischbesatz als zeitlicher Bezug.',
    'annual_fish_harvest': 'Das ausdrücklich jährlich vorgesehene Abfischen als zeitlicher Bezug.',
    'application': 'Die in der Quelle bezeichnete Antragstellung als zeitlicher Bezug.',
    'approval_event': 'Die bezeichnete Bewilligung als zeitlicher Bezug.',
    'payment_event': 'Die bezeichnete Auszahlung als zeitlicher Bezug.',
    'commitment_start': 'Beginn des in der Quelle bezeichneten Verpflichtungszeitraums.',
    'commitment_end': 'Ende des in der Quelle bezeichneten Verpflichtungszeitraums.',
    'project_completion': 'Abschluss des in der Quelle bezeichneten Vorhabens.',
    'sowing_event': 'Eine Aussaat als zeitlicher Bezug.',
    'planting_event': 'Eine Pflanzung als zeitlicher Bezug.',
    'harvest_event': 'Eine Ernte als zeitlicher Bezug.',
    'main_crop_harvest': 'Die ausdrücklich genannte Ernte der Hauptkultur als zeitlicher Bezug.',
    'grant_award': 'Die ausdrücklich genannte Gewährung einer Beihilfe als zeitlicher Bezug; nicht automatisch ihr Auszahlungsdatum.',
    'last_renewal_period_end': 'Ende der ausdrücklich bezeichneten letzten Erneuerungsperiode.',
}
BASE_DEFINITIONS = {
    'agricultural_area': 'Die in der jeweiligen Quelle festgelegte landwirtschaftlich genutzte Fläche als Bezugsgröße.',
    'main_fodder_area': 'Die ausdrücklich als Hauptfutterfläche bezeichnete Bezugsfläche.',
    'arable_area': 'Die ausdrücklich als Ackerfläche bezeichnete Bezugsgröße.',
    'permanent_grassland_area': 'Die ausdrücklich als Dauergrünlandfläche bezeichnete Bezugsgröße.',
    'grazing_area': 'Die ausdrücklich für den Wert maßgebliche beweidete Fläche.',
    'eligible_pond_area': 'Die für die Förderung als maßgeblich bezeichnete Teichfläche.',
    'land_use_parcel': 'Der in der Quelle definierte Nutzungsschlag als Bezugsgröße.',
    'each_subparcel': 'Jede gesondert betrachtete Teilfläche als Bezugsgröße.',
    'same_area': 'Die ausdrücklich gleiche Fläche, auf die sich die verknüpften Angaben beziehen.',
    'seed_mixture_total': 'Die gesamte in der Quelle bezeichnete Saatmischung als Nenner eines Anteils; Masse oder Samenzahl werden nicht allein aus dieser Bezeichnung abgeleitet.',
    'one_tree': 'Ein einzelner Baum als Bezugsgröße.',
    'requested_area': 'Die ausdrücklich beantragte Fläche als Nenner oder Bezugsgröße.',
    'land_parcel_area': 'Die Gesamtfläche des in der Aussage bezeichneten einzelnen Feldstücks.',
    'funded_area': 'Die ausdrücklich geförderte Fläche als Nenner oder Bezugsgröße.',
    'tree_row_spacing': 'Der ausdrücklich genannte Abstand zwischen Baumreihen als Längen-Nenner.',
    'measure_area': 'Die einbezogene Maßnahmenfläche nach der Definition der jeweiligen Aussage.',
    'permanent_crop_area': 'Die ausdrücklich als Dauerkulturen bezeichnete Fläche als Nenner oder Bezugsgröße.',
}

# Alternatives are checked lexical equivalents in a specific role, not rules for
# splitting arbitrary sentences. Narrower materials/methods are not synonyms.
ALIASES = {
    'topics': {'fertilisation': ['Düngung', 'Nährstoffmanagement'], 'plant_protection': ['Pflanzenschutzmaßnahmen'],
               'mowing': ['Mahd'], 'grazing': ['Weidenutzung'], 'land_use': ['Nutzungsarten'],
               'sowing': ['Ansaat'], 'documentation': ['Dokumentation']},
    'actions': {
        'fertilise': ['Düngemittel ausbringen', 'Düngemittel anwenden', 'Düngemittel aufbringen', 'Düngen', 'Düngung'],
        'lime': ['Kalkung', 'Kalk ausbringen'], 'apply_pesticides': ['Pflanzenschutzmittel anwenden'],
        'mow': ['Mahd', 'Mähnutzung'], 'graze': ['Beweidung'], 'sow': ['Aussaat', 'Einsäen', 'Ansäen'],
        'harvest': ['Ernte'], 'remove_cuttings': ['Mähgut abfahren', 'Mähgut entfernen', 'Mähgut abräumen'],
        'till': ['Bodenbearbeitung'], 'renew_grassland': ['Grünlanderneuerung', 'Pflegeumbruch durchführen'],
        'resow': ['Nachsaat'], 'stock_fish': ['Fischbesatz'], 'refill_pond': ['Teichbespannung'],
        'harvest_fish': ['Abfischen'], 'summer_dry_pond': ['Sömmerung'],
        'observe_rest_period': ['Bewirtschaftungsruhe einhalten'],
        'report': ['Meldung erstatten'], 'retain_documents': ['Nachweise aufbewahren'],
    },
    'objects': {'arable_land': ['Ackerland'], 'permanent_grassland': ['Dauergrünlandfläche'],
                'land_parcel': ['Feldstück', 'Maßnahmenfläche'], 'holding': ['Betrieb'],
                'orchard_tree': ['Streuobstbäume'], 'seed_mixture': ['Saatmischung'],
                'administrative_record': ['Nachweis', 'Aufzeichnung']},
    'properties': {'share': ['Prozentanteil'], 'area_size': ['Fläche'], 'stocking_density': ['Tierbesatzdichte'],
                   'date': ['Datum', 'Termin'], 'frequency': ['Anzahl je Zeitraum'],
                   'soil_quality': ['EMZ'], 'amount': ['Betrag']},
    'references': {'bank_top': ['Böschungsoberkante'], 'sea_level': ['NN'], 'ground_level': ['Bodenniveau']},
    'materials': {'mineral_fertiliser': ['Mineraldünger'], 'mineral_supplement': ['Mineralischer Ergänzungsdünger'],
                  'farm_manure': ['Wirtschaftsdüngemittel'],
                  'pesticide': ['Pflanzenschutzmittel', 'PSM'], 'herbicide': ['Herbizid'],
                  'solid_manure': ['Festmistdünger'], 'lime_material': ['Kalk'],
                  'straw_hay_bales': ['Stroh- und Heuballen']},
    'methods': {'spot_treatment': ['Einzelpflanzenbekämpfung', 'Einzelpflanzenbehandlungen'],
                'blanket_application': ['Flächendeckende Behandlung', 'Flächiger Einsatz'],
                'shepherding': ['Traditionelle Hüteschafhaltung'], 'manual': ['Von Hand'],
                'non_mechanical': ['Nicht mechanisch'], 'bar_mower': ['Balkenmähwerk', 'Messermähwerk'],
                'double_knife_mower': ['Doppelmessermähwerk']},
    'events': {'fertilizer_application': ['fertiliser_application'], 'application': ['Antragstellung'],
               'first_mowing': ['erste Mahd'], 'main_crop_harvest': ['Ernte der Hauptfrucht', 'Ernte der Hauptkultur'],
               'grant_award': ['Gewährung Beihilfe'],
               'commitment_start': ['Beginn Verpflichtungszeitraum', 'Beginn des Verpflichtungszeitraums'],
               'commitment_end': ['Ende Verpflichtungszeitraum', 'Ende des Verpflichtungszeitraums'],
               'approval_event': ['Bewilligung'], 'payment_event': ['Auszahlung', 'payment', 'Zahlung'],
               'project_completion': ['Vorhabenabschluss'], 'sowing_event': ['Aussaat', 'sowing']},
    'bases': {'agricultural_area': ['LF', 'Landwirtschaftliche Fläche'], 'main_fodder_area': ['HFF'],
              'arable_area': ['arable_land', 'Ackerfläche'],
              'permanent_grassland_area': ['permanent_grassland', 'Dauergrünland'],
              'land_use_parcel': ['Nutzungsschlag'], 'each_subparcel': ['jede Teilfläche'],
              'seed_mixture_total': ['Samen der Kulturpflanzenmischung'], 'one_tree': ['ein Baum']},
}
HIDDEN_ALIASES = {'topics': {'fertilisation': ['Dügung']}, 'actions': {'fertilise': ['Dügen']}}
PARENTS = {
    'objects': {'permanent_grassland': ['grassland'], 'meadow': ['grassland']},
    'materials': {
        'organic_fertiliser': ['fertiliser_material'], 'mineral_fertiliser': ['fertiliser_material'],
        'chemical_synthetic_fertiliser': ['fertiliser_material'],
        'farm_manure': ['organic_fertiliser'], 'solid_manure': ['farm_manure'], 'slurry': ['farm_manure'],
        'liquid_organic_fertiliser': ['organic_fertiliser'], 'poultry_manure': ['farm_manure'], 'poultry_droppings': ['farm_manure'],
        'mineral_supplement': ['mineral_fertiliser'], 'nitrogen_fertiliser': ['fertiliser_material'],
        'mineral_nitrogen_fertiliser': ['mineral_fertiliser', 'nitrogen_fertiliser'],
        'phosphate_fertiliser': ['fertiliser_material'], 'sulphur_fertiliser': ['fertiliser_material'],
        'chemical_pesticide': ['pesticide'], 'herbicide': ['pesticide'],
    },
    'methods': {'inversion_tillage': ['mechanical'], 'loosening_tillage': ['mechanical'],
                'double_knife_mower': ['bar_mower']},
}
SCOPE_NOTES = {
    ('actions', 'fertilise'): 'Düngemittelanfall, Aufnahme, Lieferung, Prämienausschluss und Betriebsmittelherkunft belegen für sich kein Ausbringen. Modalität und Ausnahmen stehen am Fakt.',
    ('actions', 'lime'): 'Kalkung als Ausnahme ist keine unbedingte Erlaubnis. Abgrenzung zu Düngung und konkreter Wirkungszweck folgen der Fundstelle.',
    ('actions', 'mow'): 'Mulchen, Gehölzschnitt und bloße Meldung eines Mahdtermins sind keine Synonyme. Schnittnummer, Datum und Abfuhr bleiben gesondert.',
    ('actions', 'graze'): 'Eine Nutzcodeoption, Tierhaltung, GVE-Umrechnung oder Düngemittelherkunft allein belegt keine Beweidung.',
    ('actions', 'apply_pesticides'): 'Ein Stoffverweis, eine Gerätekontrolle oder die Meldung einer Behandlung ist keine Anwendung. Stoffgruppe und Methode bleiben getrennt.',
    ('actions', 'renew_grassland'): 'Pflegeumbruch ist nicht ohne Quellenbeleg eine Umwandlung von Grünland in Ackerland.',
    ('actions', 'observe_rest_period'): 'Welche Arbeiten ruhen müssen, ergibt sich aus den verknüpften Aussagen; kein pauschales Verbot jeder Tätigkeit.',
    ('actions', 'maintain'): 'Der erhaltene Gegenstand ist erforderlich, um den breiten Tätigkeitsbegriff fachlich zu spezifizieren.',
    ('actions', 'obtain_approval'): 'Antrag auf Zustimmung, erteilte Zustimmung und bedingte Erlaubnis bleiben unterschiedliche Aussagen beziehungsweise Regelrollen.',
    ('properties', 'share'): 'Zähler, Nenner, Einheit und Bezugszeit sind getrennt zu prüfen. Prozent allein identifiziert keine fachliche Grundgesamtheit.',
    ('properties', 'stocking_density'): 'Tiergruppe, GVE/RGV-Bezug und Bezugsfläche getrennt erhalten; keine Tierarten aus einer Umrechnungstabelle ableiten.',
    ('properties', 'date'): 'Ein Datum gilt nur für ausdrücklich verknüpfte Tätigkeiten oder Ereignisse, nicht für alle Fakten derselben Auflage.',
    ('objects', 'livestock'): 'Keine automatische Spezialisierung auf Rinder, Schafe oder andere Arten; Naturschutz-Zielarten sind keine gehaltenen Tiere.',
    ('objects', 'permanent_grassland'): 'Die fassungsspezifische Nutzungsdefinition bleibt an der Quelle; keine Gleichsetzung mit jeder Grünlandansaat.',
    ('materials', 'mineral_supplement'): 'Öko-Zulassung, Bedarf und Genehmigung sind Bedingungen oder Qualifier der Aussage, keine Eigenschaft jedes mineralischen Ergänzungsdüngers.',
    ('materials', 'lime_material'): 'Ob Kalk der Düngung, Bodenverbesserung, Teichhygiene oder einem anderen Zweck dient, ergibt sich aus der Quelle; keine automatische Zuordnung zum Düngemitteleinsatz.',
    ('materials', 'farm_manure'): 'Der in der Quelle referenzierte rechtliche Umfang bleibt fassungsspezifisch. Keine Aussage über tatsächlich gehaltene Tierarten.',
    ('materials', 'poultry_manure'): 'Betriebsmittelherkunft, keine Geflügelhaltung der geförderten Maßnahme. Die Quelle kann Geflügelmist und Geflügelkot weiter unterscheiden.',
    ('materials', 'straw_hay_bales'): 'Gemeinsam genannte Materialgruppe; keine unbelegte Zerlegung in zwei unabhängig geregelte Materialien.',
    ('methods', 'shepherding'): 'Methode der Beweidung. Eine Alternative bleibt Alternative; keine eigenständige unbedingte Schafhaltungspflicht ableiten.',
    ('methods', 'non_mechanical'): 'Umfasst nach der konkreten Quelle verschiedene Verfahren; darf nicht automatisch in chemisch oder thermisch aufgelöst werden.',
    ('bases', 'main_fodder_area'): 'Welche Flächen zur Hauptfutterfläche zählen, richtet sich nach der jeweiligen Dokumentfassung.',
    ('bases', 'seed_mixture_total'): 'Anteil nach Samenanzahl, Masse oder anderer Basis nur übernehmen, wenn diese ausdrücklich feststeht.',
}

# Preserve narrower source terms instead of widening prohibitions or denominators.
MATERIALS['chemical_synthetic_nitrogen_fertiliser'] = 'Chemisch-synthetische Stickstoffdüngemittel'
MATERIAL_DEFINITIONS['chemical_synthetic_nitrogen_fertiliser'] = 'Stickstoffdüngemittel chemisch-synthetischer Herkunft, wenn die Quelle diese Stoffgruppe ausdrücklich so abgrenzt.'
ALIASES.setdefault('materials', {})['chemical_synthetic_nitrogen_fertiliser'] = ['chemisch-synthetischer Stickstoffdünger']
PARENTS['materials']['chemical_synthetic_nitrogen_fertiliser'] = ['chemical_synthetic_fertiliser', 'nitrogen_fertiliser']
SCOPE_NOTES[('materials', 'chemical_synthetic_nitrogen_fertiliser')] = 'Kein Synonym aller Stickstoffdünger und keine Gleichsetzung mit sämtlichen mineralischen Stickstoffdüngern.'

BASES['fodder_area'] = 'Futterfläche'
BASE_DEFINITIONS['fodder_area'] = 'In der Quelle als Futterfläche bezeichnete Fläche als Bezugsgröße, ohne eine unbelegte Eingrenzung auf Hauptfutterfläche.'
SCOPE_NOTES[('bases', 'fodder_area')] = 'Enthaltene Flächen und mögliche zusätzliche Pflegeflächen folgen dem jeweiligen Fakt; nicht automatisch mit Hauptfutterfläche gleichzusetzen.'

METHODS['frost_protection_irrigation'] = 'Frostschutzberegnung'
METHOD_DEFINITIONS['frost_protection_irrigation'] = 'Gezielte Beregnung von Pflanzen zur Abwehr von Frostschäden.'
SCOPE_NOTES[('methods', 'frost_protection_irrigation')] = 'Verfahrenszweck des Bewässerns; keine generelle Ausnahme von Bewässerungsauflagen. Eine Ausnahme gilt nur für die konkret belegte Regel.'

ACTIONS['thin_fruit'] = 'Früchte ausdünnen'
ACTION_DEFINITIONS['thin_fruit'] = 'Gezieltes Entfernen oder Verringern des Fruchtansatzes zur Regulierung des Fruchtbehangs.'
ALIASES['actions']['thin_fruit'] = ['Fruchtausdünnung']
SCOPE_NOTES[('actions', 'thin_fruit')] = 'Von Baumschnitt, Bodenbearbeitung und allgemeinen Pflanzenschutzmaßnahmen getrennt. Ob chemische Mittel zulässig sind, folgt nur aus der konkreten Aussage.'


# Indicator-survey concepts express the A2 method without implying cultivation.
OBJECTS['indicator_species'] = 'Kennart oder Kennartengruppe'
OBJECT_DEFINITIONS['indicator_species'] = 'Eine in der Quelle als Indikator für einen Lebensraum oder Zustand definierte Pflanzenart bzw. gemeinsam gezählte Artengruppe.'
SCOPE_NOTES[('objects', 'indicator_species')] = 'Katalogmitgliedschaft, tatsächliches Vorkommen und Anbaupflicht bleiben verschiedene Aussagen. Eine Artengruppe ist keine Aussage, dass jede enthaltene Art vorkommen muss.'
OBJECTS['survey_transect'] = 'Aufnahmetransekt oder Transektabschnitt'
OBJECT_DEFINITIONS['survey_transect'] = 'Eine für eine biologische oder ökologische Erfassung festgelegte Linie oder der ausdrücklich abgegrenzte Abschnitt dieser Linie.'
SCOPE_NOTES[('objects', 'survey_transect')] = 'Der einzelne Fakt unterscheidet ganze Diagonale, einzelne Aufnahmestrecke und Erfassungsbreite. Keine automatische Gleichsetzung mit Schlaglänge, Feldrand oder Pflichtstreifen.'
METHODS['transect_survey'] = 'Transektmethode zur Artenerfassung'
METHOD_DEFINITIONS['transect_survey'] = 'Nachweis von Arten entlang einer in der Quelle festgelegten Linie und ihrer Erfassungsabschnitte.'
SCOPE_NOTES[('methods', 'transect_survey')] = 'Anzahl, Länge, Breite, räumliche Anordnung und Nachweisschwellen werden am jeweiligen Fakt oder Regelbaum erfasst; der Methodenbegriff legt keine universellen Werte fest.'
BASES['each_transect_section'] = 'Jeder einzelne Transektabschnitt'
BASE_DEFINITIONS['each_transect_section'] = 'Jeder ausdrücklich definierte Erfassungsabschnitt eines Aufnahmetransekts als eigenständige Bezugsgröße.'
SCOPE_NOTES[('bases', 'each_transect_section')] = 'Artzahlen werden je Abschnitt geprüft und nicht über den ganzen Schlag zusammengezählt. Keine Gleichsetzung mit einem eigenständigen Nutzungsschlag.'

# Source-specific gaps in the otherwise shared controlled concepts.
PROPERTIES['agricultural_comparative_value'] = 'Landwirtschaftliche Vergleichszahl (LVZ)'
PROPERTY_DEFINITIONS['agricultural_comparative_value'] = 'Dimensionslose landwirtschaftliche Vergleichszahl einer in der Quelle abgegrenzten Gebietseinheit als Bemessungsgrundlage des Gebietsausgleichs.'
SCOPE_NOTES[('properties', 'agricultural_comparative_value')] = 'Gebietsstand, Gemarkungsbezug und Wert folgen der jeweiligen historischen Tabelle. Keine Ertragsmesszahl, kein Auszahlungssatz und keine automatische Interpolation zwischen Fördergrenzen.'

ACTIONS['transfer_land'] = 'Flächen oder Betrieb übertragen'
ACTION_DEFINITIONS['transfer_land'] = 'Vollständige oder teilweise Übertragung einer bewirtschafteten Fläche oder eines Betriebs auf einen anderen Inhaber.'
SCOPE_NOTES[('actions', 'transfer_land')] = 'Die Übertragung allein behauptet keine Übernahme von Förderpflichten. Nachfolge, Rückforderung und Ausnahmen bleiben am konkreten Quellenfakt.'
ACTIONS['afforest'] = 'Aufforsten'
ACTION_DEFINITIONS['afforest'] = 'Anlage von Wald auf einer zuvor anders genutzten Fläche.'
SCOPE_NOTES[('actions', 'afforest')] = 'Eine erforderliche Genehmigung und die Folgen für laufende Förderpflichten werden gesondert am Quellenfakt erfasst.'
ACTIONS['waive_recovery'] = 'Auf Rückforderung verzichten'
ACTION_DEFINITIONS['waive_recovery'] = 'Behördliche Entscheidung, von der Rückforderung einer bereits gewährten Förderung ganz oder teilweise abzusehen.'
SCOPE_NOTES[('actions', 'waive_recovery')] = 'Die konkrete Quelle begrenzt Ermessen, Voraussetzungen und erlassenen Anteil. Eine mögliche Entscheidung ist kein tatsächlich gewährter Verzicht und beseitigt keinen verbleibenden Rückzahlungsbetrag.'

MATERIALS['bt_preparation'] = 'Bt-Präparat'
MATERIAL_DEFINITIONS['bt_preparation'] = 'Präparat auf Basis von Bacillus thuringiensis, das in der Quelle ausdrücklich als biologisches Schädlingsbekämpfungsmittel bezeichnet wird.'
ALIASES.setdefault('materials', {})['bt_preparation'] = ['Bt', 'Bacillus thuringiensis']
SCOPE_NOTES[('materials', 'bt_preparation')] = 'Die Stoffnennung ist keine allgemeine Zulassung. Beim historischen HIAP-Pheromonverfahren ist der Einsatz ausdrücklich vom Genehmigungsvorbehalt für Mittel mit gleichem Bekämpfungsziel ausgenommen; diese Ausnahme bleibt lokal an der Regel.'
PARENTS.setdefault('materials', {})['bt_preparation'] = ['pesticide']

# NAU/BAU 2010 methods (physical pages 39–41).
METHODS['mulch_planting'] = 'Mulchpflanzverfahren'
METHOD_DEFINITIONS['mulch_planting'] = 'Pflanzen in eine mit Ernteresten bedeckte Bodenoberfläche ohne wendende Bodenbearbeitung; von Mulchsaat und Direktsaat als Verfahren unterschieden.'
SCOPE_NOTES[('methods', 'mulch_planting')] = 'Verfahren der einzelnen Tätigkeit; von Aussaat und Direktsaat getrennt. Eine Zulassung und standortbezogene Details folgen dem Quellenfakt. Beleg: NAU/BAU 2010, Anlage 5, physische Seite 39.'
ALIASES.setdefault('methods', {})['mulch_planting'] = ['Mulchpflanzen']
METHODS['trailing_hose'] = 'Schleppschlauchverfahren'
METHOD_DEFINITIONS['trailing_hose'] = 'Gülleausbringung in bodennah geführten Schläuchen; technische Abstände bleiben in der jeweiligen Quellenregel.'
SCOPE_NOTES[('methods', 'trailing_hose')] = 'Verfahren der Gülleausbringung; die Herkunft des Betriebsmittels begründet keine Tierhaltung. Technische Grenzen, zulässige Geräte und Nachweise bleiben am Quellenfakt. Beleg: NAU/BAU 2010, Anlage 6, physische Seiten 40–41.'
ALIASES.setdefault('methods', {})['trailing_hose'] = ['Schleppschlauchverteiler']
METHODS['trailing_shoe'] = 'Schleppschuhverfahren'
METHOD_DEFINITIONS['trailing_shoe'] = 'Gülleablage mit druckbelasteten Kufen oder Scheiben im obersten Bodenbereich; keine Aussage über eine bestimmte Arbeitstiefe.'
SCOPE_NOTES[('methods', 'trailing_shoe')] = 'Verfahren der Gülleausbringung; die Herkunft des Betriebsmittels begründet keine Tierhaltung. Technische Grenzen, zulässige Geräte und Nachweise bleiben am Quellenfakt. Beleg: NAU/BAU 2010, Anlage 6, physische Seiten 40–41.'
ALIASES.setdefault('methods', {})['trailing_shoe'] = ['Schleppschuhverteiler']
METHODS['slurry_injection'] = 'Gülleinjektion'
METHOD_DEFINITIONS['slurry_injection'] = 'Direkte Einarbeitung oder Einleitung von Gülle in den Boden; Einbringungstiefe und Gerätevorgaben bleiben quellengebunden.'
SCOPE_NOTES[('methods', 'slurry_injection')] = 'Verfahren der Gülleausbringung; die Herkunft des Betriebsmittels begründet keine Tierhaltung. Technische Grenzen, zulässige Geräte und Nachweise bleiben am Quellenfakt. Beleg: NAU/BAU 2010, Anlage 6, physische Seiten 40–41.'
ALIASES.setdefault('methods', {})['slurry_injection'] = ['Injektionsverfahren']

# NiB-AUM 2021: source-defined methods and actions; conditions remain on facts.
METHODS['cultan_injection'] = 'Cultanverfahren'
METHOD_DEFINITIONS['cultan_injection'] = 'Unterfußdüngung mittels Ammoniumdüngerinjektion, bei der Dünger als Depot im Boden abgelegt wird.'
SCOPE_NOTES[('methods', 'cultan_injection')] = 'Verfahren zur mineralischen Stickstoffdüngung nach der konkret belegten Richtlinienfassung; keine gewöhnliche Oberflächendüngung, Gülleinjektion oder automatische Aussage über Injektionstiefe.'
ALIASES.setdefault('methods', {})['cultan_injection'] = ['CULTAN']
METHODS['mobile_fence_daily'] = 'Täglich versetzter mobiler Weidezaun'
METHOD_DEFINITIONS['mobile_fence_daily'] = 'Beweidung unter Einsatz mobiler Weidezäune, deren Standort täglich umgesetzt wird.'
SCOPE_NOTES[('methods', 'mobile_fence_daily')] = 'Bedingte Bewirtschaftungsalternative; belegt keine Tierart und keine vorgeschriebene Beweidung.'
ALIASES.setdefault('methods', {})['mobile_fence_daily'] = ['Täglich umgesetzte mobile Weidezäune']
METHODS['intensive_portion_grazing'] = 'Intensive Portionsweide'
METHOD_DEFINITIONS['intensive_portion_grazing'] = 'Intensiv genutzte Standweide mit so hoher Weideintensität, dass mindestens einmal täglich eine neue Futterfläche zugeteilt werden muss; historische NiB-AUM-Anlage 13.'
SCOPE_NOTES[('methods', 'intensive_portion_grazing')] = 'Die Definition beschreibt die Methode. Ob sie erlaubt oder untersagt ist, bestimmt die einzelne Quellenauflage. Keine automatische Tierart- oder Besatzzuordnung.'
METHODS['starter_fertilisation'] = 'Startdüngung'
METHOD_DEFINITIONS['starter_fertilisation'] = 'Zur Etablierung des Pflanzenbestandes zugelassene Startdüngung ohne hieraus abgeleitete konkrete Menge oder Nährstoffart.'
SCOPE_NOTES[('methods', 'starter_fertilisation')] = 'Ausnahme von einem Düngeverzicht nur im belegten Umfang; strengere Fristen oder Kulturbedingungen bleiben an der Einzelregel.'
ACTIONS['terminate_crop_stand'] = 'Pflanzenbestand aktiv beseitigen'
ACTION_DEFINITIONS['terminate_crop_stand'] = 'Einen stehenden Pflanzenbestand durch Umbruch oder andere aktive Verfahren beenden.'
SCOPE_NOTES[('actions', 'terminate_crop_stand')] = 'Oberbegriff für die quellenbelegte Beseitigung; legt weder Bodenbearbeitung noch chemische Verfahren fest. Gesonderte Methodenverbote und Termine bleiben an der Einzelregel.'
ALIASES.setdefault('actions', {})['terminate_crop_stand'] = ['Aufwuchs aktiv beseitigen']
ACTIONS['drive_on_land'] = 'Fläche befahren'
ACTION_DEFINITIONS['drive_on_land'] = 'Eine landwirtschaftliche Fläche mit Fahrzeugen oder Maschinen befahren.'
SCOPE_NOTES[('actions', 'drive_on_land')] = 'Modalität, Zeitraum und Teilflächenbezug stehen an der Quellenauflage; kein Verbot des Betretens zu Fuß.'
ACTIONS['destroy_stubbles'] = 'Stoppeln zerstören'
ACTION_DEFINITIONS['destroy_stubbles'] = 'Nach der Ernte verbliebene Pflanzenstoppeln durch eine geeignete Maßnahme zerstören.'
SCOPE_NOTES[('actions', 'destroy_stubbles')] = 'Die Zerstörung verlangt weder Abtransport noch Bodenbearbeitung. Verfahrensbeispiele und ein ausdrücklich geregelter Bodenbearbeitungsverzicht bleiben an der Einzelregel.'
ALIASES.setdefault('actions', {})['destroy_stubbles'] = ['Maisstoppeln zerstören']

ROLE_GROUPS = {
    'topic': 'topics', 'action': 'actions', 'object': 'objects', 'property': 'properties',
    'reference': 'references', 'material': 'materials', 'method': 'methods',
    'event': 'events', 'basis': 'bases',
}
CONCEPT_GROUPS = {
    'topics': (TOPICS, TOPIC_DEFINITIONS), 'actions': (ACTIONS, ACTION_DEFINITIONS),
    'objects': (OBJECTS, OBJECT_DEFINITIONS), 'properties': (PROPERTIES, PROPERTY_DEFINITIONS),
    'references': (REFERENCES, REFERENCE_DEFINITIONS), 'materials': (MATERIALS, MATERIAL_DEFINITIONS),
    'methods': (METHODS, METHOD_DEFINITIONS), 'events': (EVENTS, EVENT_DEFINITIONS),
    'bases': (BASES, BASE_DEFINITIONS),
}
DEFAULT_SCOPE_NOTES = {
    'topics': 'Thematische Einordnung; behauptet weder eine konkrete Tätigkeit noch Förderfähigkeit, Erlaubnis oder tatsächliche Betroffenheit.',
    'actions': 'Modalität, Gegenstand, Geltungsbereich, Zeit und Bedingungen werden durch den Quellenfakt bestimmt; eine Benennung allein ist keine Pflicht oder Erlaubnis.',
    'objects': 'Gegenstand der einzelnen Aussage. Förderfähigkeit, Nutzungspflicht und Ober-/Unterbegriffe werden nicht aus der Bezeichnung allein abgeleitet.',
    'properties': 'Operator, Wert, Einheit, Bezugsgröße und Geltungsbereich bleiben am Fakt; keine Zahlen oder Fristen im Begriffskatalog.',
    'references': 'Nur den ausdrücklich belegten Messbezug zuordnen; keine nähere Geometrie oder Rechtsdefinition ergänzen.',
    'materials': 'Stoffbezug der einzelnen Aussage; keine Haltung oder Bewirtschaftung aus der Materialherkunft ableiten. Einschränkungen und Zulassung bleiben quellengebunden.',
    'methods': 'Verfahren der einzelnen Aussage; Bedingungen, Alternativen und Gerätevorgaben bleiben am Fakt beziehungsweise in der Regel.',
    'events': 'Zeitlicher Anknüpfungspunkt, keine eigenständige Pflicht zur Durchführung. Anfang, Ende, Frist und Wiederholung bleiben verschiedene Zeitrollen.',
    'bases': 'Bezugsgröße der konkreten Aussage; Ein- und Ausschlüsse ergeben sich aus der Quellenfassung. Keine tatsächliche Flächenausstattung eines Betriebs behaupten.',
}


def subject_vocabulary():
    """Build the sole authored role vocabulary; data/vocabularies is its export."""
    roles = {group: role for role, group in ROLE_GROUPS.items()}
    result = {'version': '2'}
    for group, (labels, definitions) in CONCEPT_GROUPS.items():
        if set(labels) != set(definitions):
            raise ValueError('Every concept needs one definition: ' + group)
        result[group] = [
            {'id': identifier, 'role': roles[group], 'label': label,
             'definition': definitions[identifier],
             'scope_note': SCOPE_NOTES.get((group, identifier), DEFAULT_SCOPE_NOTES[group]),
             'aliases': list(ALIASES.get(group, {}).get(identifier, [])),
             'hidden_aliases': list(HIDDEN_ALIASES.get(group, {}).get(identifier, [])),
             'parents': list(PARENTS.get(group, {}).get(identifier, []))}
            for identifier, label in labels.items()
        ]
    return result


def concept_token(value):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', value).strip()).casefold()


@lru_cache(maxsize=None)
def _concept_lookup(group):
    candidates = {}
    for row in subject_vocabulary().get(group, []):
        for name in [row['id'], row['label'], *row['aliases'], *row['hidden_aliases']]:
            candidates.setdefault(concept_token(name), set()).add(row['id'])
    return {token: next(iter(ids)) for token, ids in candidates.items() if len(ids) == 1}


def canonical_concept(role, value):
    """Resolve only exact, unambiguous role-local names; never fuzzy-match text."""
    if not isinstance(value, str):
        return None
    return _concept_lookup(ROLE_GROUPS.get(role, role)).get(concept_token(value))


def canonical_basis(value):
    return canonical_concept('basis', value)


def canonical_event(value):
    return canonical_concept('event', value)

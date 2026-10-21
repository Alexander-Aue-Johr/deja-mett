"""Conservative subject roles and grouping for data authoring and validation."""

import re
try:
    from .subject_vocabulary import (
        TOPICS, ACTIONS, OBJECTS, PROPERTIES, REFERENCES, MATERIALS, METHODS,
        canonical_concept, canonical_basis, canonical_event,
    )
except ImportError:
    from subject_vocabulary import (
        TOPICS, ACTIONS, OBJECTS, PROPERTIES, REFERENCES, MATERIALS, METHODS,
        canonical_concept, canonical_basis, canonical_event,
    )

VERSION = '2'

def is_active(requirement):
    return requirement.get('lifecycle', {}).get('status') != 'superseded'

TOPIC_PATTERNS = [
    ('legal_sanctions', r'geldbuß|geldbus|freiheitsstraf|tagessätz|tagessatz|strafrecht|vorbestraf|strafschwelle|straftat|verurteil'),
    ('funding_combinations', r'kombin|grundleistung|grundmaßnahme|zusatzleistung|grundförderung|kombinationspartner|matrixsymbol|nur in verbindung mit|erforderliche begleitmaßnahme'),
    ('funding_reductions', r'sanktion|kürzung|kürzen|gekürzt|bewertungsstufe|tabellenstufe [iv0]|förderfolge|zahlungsfolge|nicht ausgezahlt|nichtauszahlung|abweichung|unterschreitung des flächenumfangs|rückforderung|rückzahlung'),
    ('documentation', r'melden|meldung|meldetermin|nachweis|dokument|aufzeichn|aufbewahr|beleg|mitteilung|mitteilen|anzeige|anzeigen|schlagkartei|begehungsprotokoll|informieren|weinbaukartei|verträge.*vorlegen'),
    ('approvals', r'zustimmung|genehmigung|genehmigt|genehmigen|beratung|beraten|abstimm|gestattung'),
    ('eligibility', r'antragsteller|antragsberechtigt|antragsberechtigung|unternehmensgröße|unternehmenstyp|unternehmensart|kleinstunternehmen|kleine unternehmen|mittlere unternehmen|jahresumsatz|jahresbilanz|beschäftigt|betriebssitz|hofstelle|verbundene unternehmen|partnerunternehmen|unternehmen in schwierigkeiten|ausgeschlossene unternehmen|empfängerstatus|berechtigung zur durchführung|produktionsfaktoren'),
    ('applications', r'antrag|anträge|bewilligung|bewilligt|auswahlverfahren|vorhabenbeginn|vorhaben.*beginn|beihilfeempfänger|fördertatbestand|bewertungsblatt'),
    ('controls', r'kontroll|prüfung|prüfen|prüfungsrecht|vor.ort|inspektion|besichtigung|evaluier|einsicht in.*unterlagen'),
    ('terrain', r'hangneigung|höhenlage|neigung zum gewässer'),
    ('fertilisation', r'düng|dung(?:mittel|anfall)|nährstoff|stickstoff|phosph|kalkung|kalkdünger|gülle|jauche|festmist|wirtschaftsdünger|klärschlamm|dünge|fäkal|geflügelmist|gärreste|branntkalk|kalken'),
    ('plant_protection', r'pflanzenschutz|herbizid|insektizid|fungizid|bakterizid|psm\b|chemische.*bekämpfung|chemisch(?:-synthetisch)? (?:abspritzen|behandeln)|unkraut|beikraut|rodentizid|wachstumsregulator|nützling|trichogramma'),
    ('pond_management', r'teich|fisch|karpfen|schleie|bespann|einstau|abstau|fre(i|ie)wasser|winterstau|verland|sömmer|schwimmblatt|submersvegetation|ablaich'),
    ('mowing', r'mahd|mäh|(?<!durch)(?<!ab)schnitt(?!stelle)|gemäht|mähen'),
    ('grazing', r'beweid|weidezeit|weideperiode|weidefläche|weidenutzung|weidegang|weidehaltung|weidevieh|weideverbot|weideführung|weidepflege|vorweide|hütehaltung|hütefläche|behirt'),
    ('livestock_husbandry', r'\btier(?:e\b|en\b|zahl|bestand|besatz|halt|art)|vieh|besatz|mutterschaf|mutterziege|\b(?:rind(?:er|ern)?|schaf(?:e|en)?|ziege(?:n)?|pferd(?:e|en)?|esel|büffel)\b|raufutter|f[uü]tter|silage|\b(?:gv|rgv|gve|rgve)\b'),
    ('tree_management', r'baum|bäume|bäumen|streuobst|\bstamm\b|stammhöhe|stammumfang|stammdurchmesser|hochstamm|krone|obstbest|obstgehölz|obstart|totholz|beschirm'),
    ('hedge_management', r'hecke|gehölz|gehölze|sträucher|busch|entbusch'),
    ('soil_management', r'bodenbearbeit|boden bearbeit|boden.*bearbeiten|bearbeitungstiefe|eggen|striegel|walzen|pflüg|pflug|erosion|bodenuntersuch|bodengare|bodenqualität|ertragsmess|bodenverdicht|mulch.*direktsaat|\bemz\b|gefrorener boden|überschwemmter boden'),
    ('fallow_management', r'brache|brachleg|stillleg'),
    ('grassland_management', r'grünland.*um|um.*grünland|pflegeumbruch|grünland.*erneuer|erneuer.*grünland|grünlandentsteh|grasnarbe|dauergrünland'),
    ('sowing', r'aussaat|aussä|einsaat|neuansaat|ansaat|säen|saatgut|saatmisch|saatstärke|saatzeit|untersaat|nachsaat|begrün|ansäen|bestellen|neu bestellen|wildpflanzenmischung'),
    ('harvest_management', r'ernte|ernten|aufwuchs|stroh|stoppel|mulchen|mulchverbot|verwert'),
    ('crop_management', r'frucht|früchte|kultur|\banbau\b|anbauen|anbaufläche|getreide|legumin|mais|weizen|roggen|hafer|gerste|dinkel|klee|ackerbohne|luzerne|kartoffel|\breis\b|sommerung|winterung|reihenkultur'),
    ('habitat_conservation', r'lebensraum|lebensräum|biotop|kennart|artenschutz|brut|habitat|schutzgebiet|naturschutz|röhricht|wiesenbrüter|biodivers|vogelschutz|ffh|artenvielfalt'),
    ('water_management', r'gewässer|wasser|entwässer|bewässer|drain|überflut|vernäss'),
    ('land_use', r'nutzungsart|nutzungscode|nutzungsform|nutzungscod|gebietskuliss|förderkuliss|moorkuliss|vornutzung|landwirtschaftlich.*genutzt|landwirtschaftlich.*nutzbar|beihilfefähig|förderfähig'),
    ('organic_farming', r'ökolog|ökobetrieb|öko.betrieb|öko.vorgabe|öko.verordnung|ökologisch'),
    ('machinery', r'maschin|gerät|technik|motor|reifendruck|spezialschlepper'),
    ('management_timing', r'bewirtschaftungsruhe|bewirtschaftungszeit|bewirtschaften|bearbeitungszeit|pflegezeit|ruhezeit|pflegeverbot|frühjahrsbearbeitung|vegetationsperiode|hauptnutzung|nutzungszeit'),
    ('commitment', r'verpflicht|zweckbind|erhaltungsdauer|bindungsfrist|laufzeit|verzichtsdauer'),
    ('payments', r'präm|betrag|zahlung|auszahl|zuwendung|zuschuss|ausgab|beihilfe|kosten|förderhöhe|förderhöchst|fördersatz|förderung|finanzier|budget'),
    ('area_geometry', r'fläche|feldstück|flurstück|feldblock|breite|längenmaß|bewirtschaftungseinheit|grundstück|streifen'),
    ('legal_framework', r'rechtsgrund|richtlinie|gesetz|verordnung|vorschrift|geltung|inkraft|außerkraft|begriffsbestimmung|definition|nicht.*angewendet|\bgab\b|glöz|cross.compliance|konditionalität|nationales recht|grundanforderungen an die betriebsführung'),
]

def topic_for(fact, label):
    text = label.lower()
    dimension = fact.get('dimension') or fact.get('kind')
    # Individually checked subjects where the actor/crop noun would otherwise
    # obscure the main statement (purchase or payment). Original labels persist.
    specific_topics = {
        'Saatgut als Antragsteller zukaufen': 'sowing',
        'Flächen- und tierbezogene Maßnahmen werden jährlich gezahlt': 'payments',
        'Zusätzliche Zwischenfruchtfläche nach E bewilligen und auszahlen': 'payments',
        'Auszahlung der Zusatzleistungen P11, P12, Q01, Q05 und Q24 im Nulljahr': 'payments',
        'Förderfähige Pflegeschnitte je Streuobstbaum': 'tree_management',
        'Problempflanzen vor dem Schnittzeitpunkt bekämpfen': 'plant_protection',
        'Problempflanzen vor Schnittzeitpunkt bzw. während G/D26-Ruhe bekämpfen': 'plant_protection',
    }
    if label in specific_topics:
        return specific_topics[label]
    # Already-typed specialist dimensions disambiguate shared vocabulary such
    # as phosphorus in feed versus phosphorus in fertiliser.
    specialist_topics = {'feed_composition': 'livestock_husbandry', 'fertilizer_composition': 'fertilisation',
                         'machine_capability': 'machinery', 'organism_density': 'plant_protection',
                         'tree_density': 'tree_management', 'slope': 'terrain', 'control_share': 'controls'}
    if dimension in specialist_topics:
        return specialist_topics[dimension]
    if dimension in ('length', 'distance') and re.search(r'abstand|abstandszone|entfernung', text):
        return 'spatial_distances'
    if dimension in ('length', 'width') and re.search(r'kronenbreite.*dämme', text):
        return 'area_geometry'
    if re.search(r'futterkohl.*saat', text):
        return 'sowing'
    for topic, pattern in TOPIC_PATTERNS:
        if re.search(pattern, text):
            return topic
    if dimension in ('date', 'duration', 'frequency', 'calendar_year', 'planting_year'):
        return 'temporal_details'
    if dimension in ('area', 'length', 'width', 'width_ratio', 'distance'):
        return 'area_geometry'
    if dimension in ('animal_count', 'livestock_units', 'stocking_density'):
        return 'livestock_husbandry'
    if dimension == 'slope':
        return 'terrain'
    if dimension in ('money', 'grant_amount', 'funding_amount', 'payment_amount', 'payment_threshold', 'payment_rate', 'payment_area_band', 'payment_deduction', 'investment_amount'):
        return 'payments'
    if dimension in ('legal_penalty_amount', 'legal_penalty_duration', 'legal_penalty_count'):
        return 'legal_sanctions'
    if dimension in ('quantity', 'percentage', 'area_share', 'count', 'density', 'canopy_share', 'control_share'):
        return 'quantitative_details'
    return 'other'

SIMPLE_ACTIONS = {
    'Pflanzenschutzmittel einsetzen': 'apply_pesticides',
    'Herbizide einsetzen': 'apply_pesticides',
    'Chemische Pflanzenschutzmittel einsetzen': 'apply_pesticides',
    'Flächendeckenden chemischen Pflanzenschutz einsetzen': 'apply_pesticides',
    'Düngemittel ausbringen': 'fertilise', 'Mineraldünger ausbringen': 'fertilise',
    'Wirtschaftsdünger ausbringen': 'fertilise', 'Klärschlamm ausbringen': 'fertilise',
    'Grünstreifen düngen': 'fertilise', 'Grünstreifen düngen, außer Kalkung': 'fertilise',
    'Mineralische Stickstoffdünger einsetzen': 'fertilise', 'Jegliche Stickstoffdünger einsetzen': 'fertilise',
    'Mähen': 'mow', 'Mähen: Häufigkeit': 'mow', 'Beweiden': 'graze',
    'Aussäen': 'sow', 'Aussaat': 'sow', 'Ernten': 'harvest', 'Mulchen': 'mulch',
    'Mähgut abfahren': 'remove_cuttings', 'Fische besetzen': 'stock_fish',
    'Tiere zufüttern': 'feed_animals', 'Boden bearbeiten': 'till',
    'Bodenbearbeitung': 'till', 'Ackerfläche brachlegen': 'fallow',
    'Pflegeumbruch durchführen': 'renew_grassland',
    'Streuobstbäume erhalten': 'maintain', 'Nachweise dokumentieren': 'document',
    'Förderantrag stellen': 'apply_for_funding', 'Walzen': 'roll',
}

SIMPLE_OBJECTS = {
    'Grünstreifen düngen': 'grass_strip', 'Grünstreifen düngen, außer Kalkung': 'grass_strip',
    'Ackerfläche brachlegen': 'arable_land', 'Fische besetzen': 'fish_stock',
    'Tiere zufüttern': 'livestock', 'Boden bearbeiten': 'soil', 'Bodenbearbeitung': 'soil',
    'Streuobstbäume erhalten': 'orchard_tree', 'Nachweise dokumentieren': 'administrative_record',
    'Förderantrag stellen': 'funding_application', 'Baumbestand': 'tree_stock',
    'Flächengröße': 'land_parcel', 'Feldstückgröße': 'land_parcel',
    'Betriebsfläche': 'holding', 'Hauptfruchtarten': 'main_crop',
    'Verschiedene Hauptfruchtarten': 'main_crop',
}

DIMENSION_PROPERTIES = {
    'area': 'area_size', 'payment_area_band': 'area_size', 'percentage': 'share',
    'area_share': 'share', 'width_ratio': 'share', 'canopy_share': 'share', 'control_share': 'share',
    'stocking_density': 'stocking_density', 'tree_density': 'density_per_area', 'organism_density': 'density_per_area',
    'animal_count': 'count', 'count': 'count', 'application_count': 'count',
    'employee_count': 'count', 'legal_penalty_count': 'count',
    'crop_count': 'species_count', 'crop_species_count': 'species_count',
    'date': 'date', 'calendar_year': 'date', 'planting_year': 'date',
    'duration': 'duration', 'legal_penalty_duration': 'duration', 'frequency': 'frequency',
    'soil_quality': 'soil_quality', 'machine_capability': 'technical_capability',
    'species_growth_capability': 'growth_capability', 'slope': 'slope',
    'feed_composition': 'composition', 'fertilizer_composition': 'composition',
    'money': 'amount', 'grant_amount': 'amount', 'funding_amount': 'amount',
    'investment_amount': 'amount', 'payment_amount': 'amount',
    'payment_deduction': 'amount', 'payment_threshold': 'amount',
    'legal_penalty_amount': 'amount', 'mass': 'mass',
}

# Whole, authored subject formulations with one clear main activity. These are
# not a scan over evidence paragraphs, and deliberately omit compound actions,
# regulatory cross-references, payment consequences and mere material origins.
EXPLICIT_ACTION_LABELS = {
    'fertilise': (
        'Düngen', 'Düngemittel anwenden', 'Teich düngen', 'Jegliche Düngung',
        'Mineraldüngung', 'Organische Düngemittel ausbringen',
        'Flüssige organische Düngemittel einsetzen', 'Flüssige organische Düngemittel ausbringen',
        'Mineralische Düngemittel mit wesentlichem Stickstoffgehalt einsetzen',
        'Chemisch-synthetische Düngemittel einsetzen', 'Erhaltungsdüngung ausbringen',
        'Mit mineralischem Ergänzungsdünger Schwefel düngen',
        'Geflügelmist einsetzen', 'Gärreste einsetzen', 'Ätzende Düngemittel ausbringen',
        'Düngemittel mit wesentlichem Phosphatgehalt ausbringen',
        'Düngemittel mit geeigneter Technik direkt in Boden einbringen',
    ),
    'lime': (
        'Kalkung ohne vorherige Zustimmung der uNB durchführen',
        'Abgelassenen Teichboden oder Verlandungsbereiche kalken',
        'Im Frühjahr mit Branntkalk kalken', 'Frühjahrskalkung mit Branntkalk',
        'Kalkdünger mit <2 % P2O5 auf gefrorenem Boden ausbringen',
    ),
    'apply_pesticides': (
        'Chemisch-synthetische Pflanzenschutzmittel einsetzen', 'Chemische Pflanzenschutzmittel anwenden',
        'Chemische Pflanzenschutzmittel flächig einsetzen',
        'Chemischen Pflanzenschutz einsetzen', 'Chemischer Pflanzenschutz',
        'Chemische Einzelpflanzenbehandlung durchführen', 'Einzelpflanzen mit Pflanzenschutzmitteln behandeln',
        'Pflanzenschutzmittel auf dem Dauergrünland einsetzen', 'Pflanzenschutzmittel auf Buntbrachen ausbringen',
        'Pflanzenschutzmittel auf Wildpflanzenflächen einsetzen', 'Pflanzenschutzmittel auf der Stoppelbrache einsetzen',
        'Zwischenfrucht chemisch mit Pflanzenschutzmitteln behandeln',
        'Zwischenfrucht oder beibehaltene Untersaat mit Pflanzenschutzmitteln behandeln',
        'Winterzwischenfrucht gezielt chemisch abspritzen', 'Zwischenfrucht chemisch behandeln',
        'Winterzwischenfrucht im Frühjahr chemisch abspritzen', 'Obstbäume chemisch-synthetisch behandeln',
        'Pflanzenschutzmittel außer fungiziden Saatgutbeizen einsetzen',
        'Fungizide Saatgutbeizen einsetzen', 'Rodentizide einsetzen',
        'Genehmigte Pflanzenschutzbehandlung durchführen',
        'Nur nach Richtlinien des integrierten Obstbaus zugelassene Herbizide verwenden',
    ),
    'mow': (
        'Röhricht abschnittweise mähen', 'Röhricht mähen', 'Röhricht mähen – abschnittweise',
        'Mit Messermähwerk mähen', 'Grünland mähen', 'Von Hand mähen', 'Jede Teilfläche mähen',
        'Grünstreifen mähen', 'Vollständig mähen', 'Aufwuchs mähen', 'Fläche mähen',
        'Erste Mahd ab dem höhenabhängigen Tabellentermin durchführen',
        'Erste Mahd vor dem höhenabhängigen Tabellentermin durchführen', 'Nachmahd im Regelfall durchführen',
    ),
    'graze': (
        'Beweiden durch Hüteschafhaltung', 'Beweiden durch traditionelle Hüteschafhaltung',
        'Durch Hüteschafhaltung beweiden', 'Zusätzlich zur Mähnutzung beweiden',
        'Vorweide durchführen', 'Vorweide der Fläche durchführen', 'Mit zulässigen Tierarten beweiden',
        'Almen/Alpen mit Rindern beweiden', 'Mit Ziegen beweiden', 'Grünstreifen beweiden',
        'Sonstige Beweidung (z. B. mit Rindern)', 'Sonstige Beweidung (z. B. mit Rindern oder Pferchung)',
        'Zwischenfrucht vor 16. Februar beweiden', 'Winterbeweidung', 'Fläche beweiden',
        'Winterbeweidung im Rahmen der bewilligten Ausnahme vornehmen',
        'Beweidung im Regelfall durchführen', 'Nachbeweidung im Regelfall durchführen', 'Im Winter beweiden',
        'Extensive Weidenutzung durch die im Titel benannten Tierarten',
    ),
    'remove_cuttings': ('Mähgut von der Fläche abfahren', 'Mähgut im Regelfall entfernen', 'Mähgut des Saumstreifens abräumen'),
    'mulch': ('Mulchen mit Zerkleinerung und ganzflächiger Verteilung', 'Fläche beim ersten Schnitt mulchen', 'Beim ersten Schnitt mulchen'),
    'sow': ('Fläche neu bestellen', 'Grünstreifen gezielt einsäen', 'Untersaat anlegen', 'Winterbegrünung gezielt neu ansäen',
            'Herbsteinsaat nach Ernte der Hauptkultur im Vorjahr vornehmen', 'Einsaat mit genehmigter abweichender Frist vornehmen'),
    'till': ('Boden über notwendige Nachsaat hinaus bearbeiten', 'Boden über eine gegebenenfalls notwendige Nachsaat hinaus bearbeiten'),
    'feed_animals': ('Grund- und Kraftfutter zufüttern', 'Grund- oder Kraftfutter auf Förderflächen zufüttern'),
    'convert_grassland': ('Grünland umwandeln oder umbrechen', 'Dauergrünland umbrechen', 'Geförderte Grünlandfläche umbrechen'),
    'fallow': ('Fläche brachlegen',),
    'maintain': ('Verlandungszone erhalten', 'Grünstreifen beibehalten', 'Digitalisierten Grünstreifen beibehalten',
                 'Schwimmblatt- und Submersvegetation erhalten', 'Bestehende Begrünung beibehalten', 'Bäume pflegen'),
    'report': ('Erfüllung oder Termin melden', 'Mahd und Abfuhr melden',
               'AELF über gescheiterte Bestandesetablierung informieren'),
    'obtain_approval': ('Vorherige uNB-Zustimmung zur Freiwasserkalkung einholen',),
    'retain_documents': ('Fördernotwendige Unterlagen aufbewahren', 'Belege für die Saatmischung vorhalten'),
    'request_payment': ('Auszahlung erst nach Durchführung des Vorhabens beantragen',
                        'Jährlichen Auszahlungs- bzw. Zahlungsantrag stellen',
                        'Jährlichen Zahlungs- oder Auszahlungsantrag stellen',
                        'Nach Maßnahmenabschluss Zahlungsantrag / Verwendungsnachweis stellen',
                        'Zahlungsantrag/Verwendungsnachweis nach Abschluss vorlegen'),
    'repay_funding': ('Zu Unrecht gewährte Zuwendungen zurückzahlen',),
    'maintain_pasture': ('Sonstige zulässige Weidepflege im Regelfall durchführen',),
    'use_biomass': ('Aufwuchs nutzen',),
    'prune': ('Förderfähige Pflegeschnitte je Streuobstbaum',),
    'control_problem_plants': ('Problempflanzen vor dem Schnittzeitpunkt bekämpfen',
                               'Problempflanzen vor Schnittzeitpunkt bzw. während G/D26-Ruhe bekämpfen'),
}
for _action, _labels in EXPLICIT_ACTION_LABELS.items():
    SIMPLE_ACTIONS.update({_label: _action for _label in _labels})
SIMPLE_OBJECTS.update({
    'Teich düngen': 'pond', 'Grünland mähen': 'grassland',
    'Grünstreifen mähen': 'grass_strip', 'Grünstreifen beweiden': 'grass_strip',
    'Grünstreifen beibehalten': 'grass_strip', 'Digitalisierten Grünstreifen beibehalten': 'grass_strip',
    'Röhricht abschnittweise mähen': 'reed_bed', 'Röhricht mähen': 'reed_bed',
    'Röhricht mähen – abschnittweise': 'reed_bed', 'Bäume pflegen': 'tree_stock',
    'Dauergrünland umbrechen': 'permanent_grassland',
    'Grünland umwandeln oder umbrechen': 'grassland', 'Geförderte Grünlandfläche umbrechen': 'grassland',
    'Fläche brachlegen': 'land_parcel', 'Teich bespannen': 'pond', 'Teich sömmern': 'pond',
    'Auszahlung der Zusatzleistungen P11, P12, Q01, Q05 und Q24 im Nulljahr': 'payment',
})
# Material can itself be the subject of an occurrence/receipt condition. It
# does not require, and must not invent, an application activity.
EXPLICIT_SUBJECT_ROLES = {
    'Jährlicher Anfall oder Aufnahme betriebseigener organischer Düngemittel': {'material': 'organic_fertiliser'},
}
MATERIAL_LABELS = {
    'mineral_fertiliser': ('Mineraldünger ausbringen', 'Mineraldüngung'),
    'chemical_synthetic_fertiliser': ('Chemisch-synthetische Düngemittel einsetzen',),
    'organic_fertiliser': ('Organische Düngemittel ausbringen',),
    'farm_manure': ('Wirtschaftsdünger ausbringen',),
    'liquid_organic_fertiliser': ('Flüssige organische Düngemittel einsetzen', 'Flüssige organische Düngemittel ausbringen'),
    'mineral_nitrogen_fertiliser': ('Mineralische Stickstoffdünger einsetzen', 'Mineralische Düngemittel mit wesentlichem Stickstoffgehalt einsetzen'),
    'nitrogen_fertiliser': ('Jegliche Stickstoffdünger einsetzen',),
    'phosphate_fertiliser': ('Düngemittel mit wesentlichem Phosphatgehalt ausbringen',),
    'sewage_sludge': ('Klärschlamm ausbringen',), 'poultry_manure': ('Geflügelmist einsetzen',),
    'digestate': ('Gärreste einsetzen',), 'herbicide': ('Herbizide einsetzen', 'Nur nach Richtlinien des integrierten Obstbaus zugelassene Herbizide verwenden'),
    'chemical_pesticide': ('Chemische Pflanzenschutzmittel einsetzen', 'Chemische Pflanzenschutzmittel anwenden',
                          'Chemische Pflanzenschutzmittel flächig einsetzen',
                          'Chemisch-synthetische Pflanzenschutzmittel einsetzen', 'Flächendeckenden chemischen Pflanzenschutz einsetzen'),
    'fungicide_seed_treatment': ('Fungizide Saatgutbeizen einsetzen',), 'rodenticide': ('Rodentizide einsetzen',),
}
METHOD_LABELS = {
    'spot_treatment': ('Chemische Einzelpflanzenbehandlung durchführen', 'Einzelpflanzen mit Pflanzenschutzmitteln behandeln'),
    'blanket_application': ('Flächendeckenden chemischen Pflanzenschutz einsetzen', 'Chemische Pflanzenschutzmittel flächig einsetzen'),
    'shepherding': ('Beweiden durch Hüteschafhaltung', 'Beweiden durch traditionelle Hüteschafhaltung', 'Durch Hüteschafhaltung beweiden'),
    'manual': ('Von Hand mähen',), 'bar_mower': ('Mit Messermähwerk mähen',),
    'sectional_mowing': ('Röhricht abschnittweise mähen', 'Röhricht mähen – abschnittweise'),
}


def normalized_subject(fact, requirement_id=''):
    """Prepare a V2 role mapping without changing source or asserting review.

    Existing valid authored roles take priority. New role suggestions use exact
    subject formulations and existing typed fields, never a whole evidence
    paragraph. ``mapped`` describes the identified roles only; source accuracy,
    applicability and human approval remain separate checks.
    """
    subject = fact.get('subject', '')
    label = subject.get('label', '') if isinstance(subject, dict) else subject
    label = label if isinstance(label, str) else ''
    text = label.casefold()
    dimension = fact.get('dimension') or fact.get('kind')
    previous = subject.get('normalized', {}) if isinstance(subject, dict) else {}
    previous = previous if isinstance(previous, dict) else {}
    topic = previous.get('topic') if previous.get('topic') in TOPICS else topic_for(fact, label)
    result = {'version': VERSION, 'status': 'grouped', 'mapping_status': 'partial', 'topic': topic}
    role_values = {'action': ACTIONS, 'object': OBJECTS, 'property': PROPERTIES,
                   'reference': REFERENCES, 'material': MATERIALS, 'method': METHODS}
    for role, values in role_values.items():
        if previous.get(role) in values:
            result[role] = previous[role]
    for key in ('display_label', 'aggregation', 'qualifiers'):
        if key in previous:
            # A copy prevents later edits of the new profile from mutating the
            # caller's old object. Stored quantities remain on the source fact.
            import copy
            result[key] = copy.deepcopy(previous[key])
    if label == 'date':
        result.setdefault('display_label', 'Datum')
    is_activity = fact.get('kind') in ('action', 'frequency') or fact.get('kind') is None
    identified_action = SIMPLE_ACTIONS.get(label) if is_activity else None
    if identified_action is None and is_activity:
        identified_action = canonical_concept('action', label)
    if identified_action:
        result.setdefault('action', identified_action)
    if label in SIMPLE_OBJECTS:
        result.setdefault('object', SIMPLE_OBJECTS[label])
    for role, identifier in EXPLICIT_SUBJECT_ROLES.get(label, {}).items():
        result.setdefault(role, identifier)
    if dimension in DIMENSION_PROPERTIES:
        result.setdefault('property', DIMENSION_PROPERTIES[dimension])
    if dimension in ('length', 'distance', 'width'):
        result.setdefault('property', ('distance' if re.search(r'abstand|abstandszone|entfernung', text) else
                                      'width' if 'breite' in text else
                                      'height' if re.search(r'höhe|höhenlage', text) else
                                      'circumference' if 'umfang' in text else 'length_extent'))
    if 'hangneigung' in text and dimension in ('slope', 'percentage') and 'property' not in previous:
        result['property'] = 'slope'
    if label.startswith('Abstandszone ') and dimension == 'length':
        result.setdefault('object', 'distance_zone')
    if 'reference' not in result:
        if 'böschungsoberkante' in text and result.get('property') in ('distance', 'slope'):
            result['reference'] = 'bank_top'
        elif result.get('property') in ('slope', 'distance') and 'zum gewässer' in text:
            result['reference'] = 'water_body'
        elif 'über nn' in text:
            result['reference'] = 'sea_level'
    if requirement_id == 'req-v4-byh-2015-steep-slope-phosphate' and label.startswith('Abstandszone '):
        result.setdefault('reference', 'bank_top')
    if 'property' in result and 'object' not in result:
        candidates = set()
        for pattern, object_id in [
            (r'streuobst', 'orchard_tree'), (r'hauptfruchtart', 'main_crop'),
            (r'saatgut|saatmisch', 'seed_mixture'), (r'fischbesatz|fischbestand|karpfen|schleie', 'fish_stock'),
            (r'ackerfläche|ackerland', 'arable_land'), (r'dauergrünland', 'permanent_grassland'),
            (r'grünstreifen', 'grass_strip'), (r'tierbestand|mutterschaf|mutterziege|tierzahl', 'livestock'),
            (r'feldstück|maßnahmenfläche', 'land_parcel'),
        ]:
            if re.search(pattern, text):
                candidates.add(object_id)
        if len(candidates) == 1:
            result['object'] = candidates.pop()
    if result.get('action'):
        for identifier, labels in MATERIAL_LABELS.items():
            if label in labels:
                result.setdefault('material', identifier)
        for identifier, labels in METHOD_LABELS.items():
            if label in labels:
                result.setdefault('method', identifier)
    explicit_method = fact.get('method')
    if not explicit_method and isinstance(fact.get('action'), dict):
        explicit_method = fact['action'].get('method')
    method = canonical_concept('method', explicit_method)
    if method:
        result.setdefault('method', method)
    scope = fact.get('scope', {})
    scope = scope if isinstance(scope, dict) else {}
    if 'qualifiers' not in result:
        qualifiers = []
        if result.get('property') == 'slope' and isinstance(scope.get('assessment_distance_m'), (int, float)) and not isinstance(scope.get('assessment_distance_m'), bool):
            qualifiers.append({'role': 'assessment_distance', 'operator': 'lte',
                               'value': scope['assessment_distance_m'], 'unit': 'm', 'reference': 'water_body'})
        height = scope.get('measurement_height')
        if isinstance(height, dict) and isinstance(height.get('value'), (int, float)) and not isinstance(height.get('value'), bool) and height.get('unit') in ('m', 'cm', 'mm'):
            qualifiers.append({'role': 'measurement_height', 'operator': 'eq',
                               'value': height['value'], 'unit': height['unit'], 'reference': 'ground_level'})
        if qualifiers:
            result['qualifiers'] = qualifiers
    if result.get('property') in ('slope', 'distance') and 'durchschnitt' in text:
        result.setdefault('aggregation', 'mean')
    if 'property' in result and fact.get('aggregation') in ('Jahresdurchschnitt', 'annual_average'):
        result.setdefault('aggregation', 'mean')
    if any(key in result for key in ('action', 'object', 'property', 'material', 'method', 'qualifiers')):
        result['status'] = 'decomposed'
        # A missing core activity or an unspecific property-only assignment stays
        # explicitly partial. This is not a source/human review decision.
        if identified_action or (previous.get('action') in ACTIONS) or canonical_concept('object', label) or canonical_concept('property', label):
            result['mapping_status'] = 'mapped'
    elif result['topic'] == 'other':
        result['status'] = 'verbatim'
        result['mapping_status'] = 'unresolved'
    if previous.get('version') == VERSION and previous.get('mapping_status') in ('mapped', 'partial', 'unresolved'):
        # Preserve a deliberately narrower authored coverage decision, while a
        # formerly unresolved mapping can improve only when roles were added.
        if previous.get('mapping_status') == 'partial' or set(result).issubset(set(previous) | {'mapping_status'}):
            result['mapping_status'] = previous['mapping_status']
    return result

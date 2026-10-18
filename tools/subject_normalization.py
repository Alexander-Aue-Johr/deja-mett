"""Conservative subject roles and grouping for data authoring and validation."""








import re

VERSION = '1'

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
    'area_share': 'share', 'canopy_share': 'share', 'control_share': 'share',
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

def normalized_subject(fact, requirement_id=''):
    subject = fact.get('subject', '')
    label = subject.get('label', '') if isinstance(subject, dict) else subject
    text = label.casefold()
    dimension = fact.get('dimension') or fact.get('kind')
    result = {'version': VERSION, 'status': 'grouped', 'topic': topic_for(fact, label)}
    if label == 'date':
        result['display_label'] = 'Datum'
    # Exact phrase matches only. Complex conjunctions/conditions remain verbatim.
    if label in SIMPLE_ACTIONS:
        result['action'] = SIMPLE_ACTIONS[label]
    if label in SIMPLE_OBJECTS:
        result['object'] = SIMPLE_OBJECTS[label]
    if dimension in DIMENSION_PROPERTIES:
        result['property'] = DIMENSION_PROPERTIES[dimension]
    if dimension in ('length', 'distance', 'width'):
        result['property'] = ('distance' if re.search(r'abstand|abstandszone|entfernung', text) else
                              'width' if 'breite' in text else
                              'height' if re.search(r'höhe|höhenlage', text) else
                              'circumference' if 'umfang' in text else 'length_extent')
    if 'hangneigung' in text and dimension in ('slope', 'percentage'):
        result['property'] = 'slope'
    if label.startswith('Abstandszone ') and dimension == 'length':
        result['object'] = 'distance_zone'
    if 'böschungsoberkante' in text and result.get('property') in ('distance', 'slope'):
        result['reference'] = 'bank_top'
    elif result.get('property') in ('slope', 'distance') and 'zum gewässer' in text:
        result['reference'] = 'water_body'
    elif 'über nn' in text:
        result['reference'] = 'sea_level'
    if requirement_id == 'req-v4-byh-2015-steep-slope-phosphate' and label.startswith('Abstandszone '):
        # The original source explicitly locates both bands from the bank top.
        result['reference'] = 'bank_top'
    # A safe object is added to quantitative facts only when the label names one
    # object class. Mixed conversion/exception subjects are not split by keywords.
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
    context = ' '.join([label, str(fact.get('context', '')), str(fact.get('scope', {}).get('basis', ''))])
    if result.get('action') == 'fertilise' and result.get('object') == 'grass_strip' and re.search(r'(?:ausgenommen|außer) kalkung', context, re.I):
        result['exceptions'] = [{'action': 'lime'}]
    # These qualifiers reuse explicit existing numeric scope fields. Main fact
    # values stay in operator/value/max_value/unit, never duplicated here.
    scope = fact.get('scope', {})
    qualifiers = []
    if result.get('property') == 'slope' and isinstance(scope.get('assessment_distance_m'), (int, float)):
        qualifiers.append({'role': 'assessment_distance', 'operator': 'lte',
                           'value': scope['assessment_distance_m'], 'unit': 'm', 'reference': 'water_body'})
    if result.get('property') == 'slope' and 'durchschnitt' in text:
        result['aggregation'] = 'mean'
    if result.get('property') == 'distance' and 'durchschnitt' in text:
        result['aggregation'] = 'mean'
    if 'property' in result and fact.get('aggregation') in ('Jahresdurchschnitt', 'annual_average'):
        # The annual time basis is already explicit in the original aggregation.
        # 'jährlich' is recurrence, not an averaging instruction, and is excluded.
        result['aggregation'] = 'mean'
    height = scope.get('measurement_height')
    if isinstance(height, dict) and isinstance(height.get('value'), (int, float)) and height.get('unit') in ('m', 'cm', 'mm'):
        qualifiers.append({'role': 'measurement_height', 'operator': 'eq',
                           'value': height['value'], 'unit': height['unit'], 'reference': 'ground_level'})
    if qualifiers:
        result['qualifiers'] = qualifiers
    if any(key in result for key in ('action', 'object', 'property', 'qualifiers')):
        result['status'] = 'decomposed'
    elif result['topic'] == 'other':
        result['status'] = 'verbatim'
    return result

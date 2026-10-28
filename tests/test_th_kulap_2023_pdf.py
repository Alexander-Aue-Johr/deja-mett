"""Optional original-PDF checks, independent of the always-run data tests."""
import re
import unittest
from th_kulap_2023_support import PDF

try:
    import pymupdf
except ImportError:
    pymupdf = None


@unittest.skipIf(pymupdf is None, 'PyMuPDF unavailable; original-PDF checks not executed')
class OriginalPDFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = pymupdf.open(PDF)

    @classmethod
    def tearDownClass(cls):
        cls.doc.close()

    def page(self, number):
        return self.doc[number - 1].get_text()

    def test_page_count(self):
        self.assertEqual(len(self.doc), 56)

    def test_pdf_anlage9_mindestnutzung_is_independent_of_certificate_and_has_exception(self):
        src=self.page(45)
        for token in ('Mindestnutzung als eigenes Förderkriterium',
                      'nicht aus dem Nachweis der erfolgreichen Teilnahme',
                      'Ernte durchgeführt werden', 'Ausgenommen von der Pflicht zur',
                      'Sind mehrere Schnitte möglich', 'mindestens ein Aufwuchs'):
            self.assertIn(token,src)

    def test_pdf_source_exact_planting_density_and_proper_land_basis(self):
        src=self.page(45)
        for txt,value in [('Walnüsse',44),('Süßkirsche',100),('Holunder',300)]:
            self.assertRegex(src, re.escape(txt)+r'\s+'+str(value))
        self.assertIn('ohne die technologisch bedingt für Vorgewende',src)

    def test_pdf_oel1_uses_source_conversion_periods_not_oel2(self):
        src=self.page(45)
        self.assertIn('rück-\nwirkende Verkürzung des Umstellungszeitraumes',src)
        self.assertIn('drei Jahre bei anderen mehrjährigen Kulturen',src)

    def test_pdf_stage5_scope_and_full_holding_recovery(self):
        src=self.page(56)
        self.assertRegex(src,r'Stufe 5 erreicht, bezieht sich diese bei\s+den Maßnahmen SG, E2 sowie ÖL1 und ÖL2')
        self.assertIn('Gesamtbewilligung des Betriebes',src)
        self.assertIn('Rückforderung der jeweils in den Vorjahren',src)

    def test_pdf_h_conversion_uses_anlage6_and_not_k1(self):
        src=self.page(31)
        self.assertIn('für die Maßnahme H (Hüteschafhaltung',src)
        self.assertRegex(src,r'Schafe und Ziegen der Altersklasse über\s+zehn Monate')
        self.assertIn('0,15 GVE',src)

    def test_pdf_unb_stated_for_k2_but_not_unconditionally_for_k1(self):
        p6=self.page(6)
        self.assertIn('G, K2, F1, F2, F3 und S',p6)
        p20=self.page(20)
        self.assertIn('Bei 6 Kennarten',p20)
        self.assertIn('Förderunschädlichkeitsbestätigung der UNB',p20)

    def test_combination_legend(self):
        self.assertIn('Zahlung nur der höheren Zuwendung', self.page(25))

    def test_hamster_text_boundaries_are_supported_by_original_numbered_points(self):
        f1 = self.doc[21].get_text(clip=pymupdf.Rect(40, 500, 300, 640))
        self.assertIn('4. Verzicht auf die Ausbringung von Gülle und Jauche.', f1)
        self.assertRegex(f1, r'5\. Dokumentation von Art und Datum')
        f3 = self.doc[22].get_text(clip=pymupdf.Rect(40, 535, 305, 605))
        self.assertRegex(f3, r'5\. Bewirtschaftungsruhe im Zeitraum vom 21\. April bis zum\s+31\. Januar des darauffolgenden Kalenderjahres\.')
        self.assertRegex(f3, r'6\. Dokumentation von Art und Datum')

    def test_common_land_rule_has_two_explicit_hamster_flower_strip_cases(self):
        source = self.page(4)
        self.assertRegex(source, r'Blühmischung der Maßnahme F2 oder F3')
        self.assertRegex(source, r'16\. November eines jeden Kalenderjahres')

    def test_annex12_records_keep_units_and_boundary_ages(self):
        source = self.page(53)
        for token in ['Menge in dt/ha', 'Reinnährstoff in Kg je ha',
                      'Ammonium jeweils Angabe in % OS', 'alle Tierarten']:
            self.assertIn(token, source)
        source = self.page(54)
        self.assertRegex(source, r'PFERD\s+Pferde und Esel über 6 Monate')
        self.assertRegex(source, r'FOHLEN\s+Pferde und Esel bis 6 Monate')

    def test_kennarten_original_x_columns_distinguish_all_42_source_rows(self):
        words = self.doc[41].get_text('words')
        numbers = [word for word in words
                   if word[4].isdigit() and 1 <= int(word[4]) <= 42
                   and 80 <= word[0] < 100 and word[1] > 210]
        self.assertEqual({int(word[4]) for word in numbers}, set(range(1, 43)))
        self.assertEqual(len(numbers), 42)
        marked = {'A': set(), 'B': set()}
        for number in numbers:
            row_y = (number[1] + number[3]) / 2
            for word in words:
                if word[4] != 'X' or abs((word[1] + word[3]) / 2 - row_y) > 5:
                    continue
                if 415 <= word[0] < 465:
                    marked['A'].add(int(number[4]))
                elif 475 <= word[0] < 515:
                    marked['B'].add(int(number[4]))
        self.assertEqual(marked['B'], set(range(1, 43)))
        self.assertEqual(len(marked['A']), 30)
        self.assertEqual(marked['B'] - marked['A'],
                         {3, 6, 13, 15, 17, 20, 22, 28, 30, 31, 34, 41})

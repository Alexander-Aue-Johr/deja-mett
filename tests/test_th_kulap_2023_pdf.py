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

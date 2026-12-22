from datetime import timedelta

from odoo.addons.account_edi.tests.common import AccountEdiTestCommon
from odoo.tests import tagged
from odoo.exceptions import UserError


@tagged('hn_remission', 'post_install', '-at_install')
class TestHNRemission(AccountEdiTestCommon):

    @classmethod
    def setUpClass(cls, chart_template_ref='l10n_hn.cuentas_plantilla', edi_format_ref=False):
        super().setUpClass(chart_template_ref=chart_template_ref, edi_format_ref=edi_format_ref)
        cls.remission = cls.env['stock.remission']
        cls.company = cls.env.user.company_id
        cls.company.country_id = cls.env.ref('base.hn')
        cls.journal = cls.env['account.journal'].search([
            ('type', '=', 'sale'), ('company_id', '=', cls.company.id)], limit=1)
        cls.journal.l10n_latam_use_documents = True
        cls.journal.l10n_hn_edi_fe_seq_id = cls.env.ref('l10n_hn_edi.sequence_electronic_invoice_0010001')

        cls.partner = cls.env.ref('base.res_partner_2')
        cls.invoice = cls.env['account.move'].create({
            'move_type': 'out_invoice',
            'journal_id': cls.journal.id,
            'partner_id': cls.partner.id,
            'company_id': cls.company.id,
            'invoice_line_ids': [0, 0, {
                'name': 'Line test',
                'quantity': 100.0,
                'price_unit': 100.0,
            }]
        })

    def test_invoice_flow(self):
        """Ensure that customer invoice flow is correct"""
        remission = self._prepare_remission()
        remission.action_load_lines()
        self.assertEqual(len(self.invoice.invoice_line_ids), len(remission.line_ids), 'Lines not copied correctly.')
        remission.action_post()
        self.assertEqual(remission.state, 'posted', 'Remission not posted.')

    def test_cai_stock_range(self):
        """Ensure that CAI ranges are corrects"""
        remission = self._prepare_remission()
        seq = remission.serie_id.sequence_id
        cai = seq.l10n_hn_edi_cai_id
        seq.number_next_actual = 100
        date = remission.date
        # end_date
        with self.assertRaises(UserError, msg="Fiscal date expired"):
            cai.authorization_end_date = date - timedelta(days=1)
            self.invoice.action_post()
        cai.authorization_end_date = date + timedelta(days=1)
        # start_date
        with self.assertRaises(UserError, msg="Fiscal date expired"):
            cai.authorization_date = date + timedelta(days=1)
            self.invoice.action_post()
        cai.authorization_date = date - timedelta(days=1)
        # max_number
        with self.assertRaises(UserError, msg="Fiscal correlative expired"):
            seq.l10n_hn_max_range_number = 99
            self.invoice.action_post()
        seq.l10n_hn_max_range_number = 110
        # min_number
        with self.assertRaises(UserError, msg="Fiscal correlative expired"):
            seq.l10n_hn_min_range_number = 101
            self.invoice.action_post()

    def _prepare_remission(self):
        self.invoice.l10n_latam_document_type_id = self.env.ref('l10n_hn_edi.sar_fact')
        self.invoice.action_post()
        self.assertEqual(self.invoice.state, 'posted', 'Invoice not posted.')
        return self.remission.create({
            'partner_id': self.partner.id,
            'serie_id': self.env.ref('l10n_hn_edi_stock.electronic_remission').id,
            'doc_origin_type': 'out_invoice',
            'company_id': self.company.id,
            'origin_invoice_ids': [(6, 0, self.invoice.ids)],
        })

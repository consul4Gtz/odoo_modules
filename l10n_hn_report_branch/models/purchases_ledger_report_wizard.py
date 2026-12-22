from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PurchasesLedgerReportWizard(models.TransientModel):
    _name = 'purchases_ledger.report.wizard'
    _description = 'Wizard para Generar Libro de Compras'

    start_date = fields.Date(string="Fecha de inicio", required=True)
    end_date = fields.Date(string="Fecha final", required=True)
    company_id = fields.Many2one('res.company', string="Compañía", required=True, default=lambda self: self.env.company)

    def action_generate_report(self):
        if self.start_date > self.end_date:
            raise ValidationError("La fecha de inicio no puede ser mayor que la fecha final.")

        data = {
            'company_id': self.company_id.id,
            'start_date': self.start_date,
            'end_date': self.end_date,
        }

        # return self.env.ref('itshn_inventory_report.action_report_inventory_pdf').report_action([], data=data)
        #retornar la accion de notificacion por los momentos
        # return self.env.ref('itshn_inventory_report.action_report_inventory_pdf').report_action([], data=data)
        #retornar la accion de notificacion por los momentos
         # Retornar una notificación por los momentos
        return self.env.ref('l10n_hn_report.action_purchases_ledger_report_pdf').report_action([], data=data)
        
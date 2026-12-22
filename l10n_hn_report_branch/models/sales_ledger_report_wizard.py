from odoo import models, fields, api
from odoo.exceptions import ValidationError

class SalesLedgerReportWizard(models.TransientModel):
    _name = 'sales_ledger.report.wizard'
    _description = 'Wizard para Generar Libro de Ventas'

    start_date = fields.Date(string="Fecha de inicio", required=True)
    end_date = fields.Date(string="Fecha final", required=True)
    company_id = fields.Many2one('res.company', string="Compañía", required=True, default=lambda self: self.env.company)
    branch_id = fields.Many2one('res.branch', string="Rama", required=True, default=lambda self: self.env.user.branch_id.id)
    branch_name = fields.Char(string="Nombre de la Rama", related='branch_id.name', store=True, readonly=True)

    def action_generate_report(self):
        if self.start_date > self.end_date:
            raise ValidationError("La fecha de inicio no puede ser mayor que la fecha final.")

        data = {
            'company_id': self.company_id.id,
            'branch_id': self.branch_id.id,
            'branch_name': self.branch_name,
            'start_date': self.start_date,
            'end_date': self.end_date,
        }

        # return self.env.ref('itshn_inventory_report.action_report_inventory_pdf').report_action([], data=data)
        #retornar la accion de notificacion por los momentos
         # Retornar una notificación por los momentos
        return self.env.ref('l10n_hn_report.action_sales_ledger_report_pdf').report_action([], data=data)
        
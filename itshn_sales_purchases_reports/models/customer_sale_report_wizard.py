from odoo import models, fields, api
from odoo.exceptions import ValidationError

class CustomerSaleReportWizard(models.TransientModel):
    _name = 'itshn.customer.sale.report.wizard'
    _description = 'Wizard para Generar Reporte de Ventas por Cliente'

    start_date = fields.Date(string="Fecha de Inicio", required=True)
    end_date = fields.Date(string="Fecha Final", required=True)
    company_id = fields.Many2one('res.company', string="Compañía", required=True, default=lambda self: self.env.company)

    def action_generate_report(self):
        if self.start_date > self.end_date:
            raise ValidationError("La fecha de inicio no puede ser mayor que la fecha final.")
        
        # Llama al método en el modelo itshn.product.sale.report
        self.env['itshn.customer.sale.report'].generate_report_data(self.start_date, self.end_date, self.company_id.id)

        # Redirige a la vista del reporte generado
        return {
            'type': 'ir.actions.act_window',
            'name': 'Reporte de ventas por cliente',
            'view_mode': 'list',
            'res_model': 'itshn.customer.sale.report',
            'domain': [('id', '!=', False)],
        }

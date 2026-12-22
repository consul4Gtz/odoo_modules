from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ProductSaleReportWizard(models.TransientModel):
    _name = 'itshn.product.sale.report.wizard'
    _description = 'Wizard para Generar Reporte de Ventas por Producto'

    start_date = fields.Date(string="Fecha de Inicio", required=True)
    end_date = fields.Date(string="Fecha Final", required=True)
    company_id = fields.Many2one('res.company', string="Compañía", required=True, default=lambda self: self.env.company)

    def action_generate_report(self):
        if self.start_date > self.end_date:
            raise ValidationError("La fecha de inicio no puede ser mayor que la fecha final.")
        
        # Llama al método en el modelo itshn.product.sale.report
        self.env['product.sale.report'].generate_report_data(self.start_date, self.end_date, self.company_id.id)

        # Redirige a la vista del reporte generado
        return {
            'type': 'ir.actions.act_window',
            'name': 'Reporte de ventas por producto',
            'view_mode': 'list',
            'res_model': 'product.sale.report',
            'domain': [('id', '!=', False)],
        }

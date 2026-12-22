# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class VendorPurchasesReportWizard(models.TransientModel):
    _name = 'vendor.purchases.report.wizard'
    _description = 'Wizard para Reporte de Compras por Proveedor'

    start_date = fields.Date(string="Fecha de Inicio", required=True)
    end_date = fields.Date(string="Fecha Final", required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Compañía",
        required=True,
        default=lambda self: self.env.company
    )

    def action_generate_report(self):
        # Validar fechas
        if self.start_date > self.end_date:
            raise ValidationError(_("La fecha de inicio no puede ser mayor que la fecha final."))

        # Llamar al método para generar los datos del reporte
        self.env['vendor.purchases.report'].generate_report_data(
            self.start_date, self.end_date, self.company_id.id
        )

        # Redirigir a la vista del reporte con los datos cargados
        return {
            'type': 'ir.actions.act_window',
            'name': _('Reporte de Compras por Proveedor'),
            'view_mode': 'list',
            'res_model': 'vendor.purchases.report',
            'domain': [('id', '!=', False)],
        }
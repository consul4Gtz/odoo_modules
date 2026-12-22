from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PayrollType(models.Model):
    _name = 'itshn.type'
    _description = 'Payroll Type'
    _rec_name = 'name'
    #_rec_name ='id'

    name = fields.Char(string='Descripción', required=True)
    frecuencia_mensual = fields.Integer(string='Frecuencia Mensual')
    estado = fields.Boolean(string='Estado')

    @api.constrains('frecuencia_mensual')
    def _check_frecuencia_mensual(self):
        for record in self:
            if record.frecuencia_mensual < 0:
                raise ValidationError("La Frecuencia Mensual no puede ser un número negativo.")
            
    # @api.model
    # def unlink(self):
    #     ICP = self.env['ir.config_parameter'].sudo()
    #     records_to_unlink = self.ids
        
    #     # Check if the records to be deleted are set in the configuration
    #     for record_id in records_to_unlink:
    #         tipo_nomina_13avo_id = int(ICP.get_param('itshn_payroll.tipo_nomina_13avo_id', default=False) or False)
    #         tipo_nomina_14avo_id = int(ICP.get_param('itshn_payroll.tipo_nomina_14avo_id', default=False) or False)
    #         if record_id == tipo_nomina_13avo_id:
    #             ICP.set_param('itshn_payroll.tipo_nomina_13avo_id', False)
    #         if record_id == tipo_nomina_14avo_id:
    #             ICP.set_param('itshn_payroll.tipo_nomina_14avo_id', False)
        
    #     return super(PayrollType, self).unlink()
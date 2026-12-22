from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class Liquidation(models.Model):
    _name = 'itshn.liquidation'
    _description = 'Payroll Liquidation'
    _rec_name ='name'

    name = fields.Char(string='Descripción', required=True)
    proceso = fields.Char(
        string='Proceso', 
    )
    
    # proceso = fields.Selection([
    #     ('isr', 'ISR'),
    #     ('ihss', 'IHSS'),
    #     ('rap', 'RAP'),
    #     ('impuesto_vecinal', 'Impuesto vecinal')
    # ], string='Proceso', required=True)
    #muchas deducciones pueden ser de un solo tipo de nomina
    deducible_isr = fields.Boolean(string='Deducible ISR')
    active = fields.Boolean(string='Activo', default=True)
    
    
    # validacion para que no se repitan los nombres de las liquidaciones
    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            if record.name:
                existing = self.search([
                    ('name', '=', record.name),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise ValidationError('Ya existe una liquidación con ese nombre.')
                
    

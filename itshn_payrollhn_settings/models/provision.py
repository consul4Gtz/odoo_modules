from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class Provision(models.Model):
    _name = 'itshn.provision'
    _description = 'Payroll provision'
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
    provision_types = fields.Many2many(
        'itshn.provision.types', 
        string='Tipos'
    )
    payroll_types = fields.Many2many(
        'itshn.type', 
        string='Nóminas'
    )
    deducible_isr = fields.Boolean(string='Deducible ISR')
    active = fields.Boolean(string='Activo', default=True)
    
    #validadcion para que no se repitan los nombres de las provisiones
    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            if record.name:
                existing = self.search([
                    ('name', '=', record.name),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise ValidationError('Ya existe una provisión con ese nombre.')

# modelo de los tipos d eprovision
class ProvisionTypes(models.Model):
    _name = 'itshn.provision.types'
    _description = 'Payroll Provision Types'
    _rec_name ='name'

    name = fields.Char(string='Provision tipo', required=True)
    
    #validacion para que no se repitan los nombres de las provisiones
    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            if record.name:
                existing = self.search([
                    ('name', '=', record.name),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise ValidationError('Ya existe una provisión con ese nombre.')
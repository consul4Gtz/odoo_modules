from odoo import models, fields, api, _
class Income(models.Model):
    _name = 'itshn.income'
    _description = 'Payroll Income'
    _rec_name ='description'

    description = fields.Char(string='Descripción', required=True)
    proceso = fields.Many2one(
        'itshn.income.types', 
        string='Proceso', 
    )
    
    payroll_types = fields.Many2many(
        'itshn.type', 
        string='Nóminas'
    )
    deducible_isr = fields.Boolean(string='Aplica ISR')
    active = fields.Boolean(string='Activo', default=True)
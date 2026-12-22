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
    # proceso = fields.Selection([
    #     ('h25', 'HE %25'),
    #     ('h50', 'HE %50'),
    #     ('h75', 'HE %75'),
    #     ('h100', 'HE %100'),
    # ], string='Proceso', required=True)
    #muchos ingresos tienen muchas nominas asociadas
    payroll_types = fields.Many2many(
        'itshn.type', 
        string='Nóminas'
    )
    deducible_isr = fields.Boolean(string='Aplica ISR')
    active = fields.Boolean(string='Activo', default=True)
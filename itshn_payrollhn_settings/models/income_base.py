from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ItshnBase(models.Model):
    _name = 'itshn.base'
    _description = 'Base de Cálculo de Nómina'
    _rec_name = 'description'

    description = fields.Char(string='Descripción', required=True)
    # proceso = fields.Many2one(
    #     'itshn.income.types',
    #     string='Proceso',
    # )
    
    process_id = fields.Many2one(
        'itshn.payroll.process',
        string='Proceso de cálculo',
        domain=[('process_type', '=', 'base')],
        help='Define cómo se obtendrá el valor de esta base durante el cálculo de nómina.',
    )
    
    payroll_types = fields.Many2many(
        'itshn.type',
        string='Nóminas'
    )
    deducible_isr = fields.Boolean(string='Aplica ISR')
    active = fields.Boolean(string='Activo', default=True)

    _sql_constraints = [
        ('unique_description', 'unique(description)', 'Ya existe una Base de Nómina con esta descripción.')
    ]

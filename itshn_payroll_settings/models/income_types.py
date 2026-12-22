from odoo import models, fields, api, _
class Incometypes(models.Model):
    _name = 'itshn.income.types'
    _description = 'Payroll Income types'
    _rec_name ='name'
    
    name = fields.Char(string='Ingreso tipo', required=True)
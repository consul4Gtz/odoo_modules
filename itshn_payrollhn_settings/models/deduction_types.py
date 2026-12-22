from odoo import models, fields, api, _

class Deductiontypes(models.Model):
    _name = 'itshn.deduction.types'
    _description = 'Payroll Deduction Types'
    _rec_name ='name'

    name = fields.Char(string='Deducción tipo', required=True)
    
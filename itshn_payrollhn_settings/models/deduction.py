from odoo import models, fields, api, _

class Deduction(models.Model):
    _name = 'itshn.deduction'
    _description = 'Payroll Deduction'
    _rec_name ='name'

    name = fields.Char(string='Descripción', required=True)
    
    process_id = fields.Many2one(
        'itshn.payroll.process',
        string='Proceso de cálculo',
        domain=[('process_type', '=', 'deduction')],
        help='Define cómo se obtendrá el valor de esta deducción durante el cálculo de nómina.',
    )
    
    # proceso = fields.Selection([
    #     ('isr', 'ISR'),
    #     ('ihss', 'IHSS'),
    #     ('rap', 'RAP'),
    #     ('impuesto_vecinal', 'Impuesto vecinal')
    # ], string='Proceso', required=True)
    #muchas deducciones pueden ser de un solo tipo de nomina
    payroll_types = fields.Many2many(
        'itshn.type', 
        string='Nóminas'
    )
    deducible_isr = fields.Boolean(string='Deducible ISR')
    active = fields.Boolean(string='Activo', default=True)

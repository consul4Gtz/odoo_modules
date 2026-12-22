from odoo import models, fields

class ItshnPayrollProcess(models.Model):
    _name = 'itshn.payroll.process'
    _description = 'Procesos de cálculo de nómina'
    _rec_name = 'name'
    _order = 'process_type, name'

    name = fields.Char(string='Nombre', required=True)
    code = fields.Char(string='Código técnico', required=True, help="Identificador usado por el motor de cálculo.")
    process_type = fields.Selection(
        [
            ('base', 'Base'),
            ('income', 'Ingreso'),
            ('deduction', 'Deducción'),
            ('provision', 'Provisión'),
            # Más tipos en el futuro (income, deduction, provision, etc.)
        ],
        string='Tipo de proceso',
        required=True,
        default='base',
    )
    description = fields.Text(string='Descripción')
    active = fields.Boolean(string='Activo', default=True)

    _sql_constraints = [
        ('itshn_payroll_process_code_uniq',
         'unique(code)',
         'Ya existe un proceso de cálculo con este código.'),
    ]

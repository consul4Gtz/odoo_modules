from odoo import models, fields

class ItshnAttendance(models.Model):
    _name = 'itshn.attendance'
    _description = 'Registro de Asistencia'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'check_in desc'

    employee_id = fields.Many2one('hr.employee', string='Empleado', required=True)
    check_in = fields.Datetime(string='Hora de Entrada', default=fields.Datetime.now, required=True)
    check_out = fields.Datetime(string='Hora de Salida')
    notes = fields.Text(string='Observaciones')
    date = fields.Date(string='Fecha', default=fields.Date.context_today, required=True)
   
    
     
    
    
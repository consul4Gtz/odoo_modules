from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class Workday(models.Model):
    _name = 'itshn.workday'
    _description = 'Workday'
    _rec_name ='working_day'

    working_day =fields.Char(string='Jornada')

class WorkSchedule(models.Model):
    _name = 'itshn.work.schedule'
    _description = 'Work Schedule'
    _rec_name = 'jornada_id'

    jornada_id = fields.Many2one('itshn.workday', string='Jornada', required=True)
    schedule_lines = fields.One2many('itshn.work.schedule.line', 'schedule_id', string='Horario')
    overtime_lines = fields.One2many('itshn.work.schedule.overtime.line', 'schedule_id', string='Horas Extras')

class WorkScheduleLine(models.Model):
    _name = 'itshn.work.schedule.line'
    _description = 'Work Schedule Line'

    schedule_id = fields.Many2one('itshn.work.schedule', string='Jornada', required=True, ondelete='cascade')
    dia = fields.Selection([
        ('1', 'Lunes'),
        ('2', 'Martes'),
        ('3', 'Miércoles'),
        ('4', 'Jueves'),
        ('5', 'Viernes'),
        ('6', 'Sábado'),
        ('7', 'Domingo')
    ], string='Día', required=True)
    inicio = fields.Float(string='Hora de Inicio', required=True, help="Hora de inicio en formato 24 horas")
    fin = fields.Float(string='Hora de Fin', required=True, help="Hora de fin en formato 24 horas")
    descanso = fields.Float(string='Tiempo de Descanso', required=True)

    @api.constrains('inicio', 'fin')
    def _check_times(self):
        for record in self:
            if record.inicio >= record.fin:
                raise ValidationError(_('La hora de fin debe ser mayor que la hora de inicio.'))

class WorkScheduleOvertimeLine(models.Model):
    _name = 'itshn.work.schedule.overtime.line'
    _description = 'Work Schedule Overtime Line'

    schedule_id = fields.Many2one('itshn.work.schedule', string='Jornada', required=True, ondelete='cascade', readonly=True)
    porcentaje = fields.Selection([
        ('25', '25%'),
        ('50', '50%'),
        ('75', '75%'),
        ('100', '100%')
    ], string='Porcentaje', required=True)
    inicio = fields.Float(string='Hora de Inicio', required=True, help="Hora de inicio en formato 12 horas")
    fin = fields.Float(string='Hora de Fin', required=True, help="Hora de fin en formato 12 horas")

    @api.model
    def _default_schedule_id(self):
        return self.env.context.get('default_schedule_id')

    @api.constrains('inicio', 'fin')
    def _check_times(self):
        for record in self:
            if record.inicio >= record.fin:
                raise ValidationError(_('La hora de fin debe ser mayor que la hora de inicio.'))

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class Workday(models.Model):
    _name = 'itshn.workday'
    _description = 'Workday'
    _rec_name ='working_day'

    working_day =fields.Char(string='Jornada')
    
    @api.constrains('working_day')
    def _check_unique_working_day(self):
        for record in self:
            if record.working_day:
                existing = self.search([
                    ('working_day', '=', record.working_day),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise ValidationError('Ya existe una jornada con ese nombre.')

class WorkSchedule(models.Model):
    _name = 'itshn.work.schedule'
    _description = 'Work Schedule'
    _rec_name = 'name'

    name = fields.Char(string='Horario', required=True, copy=True)
    jornada_id = fields.Many2one('itshn.workday', string='Jornada', required=True, copy=True)
    schedule_lines = fields.One2many('itshn.work.schedule.line', 'schedule_id', string='Horario', copy=True)
    overtime_lines = fields.One2many('itshn.work.schedule.overtime.line', 'schedule_id', string='Horas Extras', copy=True)
    
    def copy(self, default=None):
        default = dict(default or {})
        default['name'] = _("%s (copia)") % (self.name or _('Horario'))
        return super().copy(default)
    #para que aparezca el copi despues de duplicar
    # @api.model
    # def copy(self, default=None):
    #     default = default.copy() if isinstance(default, dict) else {}
    #     default['name'] = _("%s (copia)") % (self.name or '')
    #     new_record = super().copy(default)

    #     # Copiar líneas de horario
    #     for line in self.schedule_lines:
    #         line.copy(default={'schedule_id': new_record.id})

    #     # Copiar líneas de horas extras
    #     for ot_line in self.overtime_lines:
    #         ot_line.copy(default={'schedule_id': new_record.id})

    #     return new_record

    #validacion para que no se repitan los nombres de los horarios
    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            if record.name:
                existing = self.search([
                    ('name', '=', record.name),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise ValidationError('Ya existe un horario con ese nombre.')
                    
    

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

    @api.constrains('inicio', 'fin', 'descanso')
    def _check_positive_times(self):
        for record in self:
            if record.inicio < 0 or record.fin < 0 or record.descanso < 0:
                raise ValidationError(_('Ninguno de los valores puede ser negativo.'))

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
    def _check_positive_overtime(self):
        for record in self:
            if record.inicio < 0 or record.fin < 0:
                raise ValidationError(_('La hora de inicio y fin de horas extra no puede ser negativa.'))

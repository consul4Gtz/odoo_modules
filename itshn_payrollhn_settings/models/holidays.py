from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re

class ParamHolidays(models.Model):
    _name = 'itshn.payroll.holidays'
    _description = 'Parámetros de Feriados'
    _rec_name = 'periodo'
    
    periodo = fields.Char(string='Periodo', required=True)
    line_ids = fields.One2many('itshn.payroll.holidaytable', 'holiday_id', string='Feriados')

    @api.constrains('periodo')
    def _check_periodo(self):
        for record in self:
            if not re.match(r'^\d{4}$', record.periodo):
                raise ValidationError(_('El periodo debe ser un año válido en formato YYYY, por ejemplo, 2024.'))
    
    #El año debe ser unico
    _sql_constraints = [
        ('unique_periodo', 'unique(periodo)', 'El periodo debe ser único.')
    ]
    
    #validación , solo un registro debe estar habilitado , en caso de haber mas de uno se deshabilita el resto
    def _check_estado(self):
        if self.estado:
            active_records = self.search([('estado', '=', True), ('id', '!=', self.id)])
            if active_records:
                active_records.write({'estado': False})
    
class HolidayTable(models.Model):
    _name = 'itshn.payroll.holidaytable'
    _description = 'Tabla de Feriados'

    holiday_id = fields.Many2one('itshn.payroll.holidays', string='Feriados', required=True, ondelete='cascade')
    name = fields.Char(string='Descripción', required=True)
    start = fields.Datetime(string='Inicio', required=True)
    end = fields.Datetime(string='Fin', required=True)

    @api.constrains('start', 'end')
    def _check_date_range(self):
        for record in self:
            if record.start and record.end and record.start >= record.end:
                raise ValidationError(_('La fecha "Inicial" debe ser menor que la fecha "Final".'))

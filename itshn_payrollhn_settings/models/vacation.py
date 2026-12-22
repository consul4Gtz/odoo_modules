from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ItshnPayrollVacation(models.Model):
    _name = 'itshn.payroll.vacation'
    _description = 'Días de Vacaciones'

    name = fields.Char(string='Nombre', required=True)
    active = fields.Boolean(string='Activo', default=True)
    line_ids = fields.One2many('itshn.payroll.vacation.line', 'vacation_id', string='Líneas de Vacación')


class ItshnPayrollVacationLine(models.Model):
    _name = 'itshn.payroll.vacation.line'
    _description = 'Rango de Vacación'

    vacation_id = fields.Many2one('itshn.payroll.vacation', string='Vacación', required=True, ondelete='cascade')
    _from = fields.Integer(string='Desde', required=True)
    _to = fields.Integer(string='Hasta', required=True)
    days = fields.Integer(string='Días', required=True)
    
    _sql_constraints = [
        ('positive_from', 'CHECK(_from >= 0)', 'El valor "Desde" no puede ser negativo.'),
        ('positive_to', 'CHECK(_to >= 0)', 'El valor "Hasta" no puede ser negativo.'),
        ('positive_days', 'CHECK(days >= 0)', 'El número de días no puede ser negativo.'),
    ]

    @api.constrains('_from', '_to')
    def _check_from_to_range(self):
        for rec in self:
            if rec._to < rec._from:
                raise ValidationError(f'En la línea de vacaciones: el valor "Hasta" ({rec._to}) no puede ser menor que "Desde" ({rec._from}).')

    @api.constrains('vacation_id', '_from', '_to')
    def _check_range_order(self):
        """Validar que no existan rangos superpuestos y que estén en orden ascendente"""
        for rec in self:
            if not rec.vacation_id:
                continue

            other_lines = rec.vacation_id.line_ids.filtered(lambda l: l.id != rec.id)
            for line in other_lines:
                # Verificar que los rangos no se solapen
                if not (rec._to <= line._from or rec._from >= line._to):
                    raise ValidationError(f'El rango "{rec._from} a {rec._to}" se solapa con otro rango existente: "{line._from} a {line._to}".')

            # Validar orden ascendente por si acaso
            ranges = sorted(rec.vacation_id.line_ids, key=lambda l: l._from)
            for i in range(1, len(ranges)):
                prev = ranges[i - 1]
                current = ranges[i]
                if current._from < prev._to:
                    raise ValidationError(f'El rango "{current._from} a {current._to}" debe comenzar justo después de "{prev._from} a {prev._to}" y no debe solaparse.')


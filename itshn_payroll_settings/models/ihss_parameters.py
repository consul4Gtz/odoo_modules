from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re

class ParamIHSS(models.Model):
    _name = 'itshn.payroll.ihss'
    _description = 'Parametros IHSS'
    _rec_name = 'id_ihss'
    
    id_ihss = fields.Char(string='ID', readonly=True, copy=False, index=True, default=lambda self: _('Borrador'))
    periodo = fields.Char(string='Periodo (Año)', required=True)
    salario_minimo_IVM = fields.Monetary(string='Salario Mínimo IVM', required=True, currency_field='currency_id')
    salario_minimo_EM = fields.Monetary(string='Salario Mínimo EM', required=True, currency_field='currency_id')
    
    estado = fields.Boolean(string='Activo', default=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id)
    company_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)
    tabla_ihss_ids = fields.One2many('itshn.payroll.ihss.t', 'id_ihss', string='Tabla IHSS')

    #el año debe ser unico
    _sql_constraints = [
        ('unique_periodo', 'unique(periodo)', 'El periodo debe ser único.')
    ]
    
    # validacion del ingreso del año
    @api.constrains('periodo')
    def _check_periodo(self):
        for record in self:
            if not re.match(r'^\d{4}$', record.periodo):
                raise ValidationError(_('El periodo debe ser un año válido en formato YYYY, por ejemplo, 2024.'))
    
    #validar que el estado activo este presente solo una vez
    @api.constrains('estado')
    def _check_estado(self):
        if self.estado:
            active_records = self.search([('estado', '=', True), ('id', '!=', self.id)])
            if active_records:
                active_records.write({'estado': False})
                

    @api.constrains('tabla_ihss_ids')
    def _check_unique_concepto(self):
        for record in self:
            conceptos = record.tabla_ihss_ids.mapped('concepto')
            if len(conceptos) != len(set(conceptos)):
                raise ValidationError(_('No se pueden repetir los conceptos en la misma tabla IHSS para un periodo.'))

            ordered_concepts = ['IVM', 'EM', 'RP']
            for line in record.tabla_ihss_ids:
                if line.concepto not in ordered_concepts:
                    raise ValidationError(_('El concepto debe ser uno de los siguientes: IVM, EM, RP.'))
                if ordered_concepts.index(line.concepto) != line.sequence - 1:
                    raise ValidationError(_('El orden de los conceptos debe ser: 1. IVM, 2. EM, 3. RP.'))

    def _get_or_create_sequence(self, company_id):
        sequence_code = 'ihss.parametros.company.%d' % company_id
        sequence = self.env['ir.sequence'].search([('code', '=', sequence_code), ('company_id', '=', company_id)], limit=1)
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': 'IHSS Parámetros %d' % company_id,
                'code': sequence_code,
                'prefix': 'IHSS',
                'padding': 4,
                'number_increment': 1,
                'company_id': company_id,
            })
        return sequence_code

    @api.model
    def create(self, vals):
        if vals.get('id_ihss', _('Borrador')) == _('Borrador'):
            company_id = self.env.company.id
            sequence_code = self._get_or_create_sequence(company_id)
            vals['id_ihss'] = self.env['ir.sequence'].with_context(force_company=company_id).next_by_code(sequence_code) or _('Borrador')
        result = super(ParamIHSS, self).create(vals)
        return result

class TablaIHSS(models.Model):
    _name = 'itshn.payroll.ihss.t'
    _description = 'Tabla IHSS'

    id_ihss = fields.Many2one('itshn.payroll.ihss', string='Parámetros IHSS', required=True, ondelete='cascade')
    sequence = fields.Integer(string='Secuencia', compute='_compute_sequence', store=True)
    concepto = fields.Selection([
        ('IVM', 'IVM'),
        ('EM', 'EM'),
        ('RP', 'RP')
    ], string='Concepto', required=True)
    porcentaje_empleado = fields.Float(string='"%" Empleado', required=True)
    porcentaje_patrono = fields.Float(string='"%" Patronal', required=True)

    @api.depends('id_ihss.tabla_ihss_ids')
    def _compute_sequence(self):
        for record in self:
            if record.id_ihss:
                sequence = 1
                for line in record.id_ihss.tabla_ihss_ids:
                    line.sequence = sequence
                    sequence += 1

    #validar que los porcentajes no sean negativos
    @api.constrains('porcentaje_empleado', 'porcentaje_patrono')
    def _check_porcentajes(self):
        for record in self:
            if record.porcentaje_empleado < 0 or record.porcentaje_patrono < 0:
                raise ValidationError(_('Los porcentajes no pueden ser negativos.'))
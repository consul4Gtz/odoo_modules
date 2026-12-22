from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re

class PayrollSettings(models.Model):
    _name = 'itshn.payroll.settings'
    _description = 'Payroll Settings'

    name = fields.Char(string='Setting Name', required=True)
    value = fields.Char(string='Value', required=True)
    active = fields.Boolean(string='Active', default=True)

class ParamISR(models.Model):
    _name = 'itshn.payroll.isr'
    _description = 'Parametros ISR'
    _rec_name ='id_isr'
    
    id_isr = fields.Char(string='ID ISR', readonly=True, copy=False, index=True, default=lambda self: _('Borrador'))
    periodo = fields.Char(string='Periodo (Año)', required=True)
    salario_minimo = fields.Monetary(string='Salario Mínimo', required=True, currency_field='currency_id')
    tercera_edad = fields.Integer(string='3ra Edad', required=True)
    jubilado = fields.Integer(string='Jubilado', required=True)
    gasto_medico = fields.Monetary(string='Gasto Médico', required=True, currency_field='currency_id')
    gasto_medico_3ra_edad = fields.Monetary(string='Gasto Médico 3ra Edad', required=True, currency_field='currency_id')
    gasto_medico_jubilado = fields.Monetary(string='Gasto Médico Jubilado', required=True, currency_field='currency_id')
    ppspa = fields.Monetary(string='PPSPA', default=1292, required=True, currency_field='currency_id')
    estado = fields.Boolean(string='Activo', default=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id)
    company_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)
    tabla_progresiva_ids = fields.One2many('itshn.payroll.isr.tp', 'id_isr', string='Tabla Progresiva')

    #validacion del ingreso del año
    @api.constrains('periodo')
    def _check_periodo(self):
        for record in self:
            if not re.match(r'^\d{4}$', record.periodo):
                raise ValidationError(_('El periodo debe ser un año válido en formato YYYY, por ejemplo, 2024.'))
    
    #el año no debe ser unico       
    _sql_constraints = [
        ('unique_periodo', 'unique(periodo)', 'El periodo debe ser único.')
    ]
    
    #validacion un solo registro activo
    @api.constrains('estado')
    def _check_estado(self):
        if self.estado:
            active_records = self.search([('estado', '=', True), ('id', '!=', self.id)])
            if active_records:
                active_records.write({'estado': False})
                
    #validacion de jubilado , tiene que ser mayor que tercera edad
    @api.constrains('jubilado', 'tercera_edad')
    def _check_jubilado_tercera_edad(self):
        for record in self:
            if record.jubilado < record.tercera_edad:
                raise ValidationError(_('El campo "Jubilado" debe ser mayor o igual que el campo "3ra Edad"'))

    def _get_or_create_sequence(self, company_id):
        sequence_code = 'isr.parametros.company.%d' % company_id
        sequence = self.env['ir.sequence'].search([('code', '=', sequence_code), ('company_id', '=', company_id)], limit=1)
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': 'ISR Parámetros %d' % company_id,
                'code': sequence_code,
                'prefix': 'ISR',
                'padding': 4,
                'number_increment': 1,
                'company_id': company_id,
            })
        return sequence_code

    @api.model
    def create(self, vals):
        if vals.get('id_isr', _('Borrador')) == _('Borrador'):
            company_id = self.env.company.id
            sequence_code = self._get_or_create_sequence(company_id)
            vals['id_isr'] = self.env['ir.sequence'].with_context(force_company=company_id).next_by_code(sequence_code) or _('Borrador')
        result = super(ParamISR, self).create(vals)
        return result

class TablaProgresiva(models.Model):
    _name = 'itshn.payroll.isr.tp'
    _description = 'Tabla Progresiva ISR'

    id_isr = fields.Many2one('itshn.payroll.isr', string='Parámetros ISR', required=True, ondelete='cascade')
    sequence = fields.Integer(string='Secuencia', compute='_compute_sequence', store=False)
    minimo = fields.Monetary(string='Mínimo', required=True, currency_field='currency_id')
    maximo = fields.Monetary(string='Máximo', required=True, currency_field='currency_id')
    residuo = fields.Monetary(string='Residuo', required=True, currency_field='currency_id')
    porcentaje = fields.Integer(string='Porcentaje', required=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id)

    @api.depends('id_isr.tabla_progresiva_ids')
    def _compute_sequence(self):
        for record in self:
            if record.id_isr:
                sequence = 1
                for line in record.id_isr.tabla_progresiva_ids:
                    line.sequence = sequence
                    sequence += 1

    @api.constrains('minimo', 'maximo')
    def _check_minimo_maximo(self):
        for record in self:
            if record.minimo >= record.maximo:
                raise ValidationError(_('El campo "Mínimo" debe ser menor que el campo "Máximo".'))


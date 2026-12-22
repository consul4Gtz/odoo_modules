from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re

class IvParam(models.Model):
    _name = 'itshn.ivparam'
    _description = 'Payroll Iv'
    _rec_name = 'periodo'
    
    id_iv= fields.Char(string='ID', readonly=True, copy=False, index=True, default=lambda self: _('Borrador'))
    periodo = fields.Char(string='Periodo (Año)', required=True)
    solvencia = fields.Monetary(string='Solvencia', required=True, currency_field='currency_id')
    estado = fields.Boolean(string='Activo', default=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id)
    company_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)
    iv_lines = fields.One2many('itshn.ivparam.line', 'ivparam_id', string='Tabla IV')
    
    # Validación del periodo
    _sql_constraints = [
        ('unique_periodo', 'unique(periodo)', 'El periodo debe ser único.')
    ]
    
    @api.constrains('periodo')
    def _check_periodo(self):
        for record in self:
            if not re.match(r'^\d{4}$', record.periodo):
                raise ValidationError(_('El periodo debe ser un año válido en formato YYYY, por ejemplo, 2024.'))
    
    #validacion el campo solvencia no puede ser negativo:
    @api.constrains('solvencia')
    def _check_solvencia(self):
        for record in self:
            if record.solvencia < 0:
                raise ValidationError(_('El campo "Solvencia" no puede ser negativo.'))
            
    @api.model
    def create(self, vals):
        if vals.get('estado'):
            active_record = self.search([('estado', '=', True)])
            if active_record:
                active_record.write({'estado': False})
        if vals.get('id_iv', _('Borrador')) == _('Borrador'):
            company_id = self.env.company.id
            sequence_code = self._get_or_create_sequence(company_id)
            vals['id_iv'] = self.env['ir.sequence'].with_context(force_company=company_id).next_by_code(sequence_code) or _('Borrador')
        return super(IvParam, self).create(vals)

    #validacion de la creacion de un solo registro activo
    def write(self, vals):
        if 'estado' in vals and vals['estado']:
            active_record = self.search([('estado', '=', True)])
            if active_record and active_record.id != self.id:
                active_record.write({'estado': False})
        return super(IvParam, self).write(vals)

    def _get_or_create_sequence(self, company_id):
        sequence_code = 'ihss.ivparam.company.%d' % company_id
        sequence = self.env['ir.sequence'].search([('code', '=', sequence_code), ('company_id', '=', company_id)], limit=1)
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': 'IV Parámetros %d' % company_id,
                'code': sequence_code,
                'prefix': 'IV',
                'padding': 4,
                'number_increment': 1,
                'company_id': company_id,
            })
        return sequence_code

class IvParamLine(models.Model):
    _name = 'itshn.ivparam.line'
    _description = 'Iv Param Line'
    
    ivparam_id = fields.Many2one('itshn.ivparam', string='Iv Param', required=True, ondelete='cascade')
    sequence = fields.Integer(string='Secuencia', compute='_compute_sequence', store=False )
    minimo = fields.Monetary(string='Minimo', required=True, currency_field='currency_id')
    maximo = fields.Monetary(string='Maximo', required=True, currency_field='currency_id')
    residuo = fields.Monetary(string='Residuo', required=True, currency_field='currency_id')
    divisor = fields.Float(string='Divisor', required=True)
    multiplicador = fields.Float(string='Multiplicador', required=True)
    currency_id = fields.Many2one('res.currency', related='ivparam_id.currency_id', store=True)

    @api.constrains('minimo', 'maximo', 'residuo', 'divisor', 'multiplicador')
    def _check_values(self):
        for record in self:
            if record.minimo < 0 or record.maximo < 0 or record.residuo < 0 or record.divisor < 0 or record.multiplicador < 0:
                raise ValidationError(_('Ningún campo puede ser negativo.'))
            if record.minimo > record.maximo:
                raise ValidationError(_('El campo Minimo no puede ser mayor que el campo Maximo.'))
            if record.maximo < record.minimo:
                raise ValidationError(_('El campo Maximo no puede ser menor que el campo Minimo.'))


    @api.depends('ivparam_id.iv_lines')
    def _compute_sequence(self):
        for record in self:
            if record.ivparam_id:
                sequence = 1
                for line in record.ivparam_id.iv_lines:
                    line.sequence = sequence
                    sequence += 1
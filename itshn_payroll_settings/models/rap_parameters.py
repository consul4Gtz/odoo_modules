from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re

class ParamRAP(models.Model):
    _name = 'itshn.payroll.rap'
    _description = 'Parametros RAP'
    _rec_name ='periodo'
    
    periodo = fields.Char(string='Periodo (Año)', required=True)
    techo= fields.Monetary(string='Techo Máximo', required=True, currency_field='currency_id')
    
    estado = fields.Boolean(string='Activo', default=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id)
    #un campo para calculo de reserva de tipo enetero
    reserva = fields.Integer(string='Cálculo de Reserva %', required=True)
    #company_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)
    #tabla_ihss_ids = fields.One2many('itshn.payroll.ihss.t', 'id_ihss', string='Tabla IHSS')

    # validacion del ingreso del año
    @api.constrains('periodo')
    def _check_periodo(self):
        for record in self:
            if not re.match(r'^\d{4}$', record.periodo):
                raise ValidationError(_('El periodo debe ser un año válido en formato YYYY, por ejemplo, 2024.'))
    
    #el peridoo debe ser unico 
    _sql_constraints = [
        ('unique_periodo', 'unique(periodo)', 'El periodo debe ser único.')
    ]
    
    #validar que el estado activo sea solo 1
    @api.constrains('estado')
    def _check_estado(self):
        if self.estado:
            active_records = self.search([('estado', '=', True), ('id', '!=', self.id)])
            if active_records:
                active_records.write({'estado': False})
    
    #validar que el techo maximo sea mayor a 0
    @api.constrains('techo')
    def _check_techo(self):
        for record in self:
            if record.techo <= 0:
                raise ValidationError(_('El techo máximo debe ser mayor a 0.'))
    
    #validar que el calculo de reserva sea mayor a 0
    @api.constrains('reserva')
    def _check_reserva(self):
        for record in self:
            if record.reserva <= 0:
                raise ValidationError(_('El cálculo de reserva debe ser mayor a 0.'))

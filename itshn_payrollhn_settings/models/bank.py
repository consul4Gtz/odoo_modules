# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
class Bank(models.Model):
    _name = 'itshn.bank'
    _description = 'Banco'

    name = fields.Char(string='Nombre del banco', required=True)
    #code = fields.Char(string='Código')
    code = fields.Char(string='Código', required=True, readonly=True, copy=False, index=True, default=lambda self: _('Borrador'))
    active = fields.Boolean(string='Activo', default=True)

    _sql_constraints = [
        ('name_uniq', 'unique (name)', 'El nombre del banco debe ser unico!')
    ]


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', _('Borrador')) == _('Borrador'):
                vals['code'] = self.env['ir.sequence'].next_by_code('itshn.bank.code') or _('Borrador')
            if 'name' in vals and self.env['itshn.bank'].search([('name', '=', vals['name'])]):
                raise ValidationError(_('Ya existe un banco con ese nombre, ingresa un nombre distinto.'))
        return super().create(vals_list)
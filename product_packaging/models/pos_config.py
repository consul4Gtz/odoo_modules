# -*- coding: utf-8 -*-

from functools import partial

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class PosConfig(models.Model):
    _inherit = 'pos.config'

    pos_pricelist_id = fields.Many2one('product.pricelist', string='Lista de precios predeterminada')
    
    #validaciones para determinar el tipo de redondeo
    rounding_normal = fields.Boolean(string='Redondeo Normal', help='Activar para redondeo normal')
    rounding_up = fields.Boolean(string='Redondeo Hacia Arriba', help='Activar para redondeo hacia arriba')
    @api.constrains('rounding_normal', 'rounding_up')
    def _check_rounding_options(self):
        for config in self:
            if config.rounding_normal and config.rounding_up:
                raise ValidationError("Solo puede estar activo una opción de redondeo a la vez: Redondeo Normal o Redondeo Hacia Arriba.")
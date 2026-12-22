# -*- coding: utf-8 -*-

from odoo import models, fields


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    product_packaging_qty = fields.Float(string="Cant. de Emp.")
    packaging_price = fields.Float(string="Precio Emp.")
    product_packaging_id = fields.Many2one('product.packaging',string="Empaquetado")
# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.tools import float_round
from odoo.addons.base.models import decimal_precision as dp

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    packaging_price = fields.Float(
        string="Precio Emp.",
        digits=dp.get_precision('Product Price')
    )
    
    @api.depends('product_id', 'product_qty', 'product_uom')
    def _compute_product_packaging_id(self):
        for line in self:
            # remove packaging if not match the product
            if line.product_packaging_id.product_id != line.product_id:
                line.product_packaging_id = False

    @api.onchange('product_packaging_id')
    def _onchange_product_packaging_id(self):
        precision = self.env['decimal.precision'].precision_get('Product Price')
        for line in self:
            if line.product_packaging_id and line.price_unit:
                packaging_price = line.product_packaging_id.qty * line.price_unit
                line.packaging_price = float_round(packaging_price, precision_digits=precision)
            else:
                line.packaging_price = 0.0

    @api.onchange('packaging_price')
    def _onchange_packaging_price(self):
        precision = self.env['decimal.precision'].precision_get('Product Price')
        for line in self:
            if line.product_packaging_id and line.packaging_price:
                if line.product_packaging_id.qty > 0:
                    price_unit = line.packaging_price / line.product_packaging_id.qty
                    line.price_unit = float_round(price_unit, precision_digits=precision)
                else:
                    line.price_unit = 0.0

    @api.onchange('price_unit')
    def _onchange_price_unit(self):
        precision = self.env['decimal.precision'].precision_get('Product Price')
        for line in self:
            if line.product_packaging_id and line.price_unit:
                packaging_price = line.product_packaging_id.qty * line.price_unit
                line.packaging_price = float_round(packaging_price, precision_digits=precision)
            else:
                line.packaging_price = 0.0

    def _prepare_stock_moves(self, picking):
        res = super()._prepare_stock_moves(picking)
        for move in res:
            move.update({
                'product_packaging_id': self.product_packaging_id.id if self.product_packaging_id else False,
                'product_packaging_qty': self.product_packaging_qty,
                'packaging_price': self.packaging_price,
            })
        return res

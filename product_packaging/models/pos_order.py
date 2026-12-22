# -*- coding: utf-8 -*-

from odoo import api, fields, models, _


class PosOrder(models.Model):
    _inherit = 'pos.order'

    def _prepare_invoice_line(self, order_line):
        invoice_lines = super()._prepare_invoice_line(order_line)
        invoice_lines['product_packaging_qty'] = order_line.packaging_qty
        invoice_lines['product_packaging_id'] = order_line.product_packaging_id.id
        invoice_lines['packaging_price'] = order_line.packaging_price
        return invoice_lines

    @api.model
    def _order_fields(self, ui_order):
        fields = super()._order_fields(ui_order)
        return fields

class PosOrderLine(models.Model):
    _inherit = 'pos.order.line'

    packaging_qty = fields.Float(string="Cant. de Emp.")
    product_packaging_id = fields.Many2one('product.packaging', string="Empaquetado")
    packaging_price = fields.Float(string="Precio Emp.")

    def _export_for_ui(self, orderline):
        result = super()._export_for_ui(orderline)
        result['packaging_qty'] = orderline.packaging_qty
        result['product_packaging_id'] = orderline.product_packaging_id.id
        result['packaging_price'] = orderline.packaging_price
        return result
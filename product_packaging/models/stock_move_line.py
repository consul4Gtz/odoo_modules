# -*- coding: utf-8 -*-
from odoo import models, fields, api

class StockMove(models.Model):
    _inherit = 'stock.move'

    product_packaging_id = fields.Many2one(
        'product.packaging', 
        string="Empaquetado",
        domain="[('product_id', '=', product_id)]"
    )
    product_packaging_qty = fields.Float(
        string="Cant. de Emp.",
        compute="_compute_packaging_qty",
        inverse="_inverse_packaging_qty",
        store=True
    )
    packaging_price = fields.Float(string="Precio Emp.")

    @api.depends('product_id', 'product_uom_qty', 'product_packaging_id')
    def _compute_packaging_qty(self):
        for move in self:
            if move.product_packaging_id and move.product_packaging_id.qty > 0:
                move.product_packaging_qty = move.product_uom_qty / move.product_packaging_id.qty
            else:
                move.product_packaging_qty = 0.0

    def _inverse_packaging_qty(self):
        for move in self:
            if move.product_packaging_id and move.product_packaging_qty:
                move.product_uom_qty = move.product_packaging_qty * move.product_packaging_id.qty

    def _prepare_move_line_vals(self, quantity=None, reserved_quant=None):
        res = super()._prepare_move_line_vals(quantity=quantity, reserved_quant=reserved_quant)
        res.update({
            'product_packaging_id': self.product_packaging_id.id if self.product_packaging_id else False,
            'product_packaging_qty': self.product_packaging_qty,
            'packaging_price': self.packaging_price,
        })
        return res

class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    product_packaging_id = fields.Many2one(
        'product.packaging', 
        string="Empaquetado",
        domain="[('product_id', '=', product_id)]",
        help="Empaquetado seleccionado para este movimiento."
    )
    product_packaging_qty = fields.Float(
        string="Cant. de Emp.",
        compute="_compute_packaging_qty",
        inverse="_inverse_packaging_qty",
        store=True,
        help="Cantidad de empaques a mover (ej: 30 paquetes)."
    )
    packaging_price = fields.Float(string="Precio Emp.")

    @api.depends('qty_done', 'product_packaging_id.qty')
    def _compute_packaging_qty(self):
        for line in self:
            if line.product_packaging_id and line.product_packaging_id.qty > 0:
                line.product_packaging_qty = line.qty_done / line.product_packaging_id.qty
            else:
                line.product_packaging_qty = 0.0

    def _inverse_packaging_qty(self):
        for line in self:
            if line.product_packaging_id and line.product_packaging_qty:
                line.qty_done = line.product_packaging_qty * line.product_packaging_id.qty
            else:
                line.qty_done = 0.0

    @api.onchange('product_packaging_id', 'product_packaging_qty')
    def _onchange_packaging(self):
        if self.product_packaging_id and self.product_packaging_qty:
            self.qty_done = self.product_packaging_qty * self.product_packaging_id.qty
        elif not self.product_packaging_id:
            self.qty_done = 0.0

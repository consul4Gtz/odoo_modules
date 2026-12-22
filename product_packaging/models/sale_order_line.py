# -*- coding: utf-8 -*-
import logging
from odoo import api, fields, models, _
from odoo.tools.float_utils import float_round

_logger = logging.getLogger(__name__)  # Configuración del logger

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    packaging_price = fields.Float(string="Precio Emp.")
    
    product_uom_qty = fields.Float(
        string="Quantity",
        digits='Product Unit of Measure',
        default=1.0,
        store=True,
        readonly=False,
        required=True
    )
    
    product_packaging_qty = fields.Float(
        string="Cantidad Empaque",
        default=1.0,
        store=True, readonly=False)

    @api.depends('product_id', 'product_uom_qty', 'product_uom')
    def _compute_product_packaging_id(self):
        for line in self:
            if line.product_packaging_id.product_id != line.product_id:
                line.product_packaging_id = False

    @api.onchange('product_packaging_id')
    def _onchange_product_packaging_id(self):
        for line in self:
            pricelist = line.order_id.pricelist_id
            if line.product_packaging_id and pricelist:
                line.pricelist_item_id = pricelist._get_product_rule(
                    line.product_id,
                    line.product_uom_qty or 1.0,
                    uom=line.product_uom,
                    date=line.order_id.date_order,
                    product_packaging=line.product_packaging_id
                )
            else:
                if not line.product_id or line.display_type or not line.order_id.pricelist_id:
                    line.pricelist_item_id = False
                else:
                    line.pricelist_item_id = line.order_id.pricelist_id._get_product_rule(
                        line.product_id,
                        line.product_uom_qty or 1.0,
                        uom=line.product_uom,
                        date=line.order_id.date_order,)

    @api.onchange('product_packaging_qty')
    def _onchange_product_packaging_qty_custom(self):
        for line in self:
            if line.product_packaging_id:
                qty_per_package = line.product_packaging_id.qty or 1.0
                packaging_uom = line.product_packaging_id.product_uom_id
                line.product_uom_qty = packaging_uom._compute_quantity(
                    line.product_packaging_qty * qty_per_package,
                    line.product_uom
                )

    @api.onchange('product_uom_qty')
    def _onchange_product_uom_qty_custom(self):
        for line in self:
            if line.product_packaging_id:
                qty_per_package = line.product_packaging_id.qty or 1.0
                packaging_uom = line.product_packaging_id.product_uom_id
                total_packaging_qty = packaging_uom._compute_quantity(
                    line.product_uom_qty,
                    packaging_uom
                ) / qty_per_package
                line.product_packaging_qty = float_round(total_packaging_qty, precision_digits=2)

    @api.onchange('price_unit', 'product_packaging_id')
    def _onchange_price_unit_packaging(self):
        for line in self:
            if line.product_packaging_id and line.price_unit:
                qty_empaque = line.product_packaging_id.qty or 1.0
                line.packaging_price = round(line.price_unit * qty_empaque, 2)

    @api.onchange('packaging_price')
    def _onchange_packaging_price_inverse(self):
        for line in self:
            if line.product_packaging_id and line.packaging_price:
                qty_empaque = line.product_packaging_id.qty or 0.0
                if qty_empaque > 0:
                    line.price_unit = round(line.packaging_price / qty_empaque, 2)

    def _get_pricelist_price(self):
        self.ensure_one()
        self.product_id.ensure_one()
        pricelist_rule = self.pricelist_item_id
        order_date = self.order_id.date_order or fields.Date.today()
        product = self.product_id.with_context(**self._get_product_price_context())
        qty = self.product_uom_qty or 1.0
        uom = self.product_uom or self.product_id.uom_id
        currency = self.currency_id or self.order_id.company_id.currency_id
        packaging = self.product_packaging_id
        price = pricelist_rule._compute_price(
            product, qty, uom, order_date, currency=currency, packaging=packaging)
        return price

    @api.depends('product_id', 'product_uom', 'product_uom_qty', 'product_packaging_id')
    def _compute_pricelist_item_id(self):
        for line in self:
            if line.product_packaging_id and line.order_id.pricelist_id:
                pricelist = line.order_id.pricelist_id
                if pricelist.ensure_one():
                    line.pricelist_item_id = pricelist._get_product_rule(
                        line.product_id,
                        line.product_uom_qty or 1.0,
                        uom=line.product_uom,
                        date=line.order_id.date_order,
                        product_packaging=line.product_packaging_id
                    )
            else:
                if not line.product_id or line.display_type or not line.order_id.pricelist_id:
                    line.pricelist_item_id = False
                else:
                    line.pricelist_item_id = line.order_id.pricelist_id._get_product_rule(
                        line.product_id,
                        line.product_uom_qty or 1.0,
                        uom=line.product_uom,
                        date=line.order_id.date_order,)

    def write(self, vals):
        return super().write(vals)

    def _prepare_invoice_line(self, **optional_values):
        res = super(SaleOrderLine, self)._prepare_invoice_line(**optional_values)
        res.update({
            'product_packaging_qty': self.product_packaging_qty,
            'packaging_price': self.packaging_price,
            'product_packaging_id': self.product_packaging_id.id if self.product_packaging_id else False,
        })
        return res

    def _prepare_procurement_values(self, group_id=False):
        res = super()._prepare_procurement_values(group_id=group_id)
        res.update({
            'product_packaging_id': self.product_packaging_id.id if self.product_packaging_id else False,
            'product_packaging_qty': self.product_packaging_qty,
            'packaging_price': self.packaging_price,
        })
        return res

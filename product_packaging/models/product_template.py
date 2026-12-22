# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.addons.base.models import decimal_precision as dp

class ProductTemplate(models.Model):
    _inherit = "product.template"

    product_multi_barcode_ids = fields.One2many('product.multi.barcode', 'product_templ_id',string="Multiples codigo barras")
    product_pricelist_item_ids = fields.One2many('product.pricelist.item', 'product_tmpl_id',string="Multiples Item")
    last_purchase_price = fields.Float(string="Último precio de compra", digits=dp.get_precision('Product Price'))

    def write(self, vals):
        if 'last_purchase_price' in vals:
            affected_products = self.filtered(lambda p: p.last_purchase_price != vals['last_purchase_price'])
        else:
            affected_products = self.env['product.template']
        res = super(ProductTemplate, self).write(vals)
        if affected_products:
            pricelist_items = self.env['product.pricelist.item'].search([('product_tmpl_id', 'in', affected_products.ids)])
            for item in pricelist_items:
                item._recalculate_sale_price()
        return res
# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.addons.base.models import decimal_precision as dp

import logging
_logger = logging.getLogger(__name__)

class PricelistItem(models.Model):
    _inherit = "product.pricelist.item"

    base = fields.Selection(selection_add=[("last_purchase_price", "Último Precio de Compra")], ondelete={"last_purchase_price": "set default"})
    applied_on = fields.Selection(selection_add=[("1_product_packaging", "Empaquetado de Producto")], ondelete={"1_product_packaging": "set default"})
    uom_id = fields.Many2one('uom.uom', string="Unidad de medida", related='product_tmpl_id.uom_id', readonly=True)
    margin = fields.Float(string="Margen (%)")
    sale_price = fields.Float(string="Precio Venta")
    last_purchase_price = fields.Float(string="Último precio de compra", related='product_tmpl_id.last_purchase_price', readonly=True)

    # 🔄 Campo corregido (ya no es related)
    product_product_id = fields.Many2one('product.product', string="Producto Variante")

    product_packaging_id = fields.Many2one('product.packaging', string="Empaquetado", domain="[('product_id', '=', product_product_id)]")
    compute_price = fields.Selection(selection_add=[("margin", "Margen")], ondelete={"margin": "set default"})
    packaging_price = fields.Float(string="Precio Empaquetado", compute="_compute_packaging_price")
    manual_price = fields.Boolean(default=False, help="Indica si el precio fue ingresado manualmente")
    manual_margin = fields.Boolean(default=False, help="Indica si el margen fue ingresado manualmente")
    last_purchase_total_price = fields.Float(
        string="Últ. Compra Total",
        compute="_compute_last_purchase_total_price",
        digits=dp.get_precision('Product Price')
    )

    @api.onchange('product_tmpl_id')
    def _onchange_product_tmpl_id(self):
        for rec in self:
            variants = rec.product_tmpl_id.product_variant_ids
            rec.product_product_id = variants[0].id if len(variants) == 1 else False

    @api.depends('product_tmpl_id.last_purchase_price', 'product_packaging_id.qty')
    def _compute_last_purchase_total_price(self):
        for rec in self:
            if rec.product_tmpl_id.last_purchase_price and rec.product_packaging_id:
                rec.last_purchase_total_price = rec.product_tmpl_id.last_purchase_price * rec.product_packaging_id.qty
            else:
                rec.last_purchase_total_price = 0.0

    def _get_tax_details(self):
        self.ensure_one()
        taxes = self.product_tmpl_id.taxes_id.filtered(
            lambda t: t.company_id == self.pricelist_id.company_id
        )
        return taxes, any(t.price_include for t in taxes)

    @api.depends('applied_on', 'categ_id', 'product_tmpl_id', 'product_id', 'compute_price', 'fixed_price',
                 'pricelist_id', 'percent_price', 'price_discount', 'price_surcharge')
    def _compute_name_and_price(self):
        super()._compute_name_and_price()
        for item in self:
            if item.product_tmpl_id and item.applied_on == '1_product_packaging':
                item.name = "Paquete: %s-%s" % (item.product_packaging_id.name, item.product_tmpl_id.display_name)

    @api.onchange('margin')
    def _onchange_margin(self):
        if self.manual_price:
            return
        self.manual_margin = True
        for item in self:
            if not item.margin or item.last_purchase_price <= 0:
                continue
            taxes, price_include = item._get_tax_details()
            margin_factor = (100 - item.margin) / 100
            base_price = item.last_purchase_price / margin_factor if margin_factor > 0 else 0.0
            
            # Aplicar impuestos si están incluidos
            #se aplica el impuesto al ultimo precio de compra 
            cost_price = item.last_purchase_price
            
            if price_include and taxes:
                # Se aplica el impuesto al precio de compra para obtener el precio de venta con el impuesto incluido
                tax_total = sum(tax.amount for tax in taxes if tax.amount_type == 'percent') / 100.0
                cost_price *= (1 + tax_total)
                
                item.sale_price = cost_price / margin_factor if margin_factor > 0 else 0.0
            else:
                item.sale_price = base_price

    @api.onchange('sale_price')
    def _onchange_sale_price(self):
        if self.manual_margin:
            return
        self.manual_price = True
        for item in self:
            if item.sale_price <= 0 or item.last_purchase_price <= 0:
                item.margin = 0.0
                continue
            taxes, price_include = item._get_tax_details()
            if taxes and price_include:
                base_price = taxes.compute_all(
                    item.sale_price,
                    currency=item.currency_id,
                    product=item.product_tmpl_id,
                    partner=False
                )['total_excluded']
            else:
                base_price = item.sale_price
            if base_price != 0:
                item.margin = ((base_price - item.last_purchase_price) / base_price) * 100
            else:
                item.margin = 0.0

    @api.depends('sale_price', 'product_packaging_id')
    def _compute_packaging_price(self):
        for record in self:
            if record.sale_price and record.product_packaging_id:
                record.packaging_price = record.sale_price * record.product_packaging_id.qty
            else:
                record.packaging_price = 0.0

    def _compute_price(self, product, quantity, uom, date, currency=None, packaging=None):
        price = super()._compute_price(product, quantity, uom, date, currency)
        if self.compute_price == 'margin':
            if self.applied_on == '1_product_packaging' and self.product_packaging_id == packaging:
                price = self.sale_price
            elif self.applied_on == "1_product":
                price = self.sale_price
        return price

    def _recalculate_sale_price(self):
        for item in self:
            if item.manual_price or not item.last_purchase_price or not item.margin:
                continue
            taxes, price_include = item._get_tax_details()
            margin_factor = (100 - item.margin) / 100
            if margin_factor <= 0:
                item.sale_price = 0.0
                continue
            base_price = item.last_purchase_price / margin_factor
            if taxes:
                tax_res = taxes.compute_all(
                    base_price,
                    currency=item.currency_id,
                    product=item.product_tmpl_id,
                    partner=False
                )
                item.sale_price = tax_res['total_included'] if price_include else base_price
            else:
                item.sale_price = base_price

    def write(self, vals):
        if 'sale_price' in vals:
            vals['manual_price'] = False
        if 'margin' in vals:
            vals['manual_margin'] = False
        return super().write(vals)

    def _is_applicable_for(self, product, qty_in_product_uom, product_packaging):
        self.ensure_one()
        product.ensure_one()
        res = True
        is_product_template = product._name == 'product.template'
        if self.min_quantity and qty_in_product_uom < self.min_quantity:
            res = False
        elif self.applied_on == "2_product_category":
            if (
                product.categ_id != self.categ_id
                and not product.categ_id.parent_path.startswith(self.categ_id.parent_path)
            ):
                res = False
        else:
            if is_product_template:
                if self.applied_on == "1_product" and product.id != self.product_tmpl_id.id:
                    res = False
                elif self.applied_on == "0_product_variant" and not (
                    product.product_variant_count == 1
                    and product.product_variant_id.id == self.product_id.id
                ):
                    res = False
            else:
                if self.applied_on == "1_product" and product.product_tmpl_id.id != self.product_tmpl_id.id:
                    res = False
                elif self.applied_on == "0_product_variant" and product.id != self.product_id.id:
                    res = False
        if product_packaging:
            if self.product_packaging_id != product_packaging:
                res = False
        return res

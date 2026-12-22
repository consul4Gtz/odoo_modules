# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api, _

class Pricelist(models.Model):
    _inherit = "product.pricelist"

    # cambio de funcion de odoo por defecto se agrego el product_packaging
    def _get_product_rule(self, product, quantity, uom=None, date=False, product_packaging=False, **kwargs):
        self.ensure_one()
        return self._compute_price_rule(
            product, quantity, uom=uom, date=date, product_packaging = product_packaging , **kwargs
        )[product.id][1]

    # cambio de funcion de odoo por defecto se agrego el product_packaging
    def _compute_price_rule(self, products, qty, uom=None, date=False, product_packaging=False, **kwargs):
        self.ensure_one()

        if not products:
            return {}

        if not date:
            date = fields.Datetime.now()

        rules = self._get_applicable_rules(products, date, **kwargs)
        results = {}
        for product in products:
            suitable_rule = self.env['product.pricelist.item']

            product_uom = product.uom_id
            target_uom = uom or product_uom

            if target_uom != product_uom:
                qty_in_product_uom = target_uom._compute_quantity(qty, product_uom, raise_if_failure=False)
            else:
                qty_in_product_uom = qty
            for rule in rules:
                if rule._is_applicable_for(product, qty_in_product_uom, product_packaging):
                    suitable_rule = rule
                    break
            kwargs['pricelist'] = self
            price = suitable_rule._compute_price(product, qty, target_uom, date=date, currency=self.currency_id)
            results[product.id] = (price, suitable_rule.id)
        return results
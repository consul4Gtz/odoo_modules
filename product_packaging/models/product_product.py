# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class ProductProduct(models.Model):
    _inherit = 'product.product'

    product_multi_barcode_ids = fields.One2many('product.multi.barcode', 'product_prod_id', string="Multiples codigo barras", related='product_tmpl_id.product_multi_barcode_ids')

    barcode_list = fields.Char(
        string="Barcode List",
        compute="_compute_barcode_list",
    )

    @api.depends('product_multi_barcode_ids.name')
    def _compute_barcode_list(self):
        for product in self:
            product.barcode_list = ', '.join(filter(None, product.product_multi_barcode_ids.mapped('name')))

    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
        product_ids = super(ProductProduct, self)._name_search(name, args=args, operator=operator, limit=limit,name_get_uid=name_get_uid)

        product_records = self.browse(product_ids)

        if not product_records and name and operator in ['=', 'ilike', '=ilike', 'like', '=like']:
            product_template_ids = self.env['product.template'].search([('product_multi_barcode_ids.name', operator, name)], limit=limit)

            if product_template_ids:
                product_records = self.search([('product_tmpl_id', 'in', product_template_ids.ids)], limit=limit)

        return product_records.ids
    
    @api.model
    def _barcode_search(self, barcode):
        """Sobrescribe el comportamiento de búsqueda de Odoo al escanear un código de barras."""
        product = self.search([('barcode', '=', barcode)], limit=1)
        if not product:
            multi_barcode = self.env['product.multi.barcode'].search([('name', '=', barcode)], limit=1)
            if multi_barcode:
                product = multi_barcode.product_prod_id
        return product
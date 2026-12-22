# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class ProductMultiBarcode(models.Model):
    _name = 'product.multi.barcode'

    name = fields.Char(string="Código de barras")
    product_templ_id = fields.Many2one('product.template', string="Producto", inverse_name='product_multi_barcode_id')
    product_prod_id = fields.Many2one('product.product', string="Producto product")
    company_id = fields.Many2one(
        'res.company', 
        string='Compañía', 
        compute='_compute_company_id', 
        store=True, 
        readonly=True,
        index=True
    )
    uom_id = fields.Many2one('uom.uom', string="Unidad de medida")
    product_packaging_id = fields.Many2one('product.packaging', string="Empaquetado", domain="[('product_id', '=', product_prod_id)]")

    _sql_constraints = [
        ('unique_barcode', 'unique(name, company_id)', 'El código de barras debe ser único por compañía.'),
    ]

    @api.depends('product_templ_id', 'product_prod_id')
    def _compute_company_id(self):
        for record in self:
            if record.product_templ_id:
                record.company_id = record.product_templ_id.company_id
            elif record.product_prod_id:
                record.company_id = record.product_prod_id.company_id
            else:
                record.company_id = self.env.company

    @api.onchange('product_templ_id')
    def _onchange_product_templ_id(self):
        if self.product_templ_id:
            self.product_prod_id = self.product_templ_id.product_variant_id.id
            self.uom_id = self.product_templ_id.uom_id.id
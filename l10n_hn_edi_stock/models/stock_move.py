from odoo import _, api, fields, models
from odoo.exceptions import UserError


class Stockmove(models.Model):
    _inherit = 'stock.move'

    @api.model
    def default_standard_price(self):
        return self.product_id.standard_price
    
    costo = fields.Float(string="Costo")

    @api.onchange('product_id')
    def onchange_product_id(self):
        for move in self:
            move.costo = move.product_id.standard_price

    @api.model_create_multi
    def create(self, vals_list):
        res = super(Stockmove, self).create(vals_list)
        for move in res:
            move.onchange_product_id()
        return res
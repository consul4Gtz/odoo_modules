from odoo import api, fields, models
from odoo.exceptions import UserError

class StockMove(models.Model):
    _inherit = 'stock.move'

    product_cost_move = fields.Float(
        string="Costo de productos de la línea de movimiento",
        compute="_compute_product_cost",
        default=0.0,
        store=True,
    )

    @api.depends('product_id', 'quantity', 'product_uom')
    def _compute_product_cost(self):
        
        for move in self:
            if move.product_id and move.product_id.standard_price:
                # Calcular el costo base en la moneda de la compañía
                cost = move.product_id.standard_price * move.quantity
                if move.product_uom and move.product_uom.factor != 1:
                     cost *= (1 / move.product_uom.factor)
                move.product_cost_move = cost
                
            else:
                move.product_cost_move = 0.0
from odoo import models, fields, api
from odoo.tools import float_round

class AccountMove(models.Model):
    _inherit = 'account.move'

    currency_local_id = fields.Many2one(
        'res.currency',
        string="Moneda Local",
        compute="_compute_currency_local_data",
        store=True,
    )

    @api.depends('date')
    def _compute_currency_local_data(self):
        """Busca la moneda local 'HNL' y el tipo de cambio respecto al USD usando invoice_date."""
        for move in self:
            lempira = self.env['res.currency'].search([('name', '=', 'HNL')], limit=1)
            usd = self.env['res.currency'].search([('name', '=', 'USD')], limit=1)
            rate = 1.0
            
            move.currency_local_id = lempira.id if lempira else False  
                  
class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'
    
    product_cost = fields.Float(
        string="Costo del Producto",
        compute="_compute_product_cost",
        store=True,
    )
    
    @api.depends('product_id', 'quantity', 'product_uom_id')
    def _compute_product_cost(self):
        for line in self:
            if line.display_type == 'product' and line.product_id and line.product_id.standard_price:
                product_uom = line.product_id.uom_id
                if line.product_uom_id != product_uom:
                    qty_in_base = line.product_uom_id._compute_quantity(
                        line.quantity,
                        product_uom,
                        round=False
                    )
                else:
                    qty_in_base = line.quantity
                line.product_cost = float_round(qty_in_base * line.product_id.standard_price, precision_digits=2)
            else:
                line.product_cost = 0.0
                
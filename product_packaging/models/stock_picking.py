from odoo import models, fields, api

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def button_validate(self):
        res = super(StockPicking, self).button_validate()
        # Verificar si este picking está relacionado con una compra
        if self.picking_type_id.code == 'incoming':  # Tipo 'incoming' es para recepciones
            for move in self.move_ids_without_package:
                purchase_line = move.purchase_line_id
                if purchase_line:
                    product = purchase_line.product_id
                    # Actualizar el último precio de compra si el precio de la línea es mayor
                    if product.product_tmpl_id.last_purchase_price < purchase_line.price_unit:
                        product.product_tmpl_id.last_purchase_price = purchase_line.price_unit
        return res
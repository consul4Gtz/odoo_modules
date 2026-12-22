from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    final_consumer_name = fields.Char(string="Nombre consumidor final")
    final_consumer_rtn = fields.Char(string="RTN consumidor final")
    is_special_customer = fields.Boolean(
        string="Es cliente especial",
        related='partner_id.is_special_customer',
        store=True,
    )

    def _prepare_invoice(self):
        """
        Sobreescribir para transferir los campos de consumidor final a la factura.
        """
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals.update({
            'final_consumer_name': self.final_consumer_name,
            'final_consumer_rtn': self.final_consumer_rtn,
        })
        return invoice_vals
    
    def action_confirm(self):
        # Confirmar la orden (esto creará los pickings)
        res = super(SaleOrder, self).action_confirm()
        
        # Actualizar los pickings con los campos personalizados
        for order in self:
            if order.picking_ids:
                order.picking_ids.write({
                    'final_consumer_name': order.final_consumer_name,
                    'final_consumer_rtn': order.final_consumer_rtn,
                })
        return res

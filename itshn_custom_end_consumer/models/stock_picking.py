from odoo import models, fields, api

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    final_consumer_name = fields.Char(string="Nombre consumidor final")
    final_consumer_rtn = fields.Char(string="RTN consumidor final")
    
    #campo para condicionar el xml 
    is_special_customer = fields.Boolean(
        string="Es cliente especial",
        related='partner_id.is_special_customer',
        store=True,
    )
    
    
    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        """Actualizar los campos según el cliente seleccionado."""
        if self.partner_id and self.partner_id.is_special_customer:
            self.final_consumer_name = ''
            self.final_consumer_rtn = ''
        else:
            self.final_consumer_name = False
            self.final_consumer_rtn = False
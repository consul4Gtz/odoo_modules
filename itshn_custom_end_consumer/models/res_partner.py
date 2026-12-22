from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_special_customer = fields.Boolean(string="Es cliente especial", help="Marcar si este cliente es especial.")

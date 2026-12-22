# -*- coding: utf-8 -*-

import threading
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    @api.model
    def get_pos_pricelist_id(self):
        # config = self.env['res.config.settings'].sudo().search([], limit=1, order="id desc")
        return self.pos_pricelist_id.id if self.pos_pricelist_id else None
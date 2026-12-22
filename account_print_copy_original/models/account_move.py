# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import _, api, exceptions, fields, models
from odoo.exceptions import UserError, ValidationError

class AccountMove(models.Model):
    _inherit = "account.move"

    original_print = fields.Boolean(string='Impresión Original', default=True)
    
    def set_uncheck_original_print(self):
        self.write({'original_print': False})
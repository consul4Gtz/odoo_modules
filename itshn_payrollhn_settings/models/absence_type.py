# -*- coding: utf-8 -*-
from odoo import models, fields

class ItshnAbsenceType(models.Model):
    _name = 'itshn.absence.type'
    _description = 'Absence Type'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'description'
    _order = 'id asc'  # opcional: orden por ID (últimos primero)

    # Campos
    description = fields.Text(string='Descripción', required=True)
    right_to_pay = fields.Boolean(string='Derecho a pago', default=False)
    justified = fields.Boolean(string='Justificado', default=False)

    # Botón "Abrir formulario" desde la lista
    def action_open_form(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Tipo de ausencia',
            'res_model': 'itshn.absence.type',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }

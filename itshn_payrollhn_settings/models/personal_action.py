# -*- coding: utf-8 -*-
from odoo import models, fields

class ItshnPersonalAction(models.Model):
    _name = 'itshn.personal.action'
    _description = 'Personal Action'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'description'
    _order = 'id desc'  # opcional: últimos creados primero

    # Campos
    description = fields.Text(string='Descripción', required=True)
    requires_authorization = fields.Boolean(string='Requiere autorizacion', default=False)
    active = fields.Boolean(string='Activo', default=True)  # Estado: activo/inactivo

    process = fields.Selection(selection=[
            ('na', 'Por definir'),
        ],
        string='Proceso',
        default='na',
        tracking=True)
    
    # Botón para abrir el formulario desde la lista
    def action_open_form(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Acciones de personal',
            'res_model': 'itshn.personal.action',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }

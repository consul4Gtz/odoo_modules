# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import ipaddress

class ItshnAttendanceDevice(models.Model):
    _name = 'itshn.attendance.device'
    _description = 'Biometric Attendance Device'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'description'

    description = fields.Char(string='Descripción', required=True)
    location = fields.Char(string='Ubicación')
    ip_address = fields.Char(string='Dirección IP', required=True, help='IPv4, e.g. 192.168.1.10')
    port = fields.Integer(string='Puerto', required=True, default=4370, help='1..65535')
    is_sssr = fields.Boolean(string='Es SSSR')
    opens_doors = fields.Boolean(string='Abre puertas')
    active = fields.Boolean(string='Activo', default=True)


    @api.constrains('ip_address')
    def _check_ip_address(self):
        for rec in self:
            if not rec.ip_address:
                raise ValidationError(_('La direccion IP es requerida.'))
            try:
                # Acepta solo IPv4 válidas (dígitos y puntos, estructura correcta)
                ipaddress.IPv4Address(rec.ip_address.strip())
            except Exception:
                raise ValidationError(_('La dirección IP debe ser válida IPv4 (e.g., 192.168.1.10).'))

    @api.constrains('port')
    def _check_port(self):
        for rec in self:
            if rec.port is None:
                raise ValidationError(_('Se requiere puerto.'))
            if not (1 <= rec.port <= 65535):
                raise ValidationError(_('El puerto debe ser un número entero entre 1 y 65535.'))

    @api.onchange('ip_address')
    def _onchange_ip_address_strip(self):
        if self.ip_address:
            self.ip_address = self.ip_address.strip()

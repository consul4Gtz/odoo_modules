from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class PayrollArea(models.Model):
    _name = 'itshn.payroll.area'
    _description = 'Área de Trabajo'
    _inherit = ['mail.thread']
    _sql_constraints = [
        ('unique_area_name', 'unique(name)', 'Ya existe un área con este nombre.')
    ]
    
    name = fields.Char(string='Area', required=True, tracking=True)
    department_ids = fields.One2many('itshn.payroll.department', 'area_id', string='Departamentos')

    @api.constrains('name')
    def _check_duplicate_name(self):
        for record in self:
            if self.search_count([('name', '=', record.name), ('id', '!=', record.id)]):
                raise ValidationError(_('Ya existe un área con el nombre "%s".') % record.name)
            

class PayrollDepartment(models.Model):
    _name = 'itshn.payroll.department'
    _description = 'Departamento de Área'
    _sql_constraints = [
        ('unique_department_name', 'unique(name, area_id)', 'Ya existe un departamento con este nombre en el área.')
    ]
    
    name = fields.Char(string='Departamento', required=True)
    area_id = fields.Many2one('itshn.payroll.area', string='Área de Trabajo', ondelete='cascade')
    sequence = fields.Integer(string='ID', compute='_compute_sequence', store=True)

    @api.depends('area_id.department_ids')
    def _compute_sequence(self):
        for record in self:
            if record.area_id:
                sequence = 1
                for dept in record.area_id.department_ids:
                    dept.sequence = sequence
                    sequence += 1
                    
    @api.constrains('name', 'area_id')
    def _check_duplicate_name(self):
        for record in self:
            domain = [('name', '=', record.name), ('area_id', '=', record.area_id.id), ('id', '!=', record.id)]
            if self.search_count(domain):
                raise ValidationError(_('Ya existe un departamento con el nombre "%s" en el área seleccionada.') % record.name)
from odoo import models, fields, api

class PayrollStructure(models.Model):
    _inherit = 'itshn.payroll.structure'

    contract_structure_ids = fields.One2many(
        'itshn.contract.structure.rel',
        'structure_id',
        string='Relaciones con contratos'
    )

    employee_count = fields.Integer(
        string="Empleados Asociados",
        compute='_compute_employee_count'
    )

    @api.depends('contract_structure_ids')
    def _compute_employee_count(self):
        for record in self:
            record.employee_count = len(record.contract_structure_ids)

    def action_view_employees(self):
        self.ensure_one()
        employee_ids = self.contract_structure_ids.filtered(
            lambda r: r.contract_id and r.contract_id.employee_id
        ).mapped('contract_id.employee_id.id')
        return {
            'type': 'ir.actions.act_window',
            'name': 'Empleados Asociados',
            'res_model': 'hr.employee',
            'view_mode': 'list',
            'domain': [('id', 'in', employee_ids)],
            'context': {'default_structure_id': self.id},
        }
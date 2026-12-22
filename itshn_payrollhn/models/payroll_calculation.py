from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ItshnPayrollCalculation(models.Model):
    _name = 'itshn.payroll.calculation'
    _description = 'Cálculo de Planilla'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'period_id desc'
    

    period_id = fields.Many2one(
        'itshn.payroll.payment.period',
        string="Período",
        required=True,
        ondelete='cascade'
    )
    
    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string="Tipo de Planilla",
        required=True,
        domain=[('state', '=', True)]
    )
    # description = fields.Char(
    #     string="Descripción de la Planilla",
    #     required=True
    # )

    date_start = fields.Date(
        string="Fecha Inicio",
        related='period_id.date_from',
        store=True,
        readonly=True
    )

    date_end = fields.Date(
        string="Fecha Fin",
        related='period_id.date_to',
        store=True,
        readonly=True
    )

    company_id = fields.Many2one(
        'res.company',
        string='Compañía',
        required=True,
        default=lambda self: self.env.company
    )
    
    contract_count = fields.Integer(
        string="Contratos",
        compute="_compute_contract_count",
        store=True
    )

    income_total = fields.Monetary(
        string="Total Ingresos",
        compute="_compute_totals",
        store=True
    )

    deduction_total = fields.Monetary(
        string="Total Deducciones",
        compute="_compute_totals",
        store=True
    )
    
    provision_total = fields.Monetary(
        string="Provision",
        compute="_compute_totals",
        store=True
    )

    net_total = fields.Monetary(
        string="Total Devengado",
        compute="_compute_totals",
        store=True
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id
    )

    line_ids = fields.One2many(
        'itshn.payslip',
        'calculation_id',
        string="Detalles de Nómina"
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('done', 'Finalizado'),
    ], string='Estado', default='draft', tracking=True)


    @api.depends('line_ids')
    def _compute_contract_count(self):
        for rec in self:
            rec.contract_count = len(rec.line_ids)

    @api.depends('line_ids')
    def _compute_totals(self):
        for rec in self:
            rec.income_total = sum(line.income for line in rec.line_ids)
            rec.deduction_total = sum(line.deduction for line in rec.line_ids)
            rec.provision_total = sum(line.provision for line in rec.line_ids)
        
        rec.net_total = rec.income_total - abs(rec.deduction_total) + rec.provision_total
        
    def action_view_payslips(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Nóminas generadas',
            'res_model': 'itshn.payslip',
            'view_mode': 'list,form',
            'domain': [('calculation_id', '=', self.id)],
            'context': {'default_calculation_id': self.id},
            'target': 'current',
        }

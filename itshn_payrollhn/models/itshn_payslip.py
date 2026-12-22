# models/itshn_payslip.py
from odoo import models, fields, api,  _


class ItshnPayslip(models.Model):
    _name = 'itshn.payslip'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # <-- Requerido
    _description = 'Detalle de Planilla'
    
    
    name = fields.Char(string='Referencia', required=True, copy=False, readonly=True, default='Nuevo')
    
    calculation_id = fields.Many2one(
        'itshn.payroll.calculation',
        string='Cálculo de Planilla',
        ondelete='cascade'
    )

    contract_id = fields.Many2one(
        'itshn.contract',
        string='Contrato',
        required=True
    )

    company_id = fields.Many2one(
        'res.company',
        string='Compañía',
        default=lambda self: self.env.company,
        required=True,
        readonly=True
    )

    
    # campo de NOmina y periodo sera un related de calculation_id
    period_description = fields.Char(
        string='Período',
        related='calculation_id.period_id.name',
        store=True,
        readonly=True
    )
    
    structure_payroll = fields.Char(
        string='Nómina',
        related='calculation_id.structure_id.name',
        store=True,
        readonly=True
    )

    employee_id = fields.Many2one(
        'hr.employee',
        string='Empleado',
        compute='_compute_employee_from_contract',
        store=True
    )

    days = fields.Float(
        string='Días Trabajados'
    )
    
    salary_daily = fields.Monetary(
        string='Salario Diario',
        currency_field='currency_id'
    )

    income = fields.Monetary(
        string='Ingresos',
        currency_field='currency_id',
        compute='_compute_income',
        store=True,
        readonly=True
    )

    deduction = fields.Monetary(
        string='Deducciones',
        currency_field='currency_id',
        compute='_compute_income',
        store=True,
        readonly=True
    )

    provision = fields.Monetary(
        string='Provisión',
        currency_field='currency_id'
    )

    net_total = fields.Monetary(
        string='Devengado',
        compute='_compute_net_total',
        store=True,
        currency_field='currency_id'
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('done', 'Finalizado'),
    ], string='Estado', default='draft')

    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        related='contract_id.paid_in_currency_id',
        store=True,
        readonly=True
    )
    
    period_id = fields.Many2one('itshn.payroll.payment.period', string="Periodo", ondelete='cascade')
    
    payslip_line_ids = fields.One2many(
    'itshn.payslip.line',
    'payslip_id',
    string='Líneas de boleta'
    )

    move_id = fields.Many2one(
        'account.move',
        string='Asiento contable',
        readonly=True,
        copy=False
    )

    move_state = fields.Selection(
        related='move_id.state',
        string='Estado del asiento',
        store=True,
        readonly=True
    )

    #boton para abrir el asiento desde la generaicon de calculos en peridoo
    def action_open_move(self):
        """Abre el asiento contable vinculado al payslip."""
        self.ensure_one()

        if not self.move_id:
            raise ValidationError("Este empleado no tiene asiento contable generado.")

        return {
            'type': 'ir.actions.act_window',
            'name': f"Asiento Contable - {self.employee_id.name}",
            'res_model': 'account.move',
            'res_id': self.move_id.id,
            'view_mode': 'form',
            'target': 'current',
    }
    
    @api.depends('payslip_line_ids.amount', 'payslip_line_ids.type')
    def _compute_income(self):
        for record in self:
            record.income = sum(line.amount for line in record.payslip_line_ids if line.type == 'income' or line.type == 'base')
            record.deduction = sum(line.amount for line in record.payslip_line_ids if line.type == 'deduction')

    @api.depends('contract_id')
    def _compute_employee_from_contract(self):
        for rec in self:
            rec.employee_id = rec.contract_id.employee_id

    @api.depends('income', 'deduction', 'provision')
    def _compute_net_total(self):
        for record in self:
            record.net_total = (record.income or 0.0) + (record.deduction or 0.0) + (record.provision or 0.0)
            
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Nuevo')) == _('Nuevo'):
                # company_id = self.env.company.id
                # sequence_code = self._get_or_create_sequence(company_id)
                vals['name'] = self.env['ir.sequence'].next_by_code('itshn.payroll.payslip.sequence') or _('Nuevo')
        return super(ItshnPayslip, self).create(vals_list)
    
#este modelo servira para los detalles de ingresos, deducciones y provisiones
class PayslipLine(models.Model):
    _name = 'itshn.payslip.line'
    _description = 'Detalle de Ingreso/Deducción en Boleta'

    payslip_id = fields.Many2one('itshn.payslip', string='Boleta', ondelete='cascade')
    #income_id = fields.Many2one('itshn.payroll.income', string='Concepto')
    name = fields.Char(string='Descripción', required=True)
    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        related='payslip_id.currency_id',
        store=True,
        readonly=True,
    )
    
    code = fields.Char(string='Código')
    sequence = fields.Integer(string='Secuencia')
    amount = fields.Monetary(
        string='Monto',
        currency_field='currency_id',
        required=True,
    )
    type = fields.Selection([
        ('base', 'Base'),
        ('income', 'Ingreso'),
        ('deduction', 'Deducción'),
        ('provision', 'Provisión'),
        ('net', 'Neto a Pagar'),
    ], string='Tipo', required=True)




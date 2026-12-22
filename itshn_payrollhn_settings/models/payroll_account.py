import json
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ItshnAccount(models.Model):
    _name = 'itshn.payroll.account'
    _description = 'Payroll Accounting Configuration'
    #_rec_name = 'structure_id'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # -------------------------------
    # Relaciones jerárquicas
    # -------------------------------

    name = fields.Char(string='Referencia', required=True, copy=False, readonly=True, default='Nuevo')
    
    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string='Tipo de planilla',
        required=True,
    )
    
    area_id = fields.Many2one('itshn.payroll.area', string='Área')
    department_id = fields.Many2one('itshn.payroll.department', string='Departamento',domain="[('area_id', '=', area_id)]", String="Departamento")
    
    # analytic_account_id = fields.Many2one(
    #     'account.analytic.account',
    #     string='Centro de costo',
    # )

    company_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)

    # -------------------------------
    # Empleado
    # -------------------------------

    employee_id = fields.Many2one(
        'hr.employee',
        string='Empleado',
    )
    
    employee_domain_ids = fields.Many2many(
        'hr.employee',
        string='Empleados disponibles',
        compute='_compute_employee_domain'
    )

    partner_id = fields.Many2one(
        'res.partner',
        string='Socio de negocio',
        store=True,
    )
    
    # -------------------------------
    # Cuentas contables
    # -------------------------------

    debit_account_id = fields.Many2one(
        'account.account',
        string='Cuenta de débito',
    )

    credit_account_id = fields.Many2one(
        'account.account',
        string='Cuenta de crédito',
    )

    #campos analiticos para debito y credito
    analytic_distribution_debit = fields.Json(inverse="_inverse_analytic_distribution_debit", string="Cuenta analítica debito")
    analytic_distribution_credit = fields.Json(inverse="_inverse_analytic_distribution_credit", string="Cuenta analítica credito")

    # campo necesario para lo analitricao
    analytic_precision = fields.Integer(
        store=False,
        default=lambda self: self.env['decimal.precision'].precision_get("Percentage Analytic"),
    )

    # ------------------------------------------------------
    # Configuración de Reglas (Tipo y Código)
    # ------------------------------------------------------

    rule_type = fields.Selection([
        ('base', 'Base'),
        ('income', 'Ingreso'),
        ('deduction', 'Deducción'),
        ('provision', 'Provisión'),
        ('liquidation', 'Liquidación')
    ], string="Tipo de codigo", required=True, tracking=True)

    rule_item_id = fields.Many2one(
        'itshn.structure.rule',
        string='Concepto',
        domain="[('structure_id', '=', structure_id), ('type', '=', rule_type)]",
        required=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Nuevo')) == _('Nuevo'):
                company_id = self.env.company.id
                sequence_code = self._get_or_create_sequence(company_id)
                vals['name'] = self.env['ir.sequence'].with_company(company_id).next_by_code(sequence_code) or _('Nuevo')
            
        return super(ItshnAccount, self).create(vals_list)
    
    def _get_or_create_sequence(self, company_id):
        sequence_code = 'itshn.payroll.account.%d' % company_id
        sequence = self.env['ir.sequence'].search([('code', '=', sequence_code), ('company_id', '=', company_id)], limit=1)
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': 'Secuencia payroll account %d' % company_id,
                'code': sequence_code,
                'prefix': 'R',
                'padding': 5,
                'number_increment': 1,
                'company_id': company_id,
            })
        return sequence_code

    def _inverse_analytic_distribution_credit(self):
        pass

    def _inverse_analytic_distribution_debit(self):
        pass
        

    @api.depends('structure_id')
    def _compute_employee_domain(self):
        for record in self:
            if record.structure_id:
                rels = record.env['itshn.contract.structure.rel'].search([
                    ('structure_id', '=', record.structure_id.id),
                    ('contract_id.state', '=', 'active')
                ])
                record.employee_domain_ids = rels.mapped('contract_id.employee_id')
            else:
                record.employee_domain_ids = [(5, 0, 0)]
    
    
    @api.onchange('structure_id')
    def _onchange_structure_id(self):
        domain = {}

        if self.structure_id:
            # Buscar contratos activos relacionados a la estructura
            rels = self.env['itshn.contract.structure.rel'].search([
                ('structure_id', '=', self.structure_id.id),
                ('contract_id.state', '=', 'active')
            ])

            employee_ids = rels.mapped('contract_id.employee_id.id')

            # Reset si empleado no pertenece
            if self.employee_id and self.employee_id.id not in employee_ids:
                self.employee_id = False

            domain['employee_id'] = [('id', 'in', employee_ids)]

        else:
            self.employee_id = False
            domain['employee_id'] = []

        return {'domain': domain}

    
    @api.constrains('structure_id', 'employee_id')
    def _check_employee_structure(self):
        for record in self:
            if record.structure_id and record.employee_id:
                rel_exists = self.env['itshn.contract.structure.rel'].search([
                    ('structure_id', '=', record.structure_id.id),
                    ('contract_id.employee_id', '=', record.employee_id.id),
                    ('contract_id.state', '=', 'active')
                ], limit=1)

                if not rel_exists:
                    raise ValidationError(
                        _(
                            "El empleado %s no tiene un contrato activo asociado con la "
                            "estructura de nómina %s."
                        ) % (record.employee_id.name, record.structure_id.name)
                    )

    @api.onchange('structure_id', 'rule_type')
    def _onchange_structure_or_type(self):
        self.rule_item_id = False

    #validacione 
    @api.constrains('structure_id', 'rule_type', 'rule_item_id', 'area_id', 'department_id', 'employee_id')
    def _check_duplicate_configuration(self):
        for rec in self:
            domain = [
                ('id', '!=', rec.id),
                ('structure_id', '=', rec.structure_id.id),
                ('rule_type', '=', rec.rule_type),
                ('rule_item_id', '=', rec.rule_item_id.id),
                ('area_id', '=', rec.area_id.id),
                ('department_id', '=', rec.department_id.id),
            ]

            # Si tiene empleado, también se valida
            if rec.employee_id:
                domain.append(('employee_id', '=', rec.employee_id.id))
            else:
                domain.append(('employee_id', '=', False))

            exists = self.search(domain, limit=1)

            if exists:
                raise ValidationError(
                    "Ya existe una regla contable configurada con la misma estructura, "
                    "tipo de concepto, concepto, área, departamento y empleado."
                )

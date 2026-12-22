from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
# IMPORTAMOS EL MOTOR
from odoo.addons.itshn_payrollhn.motor.process_mapping import process_mapping


class PayrollPaymentPeriod(models.Model):
    _name = 'itshn.payroll.payment.period'
    _description = 'Periodo de Pago de Nómina'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_from desc'

    name = fields.Char(string='Período', required=True, copy=False, readonly=True, default='Nuevo')

    date_from = fields.Date(string='Fecha inicial', required=True)
    date_to = fields.Date(string='Fecha final', required=True)

    attendance_from = fields.Date(string='Asistencia desde')
    attendance_to = fields.Date(string='Asistencia hasta')

    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string='Tipo de planilla',
        required=True,
        domain="[('state', '=', True)]",
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('open', 'Activo'),
        ('calculated', 'Calculado'),
        ('pending', 'Pendiente de autorizar'),
        ('authorized', 'Autorizado'),
        ('done', 'Hecho'),
        ('cancel', 'Cancelado'),
    ], string='Estado', default='draft', tracking=True)

    company_id = fields.Many2one(
        'res.company',
        string='Compañía',
        default=lambda self: self.env.company,
        required=True,
        readonly=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id
    )
    
    calculation_ids = fields.One2many(
        comodel_name='itshn.payroll.calculation',
        inverse_name='period_id',
        string='Cálculos de nómina'
    )
    
    #campos relates solo de lectura
    #campo para relacionar un unico registro de itshn.payroll.calculation
    calculation_id = fields.Many2one(
        comodel_name='itshn.payroll.calculation',
        string='Cálculo de Nómina',
        compute='_compute_calculation_id',
        store=True
    )
    
    income_total = fields.Monetary(
        string='Ingresos',
        compute='_compute_totals',
        readonly=True,
        store=True
    )
    
    deduction_total = fields.Monetary(
        string='Deducciones',
        compute='_compute_totals',
        readonly=True,
        store=True
    )
    
    provision_total = fields.Monetary(
        string='Provisión',
        compute='_compute_totals',
        readonly=True, 
        store=True
    )
    
    net_total = fields.Monetary(
        string='Devengado',
        compute='_compute_totals',
        readonly=True,
        store=True
    )
    
    contract_count = fields.Integer(
        string='Cantidad de contratos',
        compute='_compute_totals',
        readonly=True,
        store=True
    )

    payslip_ids = fields.One2many(
        comodel_name='itshn.payslip',
        inverse_name='period_id',
        string='Boletas de Pago'
    )
    
    
    @api.depends('calculation_id.income_total', 'calculation_id.deduction_total',
             'calculation_id.provision_total', 'calculation_id.net_total',
             'calculation_id.contract_count')
    def _compute_totals(self):
        for rec in self:
            if rec.calculation_id:
                rec.income_total = rec.calculation_id.income_total
                rec.deduction_total = rec.calculation_id.deduction_total
                rec.provision_total = rec.calculation_id.provision_total
                rec.net_total = rec.calculation_id.net_total
                rec.contract_count = rec.calculation_id.contract_count
            else:
                rec.income_total = 0.0
                rec.deduction_total = 0.0
                rec.provision_total = 0.0
                rec.net_total = 0.0
                rec.contract_count = 0
    
    @api.depends('calculation_ids')
    def _compute_calculation_id(self):
        for rec in self:
            rec.calculation_id = rec.calculation_ids[:1] if rec.calculation_ids else False
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Nuevo')) == _('Nuevo'):
                # company_id = self.env.company.id
                # sequence_code = self._get_or_create_sequence(company_id)
                vals['name'] = self.env['ir.sequence'].next_by_code('itshn.payroll.payment.period') or _('Nuevo')
            
        return super(PayrollPaymentPeriod, self).create(vals_list)
    #Validaciones
    @api.constrains('date_from', 'date_to')
    def _check_date_consistency(self):
        for record in self:
            if record.date_from and record.date_to:
                if record.date_from > record.date_to:
                    raise ValidationError("La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.")
            if record.attendance_from and record.attendance_to:
                if record.attendance_from > record.attendance_to:
                    raise ValidationError("La fecha de asistencia 'Desde' no puede ser posterior a la fecha de asistencia 'Hasta'.")    
    
    def action_open(self):
        for rec in self:
            rec.state = 'open'

    def action_calculate(self):
        for period in self:
            # if period.state == 'calculated':
            #     raise ValidationError(_("Este período ya ha sido calculado. No puede volver a calcularse."))

            structure = period.structure_id
            if not structure:
                raise ValidationError(_("Debe seleccionar una estructura de planilla."))

            if not structure.state:
                raise ValidationError(_("La estructura seleccionada no está activa."))

            # Buscar contratos activos asociados a esta estructura
            contract_rel_model = self.env['itshn.contract.structure.rel']
            contract_rels = contract_rel_model.search([
                ('structure_id', '=', period.structure_id.id),
                ('contract_id.state', '=', 'active'),
                ('contract_id.start_date', '<=', period.date_to),
                ('contract_id.company_id', '=', self.company_id.id),
            ])

            if not contract_rels:
                raise ValidationError(_("No se encontraron contratos activos para esta estructura de nómina."))
            
            # Crear cálculo principal
            calculation = self.env['itshn.payroll.calculation'].create({
                'period_id': period.id,
                'structure_id': structure.id,
                'date_start': period.date_from,
                'date_end': period.date_to,
                #'description': f"Nómina generada desde período {period.name}",
                #'contract_count': len(contract_rels),
                'state': 'draft',
            })

            for contrato in contract_rels.mapped('contract_id'):
                dias = (period.date_to - period.date_from).days + 1
                ingreso =  0.0
                deduccion = 0.0
                provision = 0.0
                devengado = 0.0

                payslip = self.env['itshn.payslip'].create({
                    'contract_id': contrato.id,
                    'employee_id': contrato.employee_id.id,
                    'calculation_id': calculation.id,
                    'days': dias,
                    'salary_daily': contrato.salary_daily,
                    'income': ingreso,
                    'deduction': deduccion,
                    'provision': provision,
                    'net_total': devengado,
                    'state': 'draft',
                    'period_id':  period.id,  
                })
                
                #de la estructura de nomina vamos a obtener las lineas de base que lo tomaremos del modelo : itshn.payroll.structure.base.rel
                # ─────────────────────────────────────────────
                # 1. Bases desde la estructura
                # ─────────────────────────────────────────────
                base_lines = self.env['itshn.payroll.structure.base.rel'].search([
                    ('structure_id', '=', structure.id),
                    ('base_id', '!=', False),
                ], order='sequence')
                
                for base in base_lines:
                        amount = 0.0
                        # # Solo validamos si la base es 'Sueldo base'
                        # if base.base_id.description == 'Sueldo base':
                        #     if structure.monthly_frecuency == 1:
                        #         amount = contrato.salary_monthly
                        #     elif structure.monthly_frecuency == 2:
                        #         amount = contrato.salary_biweekly
                        #     elif structure.monthly_frecuency == 30:
                        #         amount = contrato.salary_daily
                        #     else:
                        #         amount = 0.0  # Por si acaso no coincide ninguna
                        
                        # ------------------------------------------------------------------
                        # MOTOR DE CÁLCULO DE BASES
                        # ------------------------------------------------------------------

                        # Obtener el código del proceso asignado
                        process_code = base.base_id.process_id.code if base.base_id.process_id else None

                        if process_code and process_code in process_mapping:
                            # Obtener la función del motor
                            func = process_mapping[process_code]

                            # Ejecutar función con contrato + periodo
                            amount = func(contrato, period)
                        else:
                            amount = 0.0  # Si no hay proceso asignado o no existe en el motor

                        self.env['itshn.payslip.line'].create({
                                'payslip_id': payslip.id,
                                'name': base.base_id.description,
                                'code': base.base_id.id,
                                'amount': amount,
                                'type': 'base',
                                'sequence': base.sequence,
                            })  
                
                    # ─────────────────────────────────────────────
                # Agregar ingresos personalizados (itshn.payroll.income)
                # ─────────────────────────────────────────────
                # payroll_incomes = self.env['itshn.payroll.income'].search([
                #     ('structure_id', '=', structure.id),
                #     ('employee_id', '=', contrato.employee_id.id),
                #     ('period_id', '=', period.id),
                #     ('company_id', '=', period.company_id.id),
                #     ('active', '=', True),
                # ])
                
                #usaremos el modelo que relaciona los ingresos con la estructura 
                payroll_incomes = self.env['itshn.payroll.structure.income.rel'].search([
                    ('structure_id', '=', structure.id),
                ], order='sequence')
                
                
                for income in payroll_incomes:
                    amount = 0.0
                    self.env['itshn.payslip.line'].create({
                        'payslip_id': payslip.id,
                        'name': income.income_id.description,
                        'code': income.income_id.id,
                        'amount': amount,
                        'type': 'income',
                        'sequence': income.sequence,
                    })
                
                 # ─────────────────────────────────────────────
                # Agregar deducciones personalizados (itshn.payroll.deduction)
                # ─────────────────────────────────────────────
                
                # payroll_deductions = self.env['itshn.payroll.deduction'].search([
                #     ('structure_id', '=', structure.id),
                #     ('employee_id', '=', contrato.employee_id.id),
                #     ('period_id', '=', period.id),
                #     ('company_id', '=', period.company_id.id),
                #     ('active', '=', True),
                # ])
                
                #se usara el modelo que esta en la estructura de nomina itshn.payroll.structure.deduction.rel 
                payroll_deductions = self.env['itshn.payroll.structure.deduction.rel'].search([
                    ('structure_id', '=', structure.id),
                ], order='sequence')
                               
                
                for deduction in payroll_deductions:
                    # Obtener el código del proceso asignado
                    process_code = deduction.deduction_id.process_id.code if deduction.deduction_id.process_id else None

                    if process_code and process_code in process_mapping:
                        # Obtener la función del motor
                        func = process_mapping[process_code]
                            # Ejecutar función con contrato + periodo
                        amount = func(contrato, period)
                    else:
                        amount = 0.0  # Si no hay proceso asignado o no existe en el motor
                    
                    self.env['itshn.payslip.line'].create({
                        'payslip_id': payslip.id,
                        'name': deduction.deduction_id.name,
                        'code': deduction.deduction_id.id,
                        'amount': amount * -1,
                        'type': 'deduction',
                        'sequence': deduction.sequence,
                    })
                
                #sumar los totales para insertar el net
                 # ─────────────────────────────────────────────
                # Calcular salario neto (base + income - deduction)
                # ─────────────────────────────────────────────
                base_amount = sum(payslip.payslip_line_ids.filtered(lambda l: l.type == 'base').mapped('amount'))
                income_amount = sum(payslip.payslip_line_ids.filtered(lambda l: l.type == 'income').mapped('amount'))
                deduction_amount = sum(payslip.payslip_line_ids.filtered(lambda l: l.type == 'deduction').mapped('amount'))
                net_amount = base_amount + income_amount + deduction_amount

                # Crear línea tipo neto
                self.env['itshn.payslip.line'].create({
                    'payslip_id': payslip.id,
                    'name': 'Salario Neto',
                    'code': 'NET',
                    'amount': net_amount,
                    'type': 'net',
                    'sequence': 9999,  # al final
                })
                    
            period.state = 'calculated'        

    def action_recalculate(self):
        for period in self:
            # if period.state not in ['calculated', 'authorized', 'done']:
            #     raise ValidationError(_("Solo puede recalcular nóminas que ya han sido procesadas."))

            # Eliminar cálculos previos
            calculations = self.env['itshn.payroll.calculation'].search([('period_id', '=', period.id)])
            calculations.unlink()

            # Volver al estado draft para permitir cálculo
            period.state = 'draft'

            # Ejecutar cálculo nuevamente
            period.action_calculate()

    def action_request_approval(self):
        for rec in self:
            rec.state = 'pending'
            
    def action_authorize(self):
        for rec in self:
            rec.state = 'authorized'
            
    def action_not_authorize(self):
        for rec in self:
            rec.state = 'calculated'
            
    def action_set_done(self):
        #generamos la contabilidad
        self._generate_account_moves_per_period()
        for rec in self:
            rec.state = 'done'

    def action_cancel(self):
        # 1) Cancelar los asientos contables asociados
        self._cancel_account_moves()

        for rec in self:
            rec.state = 'cancel'

    def action_reset_to_draft(self):
        for rec in self:
            rec.state = 'draft'

    
    def _generate_account_moves_per_period(self):
        """Genera un asiento contable por cada payslip del período."""
        ICP = self.env['ir.config_parameter'].sudo()
        aplica_contabilidad = ICP.get_param('itshn_payroll.aplica_contabilidad', default='False') == 'True'
        journal_id = ICP.get_param('itshn_payroll.journal_id', default=False)

        if not aplica_contabilidad:
            return  # contabilidad desactivada

        if not journal_id:
            raise ValidationError("Debe configurar un Diario Contable en Ajustes de Nómina para generar asientos.")

        journal = self.env['account.journal'].browse(int(journal_id))

        for period in self:
            payslips = self.env['itshn.payslip'].search([
                ('period_id', '=', period.id),
            ])
            for slip in payslips:
                # evitar duplicar asientos
                if slip.move_id:
                    continue
                move = period._generate_employee_move(slip, journal)
                if move:
                    slip.move_id = move.id
    

    def _generate_employee_move(self, payslip, journal):
        """Crea el asiento contable para un empleado (un payslip)."""
        line_commands = self._prepare_move_lines(payslip)

        if not line_commands:
            # No hay nada que contabilizar
            return False

        move_vals = {
            'journal_id': journal.id,
            'date': payslip.period_id.date_to or fields.Date.today(),
            'ref': f"Nómina {payslip.period_id.name} - {payslip.employee_id.name}",
            'line_ids': line_commands,
        }
        move = self.env['account.move'].create(move_vals)

        # PUBLICAR AUTOMÁTICAMENTE
        move.action_post()
        return move


    def _prepare_move_lines(self, payslip):
        """Construye todas las líneas contables para un empleado, sin agrupar."""
        AccountRule = self.env['itshn.payroll.account']
        result = []

        company_currency = payslip.company_id.currency_id
        slip_currency = payslip.currency_id or company_currency

        for line in payslip.payslip_line_ids:
            # 1) ignorar línea NET
            if line.type == 'net':
                continue

            # 2) buscar regla contable
            rule = self._find_account_rule(payslip, line, AccountRule)
            if not rule:
                # no hay regla contable definida -> se omite
                continue

            amount = line.amount
            if not amount:
                continue

            # --- orientación contable según el signo ---
            # positivo  -> DEBIT en la cuenta de gasto, CREDIT en contracuenta
            # negativo  -> CREDIT en la cuenta de gasto, DEBIT en contracuenta
            if amount > 0:
                debit_main = amount
                credit_main = 0.0
            else:
                debit_main = 0.0
                credit_main = abs(amount)

             # ----- MULTI-CURRENCY SUPPORT -----
            amount_currency = amount
            currency_id = slip_currency.id

            # Línea principal (debit_account_id)
            debit_line_vals = {
                'name': line.name,
                'account_id': rule.debit_account_id.id,
                'debit': debit_main if not currency_id else 0.0,
                'credit': credit_main if not currency_id else 0.0,
                'amount_currency': amount_currency if currency_id else 0.0,
                'currency_id': currency_id,
                'analytic_distribution':rule.analytic_distribution_debit
                # 'analytic_account_id': rule.analytic_account_id.id or False,
                # si más adelante activas socio de negocio por empleado:
                # 'partner_id': payslip.employee_id.address_home_id.id or False,
            }
            result.append((0, 0, debit_line_vals))

            # Línea contrapartida (credit_account_id)
            credit_line_vals = {
                'name': line.name,
                'account_id': rule.credit_account_id.id,
                'debit': credit_main if not currency_id else 0.0,
                'credit': debit_main if not currency_id else 0.0,
                'amount_currency': -amount_currency if currency_id else 0.0,
                'currency_id': currency_id,
                'analytic_distribution':rule.analytic_distribution_credit
                # 'analytic_account_id': rule.analytic_account_id.id or False,
                # 'partner_id': payslip.employee_id.address_home_id.id or False,
            }
            result.append((0, 0, credit_line_vals))

        return result

    def _find_account_rule(self, payslip, line, AccountRule):
        """Encuentra la regla contable más específica que aplica a la línea."""

        # Mapear el type de payslip line al rule_type del modelo contable
        # asumimos que line.type ya es uno de: 'base', 'income', 'deduction', 'provision', 'liquidation'
        rule_type = line.type
        if rule_type not in ('base', 'income', 'deduction', 'provision', 'liquidation'):
            return False

        structure = payslip.calculation_id.structure_id

        domain = [
            ('structure_id', '=', structure.id),
            ('rule_type', '=', rule_type),
        ]
        rules = AccountRule.search(domain)
        if not rules:
            return False

        # Filtrar por código de concepto
        line_code = str(line.code) if line.code else False
        if line_code:
            rules = rules.filtered(lambda r: str(r.rule_item_id.code) == line_code)
            if not rules:
                return False

        employee = payslip.employee_id
        # department = employee.department_id
        # area = department.area_id if department else False
        # ----------------------------------------------
        # 1) REGLA POR EMPLEADO (mayor prioridad)
        # ----------------------------------------------
        rule_employee = rules.filtered(lambda r: r.employee_id.id == employee.id)
        if rule_employee:
            rule = rule_employee[0]
            self._validate_accounts(rule, line)
            return rule

        # 2) Regla por departamento
        # if department:
        #     rule_dept = rules.filtered(lambda r: r.department_id == department)
        #     if rule_dept:
        #         return rule_dept[0]

        # 3) Regla por área
        # if area:
        #     rule_area = rules.filtered(lambda r: r.area_id == area)
        #     if rule_area:
        #         return rule_area[0]

        # 4) Regla general (sin filtros)
        rule_general = rules.filtered(lambda r: not r.employee_id and not r.department_id and not r.area_id)
        if rule_general:
            rule = rule_general[0]
            self._validate_accounts(rule, line)
            return rule

        return False
    

    def _validate_accounts(self, rule, line):
        """Valida que la regla tenga cuentas asignadas."""
        if not rule.debit_account_id:
            raise ValidationError(
                _(f"La regla contable para '{line.name}' no tiene configurada la Cuenta Débito.")
            )
        if not rule.credit_account_id:
            raise ValidationError(
                _(f"La regla contable para '{line.name}' no tiene configurada la Cuenta Crédito.")
            )

    #metodo para cancelar los asientos contables 
    def _cancel_account_moves(self):
        """Cancela todos los asientos contables generados por el período."""
        for period in self:

            payslips = period.payslip_ids.filtered(lambda p: p.move_id)

            for slip in payslips:
                move = slip.move_id

                # 1) Si está publicado, pasarlo a borrador
                if move.state == 'posted':
                    move.button_draft()

                # 2) Cancelar el asiento
                move.button_cancel()

                # 3) Desvincular el asiento del payslip
                # slip.move_id = False
                # slip.move_state = False
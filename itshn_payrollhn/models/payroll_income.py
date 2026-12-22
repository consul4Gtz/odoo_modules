from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ItshnPayrollIncome(models.Model):
    _name = 'itshn.payroll.income'
    _description = 'Ingresos de Planilla'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'income_line_id'

    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string='Tipo de planilla',
        required=True,
        domain=[('state', '=', True)],
        tracking=True,
    )

    period_id = fields.Many2one(
        'itshn.payroll.payment.period',
        string='Periodo de pago',
        required=True,
        domain="[('structure_id', '=', structure_id), ('state', 'in', ['draft', 'open'])]",
    )

    employee_id = fields.Many2one(
        'hr.employee',
        string='Empleado',
    )

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('pending', 'Pendiente de autorizar'),
        ('authorized', 'Autorizado'),
        ('done', 'Hecho'),
        ('cancel', 'Cancelado')
        
    ], string='Estado', default='draft', tracking=True)
    

    note = fields.Text(string='Comentarios')

    income_line_id = fields.Many2one(
        'itshn.payroll.structure.income.rel',
        string='Ingreso',
        domain="[('structure_id', '=', structure_id)]",
        required=True,
        help="Selecciona el concepto de ingreso o base definido en la estructura de nómina.",
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id,
        readonly=True,
    )
    
    amount = fields.Monetary(
        string='Monto',
        currency_field='currency_id',
        required=True,
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Compañía',
        default=lambda self: self.env.company,
        readonly=True,
    )
    
    active = fields.Boolean(
        string='Activo',
        default=True,
        tracking=True,
    )
    
    employee_domain_ids = fields.Many2many(
        'hr.employee',
        string='Empleados disponibles',
        compute='_compute_employee_domain'
    )

    @api.depends('structure_id')
    def _compute_employee_domain(self):
        for record in self:
            if record.structure_id:
                rels = self.env['itshn.contract.structure.rel'].search([
                    ('structure_id', '=', record.structure_id.id),
                    ('contract_id.state', '=', 'active')
                ])
                record.employee_domain_ids = rels.mapped('employee_id')
            else:
                record.employee_domain_ids = [(5, 0, 0)]
    
    
    @api.onchange('structure_id')
    def _onchange_structure_id(self):
        """Actualizar dominio de empleados cuando cambia la estructura"""
        domain = {}
        
        if self.structure_id:
            # Obtener empleados con contratos activos para esta estructura
            rels = self.env['itshn.contract.structure.rel'].search([
                ('structure_id', '=', self.structure_id.id),
                ('contract_id.state', '=', 'active')
            ])
            employee_ids = rels.mapped('employee_id.id')
            
            # Limpiar empleado si no está en la nueva lista
            if self.employee_id and self.employee_id.id not in employee_ids:
                self.employee_id = False
            
            # Definir dominios para todos los campos dependientes
            domain = {
                'employee_id': [('id', 'in', employee_ids)] if employee_ids else [('id', 'in', [])],
                'period_id': [('structure_id', '=', self.structure_id.id), ('state', 'in', ['draft', 'open'])],
                'income_line_id': [('structure_id', '=', self.structure_id.id)]
            }
        else:
            # Si no hay estructura, limpiar campos y establecer dominios vacíos
            self.employee_id = False
            self.period_id = False
            self.income_line_id = False
            domain = {
                'employee_id': [],
                'period_id': [],
                'income_line_id': []
            }
        
        return {'domain': domain}

    @api.constrains('structure_id', 'employee_id')
    def _check_employee_structure(self):
        """Validar que el empleado tenga contrato con la estructura seleccionada"""
        for record in self:
            if record.structure_id and record.employee_id:
                # Buscar si existe una relación activa para este empleado y estructura
                rel_exists = self.env['itshn.contract.structure.rel'].search([
                    ('structure_id', '=', record.structure_id.id),
                    ('contract_id.employee_id', '=', record.employee_id.id),
                    ('contract_id.state', '=', 'active')
                ], limit=1)
                
                if not rel_exists:
                    raise ValidationError(
                        f"El empleado {record.employee_id.name} no tiene un contrato activo "
                        f"con la estructura de nómina {record.structure_id.name}."
                    )
                    
    
     # Botones
    def action_request_authorization(self):
        for rec in self:
            rec.state = 'pending'

    #al estar en proceso se podra pasar a pendiente de autorizacion
    def action_set_to_pending(self):
        for rec in self:
            rec.state = 'pending'
    
    def action_authorized(self):
        for rec in self:
            rec.state = 'authorized'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    def action_done(self):
        for rec in self:
            rec.state = 'done'
    
    def action_reset_to_draft(self):
        for rec in self:
            rec.state = 'draft' 

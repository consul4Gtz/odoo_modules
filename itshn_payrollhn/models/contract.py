from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ItshnContract(models.Model):
    _name = 'itshn.contract'
    _description = 'Contrato de Empleado'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Referencia', required=True, copy=False, readonly=True, default='Nuevo')
    employee_id = fields.Many2one('hr.employee', string='Empleado', required=True)
    first_name = fields.Char(string='Nombre')
    last_name = fields.Char(string='Apellido')
    start_date = fields.Date(string='Fecha de Inicio', required=True)
    end_date = fields.Date(string='Fecha de Finalización')
    schedule_id = fields.Many2one('itshn.work.schedule', string='Horario de Trabajo', domain="[('jornada_id', '=', workday_id)]")
    #department_id = fields.Many2one('hr.department', string='Departamento')
    job_id = fields.Many2one('hr.job', string='Puesto de trabajo')
    contract_type = fields.Selection([
        ('indefinido', 'Indefinido'),
        ('temporal', 'Temporal'),
        ('por_horas', 'Por Horas')
    ], string='Tipo de contrato')
    
    workday_id = fields.Many2one('itshn.workday', string='Jornada')
    contract_type_id = fields.Many2one('hr.contract.type', string='Tipo de Contrato')
    
    

    salary_monthly = fields.Float(string='Sueldo mensual')
    salary_biweekly = fields.Float(string='Sueldo quincenal', compute='_compute_biweekly_salary', store=True)
    salary_per_hour = fields.Float(string='Sueldo por hora', compute='_compute_salary_per_hour', store=True, help="Salario por Hora calculado en base al Salario Mensual y las horas laborales del empleado.")
    salary_daily = fields.Float(string='Sueldo diario', compute='_compute_salary_per_hour', store=True )
    
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('progress', 'En Proceso'),
        ('pending', 'Pendiente de autorizar'),
        ('active', 'Activo'),
        ('in_pause', 'En Pausa'),
        ('done', 'Terminado'),
        ('cancel', 'Cancelado')
    ], string='Estado', default='draft', tracking=True)

    #relacion con el banco 
    bank_id = fields.Many2one('itshn.bank', string='Banco',onlyread=False, domain=[('active', '=', True)])  
    # Filtrar solo bancos activos
    

    account_type = fields.Selection([
        ('ahorro', 'Ahorro'),
        ('planilla', 'Planilla'),
        ('cheque', 'Cheque')
    ], string='Tipo de cuenta')
    currency = fields.Many2one('res.currency', string='Moneda', domain="[('active', '=', True)]",onlyread=False)
    bank_account_number = fields.Char(string='Número de cuenta bancaria')

    area_id = fields.Many2one('itshn.payroll.area', string='Área')
    department_id = fields.Many2one('itshn.payroll.department', string='Departamento',domain="[('area_id', '=', area_id)]", String="Departamento")
    
    paid_in_currency_id = fields.Many2one('res.currency', string='Pago en moneda', domain="[('active','=',True)]")
    
    overtime_hours = fields.Boolean(string='Horas extras')
    compensatory_hours = fields.Boolean(string='Horas compensatorias') 
    
    
    #campo para relacionar con la tabla intermedia de  contrato y estructura de nomina
    structure_ids = fields.One2many(
    'itshn.contract.structure.rel',
    'contract_id',
    string='Nóminas'
    )
    
    company_id = fields.Many2one(
    'res.company',
    string='Compañía',
    default=lambda self: self.env.company,
    required=True,
    index=True
    )
    

    @api.onchange('area_id')
    def _onchange_area_id(self):
        self.department_id = False
        
    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if self.employee_id:
            self.job_id = self.employee_id.job_id
        else:
            self.job_id = False   
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('itshn.contract') or 'Nuevo'
            if vals.get('employee_id') and not vals.get('job_id'):
                employee = self.env['hr.employee'].browse(vals['employee_id'])
                vals['job_id'] = employee.job_id.id if employee.job_id else False
        return super().create(vals_list)

    def write(self, vals):
        if 'employee_id' in vals and not vals.get('job_id'):
            for rec in self:
                employee = self.env['hr.employee'].browse(vals['employee_id'])
                vals['job_id'] = employee.job_id.id if employee.job_id else False
        return super().write(vals)
    
    @api.depends('salary_monthly')
    def _compute_biweekly_salary(self):
        for record in self:
            record.salary_biweekly = (record.salary_monthly or 0.0) / 2
    
    @api.depends('salary_monthly')
    def _compute_salary_per_hour(self):
        for record in self:
            salary_daily = round((record.salary_monthly or 0.0) / 30, 4)
            record.salary_daily = salary_daily
            record.salary_per_hour = round(salary_daily / 8, 4)     
            
     # Botones
    def action_request_authorization(self):
        for rec in self:
            rec.state = 'progress'

    #al estar en proceso se podra pasar a pendiente de autorizacion
    def action_set_to_pending(self):
        for rec in self:
            rec.state = 'pending'
    
    def action_mark_active(self):
        for rec in self:
            rec.state = 'active'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    def action_finish(self):
        for rec in self:
            rec.state = 'done'
    
    def action_reset_to_draft(self):
        for rec in self:
            rec.state = 'draft' 
    
    def action_pause(self):
        for rec in self:
            rec.state = 'in_pause'
         
            
    @api.model
    def get_dashboard_data(self, start_date=None, end_date=None):
    # Filtros opcionales si quisieras aplicar fechas luego
        #domain = [('state', '=', 'active')]
        Contracts = self.env['itshn.contract']
        # Puedes agregar filtros aquí si es necesario
        total_contracts = Contracts.search_count([('state', '=', 'draft')])
        status_overview = {
            'Activo': Contracts.search_count([('state', '=', 'active')]),
            'Borrador': Contracts.search_count([('state', '=', 'draft')]),
            'Cancelado': Contracts.search_count([('state', '=', 'cancel')]),
        }
        
        return {
            'total_contracts': total_contracts,
            'status_overview': status_overview,
            'payment_summary': {
                'Pagado': 120000,
                'Pendiente': 35000,
                'Retrasado': 5000,
            },
            'best_products': [
                {'name': 'Empleado A', 'qty': 10},
                {'name': 'Empleado B', 'qty': 8},
            ],
            'top_salespersons': [
                {'name': 'RRHH 1', 'total_sales': 50000},
                {'name': 'RRHH 2', 'total_sales': 45000},
            ],
        }

    
     
#modelo con tabla intermedia para relacionar contrato con estructura de nomina
class ItshnContractStructureRel(models.Model):
    _name = 'itshn.contract.structure.rel'
    _description = 'Relación entre Contrato y Estructura de Nómina'
    _rec_name = 'contract_id'
    _order = 'contract_id'

    contract_id = fields.Many2one(
        'itshn.contract',
        string='Contrato',
        required=True,
        ondelete='cascade'
    )

    employee_id = fields.Many2one(
        related='contract_id.employee_id',
        store=True,
        readonly=True
    )

    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string='Estructura de Nómina',
        required=True,
        domain="[('state', '=', True)]"
    )
    
    #validacion para que no se repita la misma estructura de nomina en un contrato   
    _sql_constraints = [
    (
        'contract_structure_unique',
        'unique(contract_id, structure_id)',
        'Ya existe esta estructura de nómina para este contrato.'
    ),
]
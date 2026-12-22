from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PayrollStructure(models.Model):
    _name = 'itshn.payroll.structure'
    _description = 'Estructura de Nómina'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # Habilitar chatter
    _rec_name = 'name'    

    name = fields.Char(string='Descripción', required=True, tracking=True)
    monthly_frecuency = fields.Integer(string='Frecuencia Mensual', tracking=True)
    days = fields.Integer(string='Días', tracking=True)
    state = fields.Boolean(string='Activo', default=True, tracking=True)
    
    is_liquidation = fields.Boolean(string='Es liquidación', default=False, tracking=True)

    #campo para los ingresos de la estructura de nómina
    income_ids = fields.One2many(
        'itshn.payroll.structure.income.rel',
        'structure_id',
        string='Ingresos Detallados'
    )
    
    # Bases
    base_ids = fields.One2many(
        'itshn.payroll.structure.base.rel',
        'structure_id',
        string='Bases Detalladas'
    )

    # Deducciones
    deduction_ids = fields.One2many(
        'itshn.payroll.structure.deduction.rel',
        'structure_id',
        string='Deducciones Detalladas'
    )
    
    #provisiones
    provision_ids = fields.One2many(
        'itshn.payroll.structure.provision.rel',
        'structure_id',
        string='Provisiones Detalladas'
    )
    
    #liquidaciones
    liquidation_ids = fields.One2many(
        'itshn.payroll.structure.liquidation.rel',
        'structure_id',
        string='Liquidaciones Detalladas'
    )
    
    @api.constrains('monthly_frecuency', 'days')
    def _check_positive_values(self):
        for record in self:
            if record.monthly_frecuency < 0:
                raise ValidationError("La Frecuencia Mensual no puede ser un número negativo.")
            if record.days < 0:
                raise ValidationError("Los Días no pueden ser un número negativo.")
            
    # en caso de que sea liquidacion se limpiaran los campos de ingresos, bases, deducciones y provisiones
    @api.onchange('is_liquidation')
    def _onchange_is_liquidation(self):
        if self.is_liquidation:
            self.income_ids = [(5, 0, 0)]  # Limpiar ingresos
            self.base_ids = [(5, 0, 0)]    # Limpiar bases
            self.deduction_ids = [(5, 0, 0)] # Limpiar deducciones
            self.provision_ids = [(5, 0, 0)] # Limpiar provisiones
            # en caso se vuelva a mover tambien se limpiaran los campos de liquidaciones
        else:
            self.liquidation_ids = [(5, 0, 0)] # Limpiar liquidaciones
                      

class PayrollStructureIncomeRel(models.Model):
    _name = 'itshn.payroll.structure.income.rel'
    _description = 'Ingresos por Estructura de Nómina'
    _inherit = 'rule.sync.mixin'
    _order = 'sequence'

    structure_id = fields.Many2one('itshn.payroll.structure', string='Estructura', ondelete='cascade')
    income_id = fields.Many2one('itshn.income', string='Ingreso', required=True)
    sequence = fields.Integer() #campo que usara el widget de ordenamiento
    name = fields.Char(
        string='Nombre',
        related='income_id.description',
        store=True,
        readonly=True
    )

    #el siguiente codigo relaciona con el modelo master de las reglas que sera usado en contabilidad consolidando los tipos 

    def _get_rule_name(self):
        return self.income_id.description

    def _get_rule_code(self):
        return self.income_id.id 

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._sync_rule_on_create_batch(records, 'income')
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_rule_on_write('income')
        return res

    def unlink(self):
        self._sync_rule_on_unlink()
        return super().unlink()
        
# Modelo intermedio para bases
class PayrollStructureBaseRel(models.Model):
    _name = 'itshn.payroll.structure.base.rel'
    _description = 'Bases por Estructura de Nómina'
    _order = 'sequence'
    _inherit = 'rule.sync.mixin'

    structure_id = fields.Many2one('itshn.payroll.structure', string='Estructura', ondelete='cascade')
    base_id = fields.Many2one('itshn.base', string='Base', required=True)
    sequence = fields.Integer()
    
    name = fields.Char(
        string='Nombre',
        related='base_id.description',
        store=True,
        readonly=True
    )


    def _get_rule_name(self):
        return self.base_id.description

    def _get_rule_code(self):
        return self.base_id.id 

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._sync_rule_on_create_batch(records, 'base')
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_rule_on_write('base')
        return res

    def unlink(self):
        self._sync_rule_on_unlink()
        return super().unlink()



# Modelo intermedio para deducciones
class PayrollStructureDeductionRel(models.Model):
    _name = 'itshn.payroll.structure.deduction.rel'
    _description = 'Deducciones por Estructura de Nómina'
    _inherit = 'rule.sync.mixin'
    _order = 'sequence'

    structure_id = fields.Many2one('itshn.payroll.structure', string='Estructura', ondelete='cascade')
    deduction_id = fields.Many2one('itshn.deduction', string='Deducción', required=True)
    sequence = fields.Integer()
    
    name = fields.Char(
        string='Nombre',
        related='deduction_id.name',
        store=True,
        readonly=True
    )

    def _get_rule_name(self):
        return self.name

    def _get_rule_code(self):
        return self.deduction_id.id 

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._sync_rule_on_create_batch(records, 'deduction')
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_rule_on_write('deduction')
        return res

    def unlink(self):
        self._sync_rule_on_unlink()
        return super().unlink()
    
# Modelo intermedio para provisiones
class PayrollStructureProvisionRel(models.Model):
    _name = 'itshn.payroll.structure.provision.rel'
    _description = 'Provisiones por Estructura de Nómina'
    _order = 'sequence'
    _inherit = 'rule.sync.mixin'

    structure_id = fields.Many2one('itshn.payroll.structure', string='Estructura', ondelete='cascade')
    provision_id = fields.Many2one('itshn.provision', string='Provisión', required=True)
    sequence = fields.Integer()

    def _get_rule_name(self):
        return self.name

    def _get_rule_code(self):
        return self.provision_id.id 

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._sync_rule_on_create_batch(records, 'provision')
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_rule_on_write('provision')
        return res

    def unlink(self):
        self._sync_rule_on_unlink()
        return super().unlink()
    

#modelo para las liquidaciones 
class PayrollStructureLiquidationRel(models.Model):
    _name = 'itshn.payroll.structure.liquidation.rel'
    _description = 'Liquidaciones por Estructura de Nómina'
    _order = 'sequence'
    _inherit = 'rule.sync.mixin'

    structure_id = fields.Many2one('itshn.payroll.structure', string='Estructura', ondelete='cascade')
    liquidation_id = fields.Many2one('itshn.liquidation', string='Liquidación', required=True)
    sequence = fields.Integer()

    def _get_rule_name(self):
        return self.liquidation_id.name

    def _get_rule_code(self):
        return self.liquidation_id.id 

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._sync_rule_on_create_batch(records, 'liquidation')
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_rule_on_write('liquidation')
        return res

    def unlink(self):
        self._sync_rule_on_unlink()
        return super().unlink()
    

class ItshnStructureIncomeBase(models.Model):
    _name = 'itshn.structure.incomebase'
    _description = 'Ingreso/Base por Estructura'
    _order = 'sequence'

    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string='Estructura de Nómina',
        ondelete='cascade',
        required=True,
    )
    name = fields.Char(string='Nombre', required=True)
    code = fields.Char(string='Código', required=True)
    sequence = fields.Integer(string='Secuencia', default=10)
    type = fields.Selection(
        [('Income', 'Ingreso'), ('Base', 'Base')],
        string='Tipo',
    )

    _sql_constraints = [
        ('code_structure_unique', 'unique(code, structure_id)', 'Este código ya existe en esta estructura.')
    ]
    
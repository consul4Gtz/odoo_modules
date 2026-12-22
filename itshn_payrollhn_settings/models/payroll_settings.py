from odoo import models, fields, api

class PayrollSettingsConf(models.TransientModel):
    _inherit = 'res.config.settings'
    _description = 'Payroll Settings Configuration'

    excedente_en_meses = fields.Integer(string='Excedente en Meses 13avo/14avo')
    tipo_nomina_13avo_id = fields.Many2one('itshn.type', string='Tipo de Nómina 13avo')
    tipo_nomina_14avo_id = fields.Many2one('itshn.type', string='Tipo de Nómina 14avo')
    
    #parametro de nomina 
    Salario_minimo = fields.Float(string='Salario Mínimo', readonly=False)
    company_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)
    isr_id = fields.Many2one('itshn.payroll.isr', string='Parámetros ISR', domain="[('company_id', '=', company_id), ('estado', '=', True)]")
    ihss_id = fields.Many2one('itshn.payroll.ihss', string='Parámetros IHSS', domain="[('company_id', '=', company_id), ('estado', '=', True)]")
    rap_id = fields.Many2one('itshn.payroll.rap', string='Parámetros RAP', domain="[('company_id', '=', company_id),('estado', '=', True)]")
    iv_id = fields.Many2one('itshn.ivparam', string='Parámetros IV', domain="[('company_id', '=', company_id), ('estado', '=', True)]")
    
    #paraemtros contables 
    aplica_contabilidad = fields.Boolean(string='¿Aplica Contabilidad?')
    
    #dairio para registrar los movimientos de la nomina
    journal_id = fields.Many2one(
        'account.journal',
        string='Diario contable',
        domain="[('type', '=', 'general'), ('company_id', '=', company_id)]",
        required=False
    )


    @api.model
    def get_values(self):
        res = super(PayrollSettingsConf, self).get_values()
        ICP = self.env['ir.config_parameter'].sudo()
        tipo_nomina_13avo_id = ICP.get_param('itshn_payroll.tipo_nomina_13avo_id', default=False)
        tipo_nomina_14avo_id = ICP.get_param('itshn_payroll.tipo_nomina_14avo_id', default=False)
        isr_id = ICP.get_param('itshn_payroll.isr_id')
        ihss_id = ICP.get_param('itshn_payroll.ihss_id')
        rap_id = ICP.get_param('itshn_payroll.rap_id')
        iv_id = ICP.get_param('itshn_payroll.iv_id')

        journal_id = ICP.get_param('itshn_payroll.journal_id')
        
        res.update(
            excedente_en_meses=int(ICP.get_param('itshn_payroll.excedente_en_meses', default=10)),
            aplica_contabilidad=ICP.get_param('itshn_payroll.aplica_contabilidad', default='False') == 'True',
            Salario_minimo=float(ICP.get_param('itshn_payroll.Salario_minimo', default=0.0)),
            tipo_nomina_13avo_id=int(tipo_nomina_13avo_id) if tipo_nomina_13avo_id else False,
            tipo_nomina_14avo_id=int(tipo_nomina_14avo_id) if tipo_nomina_14avo_id else False,
            isr_id=self.env['itshn.payroll.isr'].browse(int(isr_id)).exists() if isr_id else False,
            ihss_id=self.env['itshn.payroll.ihss'].browse(int(ihss_id)).exists() if ihss_id else False,
            rap_id=self.env['itshn.payroll.rap'].browse(int(rap_id)).exists() if rap_id else False,
            iv_id=self.env['itshn.ivparam'].browse(int(iv_id)).exists() if iv_id else False,
            journal_id = int(journal_id) if journal_id else False,
        )
        
        # Convertir IDs enteros a conjuntos de registros si existen
        res['tipo_nomina_13avo_id'] = self.env['itshn.type'].browse(res['tipo_nomina_13avo_id']).exists() if res['tipo_nomina_13avo_id'] else False
        res['tipo_nomina_14avo_id'] = self.env['itshn.type'].browse(res['tipo_nomina_14avo_id']).exists() if res['tipo_nomina_14avo_id'] else False
        
        return res

    def set_values(self):
        super(PayrollSettingsConf, self).set_values()
        ICP = self.env['ir.config_parameter'].sudo()
        ICP.set_param('itshn_payroll.excedente_en_meses', self.excedente_en_meses)
        ICP.set_param('itshn_payroll.aplica_contabilidad', self.aplica_contabilidad)
        ICP.set_param('itshn_payroll.Salario_minimo', self.Salario_minimo)
        
        ICP.set_param('itshn_payroll.tipo_nomina_13avo_id', self.tipo_nomina_13avo_id.id if self.tipo_nomina_13avo_id else False)
        ICP.set_param('itshn_payroll.tipo_nomina_14avo_id', self.tipo_nomina_14avo_id.id if self.tipo_nomina_14avo_id else False)
        ICP.set_param('itshn_payroll.isr_id', self.isr_id.id if self.isr_id else False)
        ICP.set_param('itshn_payroll.ihss_id', self.ihss_id.id if self.ihss_id else False)
        ICP.set_param('itshn_payroll.rap_id', self.rap_id.id if self.rap_id else False)
        ICP.set_param('itshn_payroll.iv_id', self.iv_id.id if self.iv_id else False)

        ICP.set_param('itshn_payroll.journal_id', self.journal_id.id if self.journal_id else False)


    @api.model
    def create(self, vals):
        record = super(PayrollSettingsConf, self).create(vals)
        self._cleanup_config_parameters()
        return record

    def write(self, vals):
        result = super(PayrollSettingsConf, self).write(vals)
        self._cleanup_config_parameters()
        return result

    def _cleanup_config_parameters(self):
        ICP = self.env['ir.config_parameter'].sudo()
        tipo_nomina_13avo_id = ICP.get_param('itshn_payroll.tipo_nomina_13avo_id', default=False)
        tipo_nomina_14avo_id = ICP.get_param('itshn_payroll.tipo_nomina_14avo_id', default=False)
        
        if tipo_nomina_13avo_id and not self.env['itshn.type'].browse(int(tipo_nomina_13avo_id)).exists():
            ICP.set_param('itshn_payroll.tipo_nomina_13avo_id', False)
        if tipo_nomina_14avo_id and not self.env['itshn.type'].browse(int(tipo_nomina_14avo_id)).exists():
            ICP.set_param('itshn_payroll.tipo_nomina_14avo_id', False)
        
        # ISR
        isr_id = ICP.get_param('itshn_payroll.isr_id', default=False)
        if isr_id and not self.env['itshn.payroll.isr'].browse(int(isr_id)).exists():
            ICP.set_param('itshn_payroll.isr_id', False)

        # IHSS
        ihss_id = ICP.get_param('itshn_payroll.ihss_id', default=False)
        if ihss_id and not self.env['itshn.payroll.ihss'].browse(int(ihss_id)).exists():
            ICP.set_param('itshn_payroll.ihss_id', False)

        # RAP
        rap_id = ICP.get_param('itshn_payroll.rap_id', default=False)
        if rap_id and not self.env['itshn.payroll.rap'].browse(int(rap_id)).exists():
            ICP.set_param('itshn_payroll.rap_id', False)

        # IV
        iv_id = ICP.get_param('itshn_payroll.iv_id', default=False)
        if iv_id and not self.env['itshn.ivparam'].browse(int(iv_id)).exists():
            ICP.set_param('itshn_payroll.iv_id', False)
        
        #
        journal_id = ICP.get_param('itshn_payroll.journal_id', default=False)
        if journal_id and not self.env['account.journal'].browse(int(journal_id)).exists():
            ICP.set_param('itshn_payroll.journal_id', False)

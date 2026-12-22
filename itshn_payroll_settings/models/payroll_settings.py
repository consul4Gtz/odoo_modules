from odoo import models, fields, api

class PayrollSettingsConf(models.TransientModel):
    _inherit = 'res.config.settings'
    _description = 'Payroll Settings Configuration'

    excedente_en_meses = fields.Integer(string='Excedente en Meses 13avo/14avo')
    tipo_nomina_13avo_id = fields.Many2one('itshn.type', string='Tipo de Nómina 13avo')
    tipo_nomina_14avo_id = fields.Many2one('itshn.type', string='Tipo de Nómina 14avo')

    @api.model
    def get_values(self):
        res = super(PayrollSettingsConf, self).get_values()
        ICP = self.env['ir.config_parameter'].sudo()
        tipo_nomina_13avo_id = ICP.get_param('itshn_payroll.tipo_nomina_13avo_id', default=False)
        tipo_nomina_14avo_id = ICP.get_param('itshn_payroll.tipo_nomina_14avo_id', default=False)
        
        res.update(
            excedente_en_meses=int(ICP.get_param('itshn_payroll.excedente_en_meses', default=10)),
            tipo_nomina_13avo_id=int(tipo_nomina_13avo_id) if tipo_nomina_13avo_id else False,
            tipo_nomina_14avo_id=int(tipo_nomina_14avo_id) if tipo_nomina_14avo_id else False,
        )
        
        # Convertir IDs enteros a conjuntos de registros si existen
        res['tipo_nomina_13avo_id'] = self.env['itshn.type'].browse(res['tipo_nomina_13avo_id']).exists() if res['tipo_nomina_13avo_id'] else False
        res['tipo_nomina_14avo_id'] = self.env['itshn.type'].browse(res['tipo_nomina_14avo_id']).exists() if res['tipo_nomina_14avo_id'] else False
        
        return res

    def set_values(self):
        super(PayrollSettingsConf, self).set_values()
        ICP = self.env['ir.config_parameter'].sudo()
        ICP.set_param('itshn_payroll.excedente_en_meses', self.excedente_en_meses)
        ICP.set_param('itshn_payroll.tipo_nomina_13avo_id', self.tipo_nomina_13avo_id.id if self.tipo_nomina_13avo_id else False)
        ICP.set_param('itshn_payroll.tipo_nomina_14avo_id', self.tipo_nomina_14avo_id.id if self.tipo_nomina_14avo_id else False)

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

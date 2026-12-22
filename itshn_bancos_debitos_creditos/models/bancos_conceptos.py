from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError

class BancosConceptos(models.Model):
    _name = 'itshn.bancos.conceptos'
    _description = 'Conceptos Bancarios'

    name = fields.Char('Descripción', required=True)
    tipo = fields.Selection([('debito', 'Débito'), ('credito', 'Crédito')], string='Tipo', required=True)
    estado = fields.Selection([('borrador', 'Borrador'), ('activo', 'Activo')], string='Estado', default='borrador')
    cuenta_id = fields.Many2one('account.account', string='Cuenta', required=True)
    active = fields.Boolean(string='Active', default=True)

    def button_validar(self):
        self.estado = 'activo'
        
    def button_disable(self):
        self.estado = 'borrador'

    def unlink(self):
        raise UserError(_('No está permitido borrar registros en este modelo.'))


class BancosDocumento(models.Model):
    _name = 'itshn.bancos.documento'
    _description = 'Documento Bancario'
    
    name = fields.Char('Nombre', required=True, default='Borrador')
    referencia = fields.Char('Referencia')
    fecha = fields.Date('Fecha', required=True, default=fields.Date.context_today)
    diario_id = fields.Many2one('account.journal', string='Diario')
    cuenta_id = fields.Many2one('account.account', string='Banco', domain=[('es_banco', '=', True)], required=True)
    moneda_id = fields.Many2one('res.currency', string='Moneda', required=True)
    compania_id = fields.Many2one('res.company', string='Compañía', required=True, default=lambda self: self.env.company)
    estado = fields.Selection([('borrador', 'Borrador'), ('publicado', 'Publicado'), ('cancelado', 'Cancelado')], string='Estado', default='borrador')
    line_ids = fields.One2many('itshn.bancos.linea', 'documento_id', string='Líneas')
    asiento_id = fields.Many2one('account.move', string='Asiento Contable', readonly=True)


    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'name': 'Borrador',
            'estado': 'borrador',
            'asiento_id': False,
        })
        return super(BancosDocumento, self).copy(default)

    def button_publicar(self):
        if self.estado == 'borrador':
            sequence = self.env['ir.sequence'].next_by_code('bancos.documento') or _('Nuevo')
            self.write({'name': sequence, 'estado': 'publicado'})
            self.generar_asiento_contable()
        else:
            # Aquí se manejarían casos donde el botón de publicar es presionado en un estado que no es borrador.
            pass
    
    def generar_asiento_contable(self):
        self.ensure_one()
        lineas_asiento = []
        for line in self.line_ids:
            lineas_asiento.append((0, 0, {
                'name': line.etiqueta,
                'account_id': line.concepto_id.cuenta_id.id,
                'amount_currency': line.monto,
                'currency_id': self.moneda_id.id,
                'analytic_distribution': line.analytic_distribution,
            }))
            lineas_asiento.append((0, 0, {
                'name':  line.etiqueta,
                'account_id': self.cuenta_id.id,
                'amount_currency': -line.monto,
                'currency_id': self.moneda_id.id,
            }))
        move = self.env['account.move'].create({
            'journal_id': self.diario_id.id,
            'date': self.fecha,
            'ref': self.referencia,
            'line_ids': lineas_asiento,
        })
        self.asiento_id = move
        move.action_post()
        self.estado = 'publicado'
        return True

    def button_cancelar(self):
        self.ensure_one()
        if self.asiento_id:
            self.asiento_id.button_cancel()
        self.estado = 'cancelado'
        return True
    

class BancosLinea(models.Model):
    _name = 'itshn.bancos.linea'
    _description = 'Línea del Documento Bancario'

    documento_id = fields.Many2one('itshn.bancos.documento', string='Documento')
    concepto_id = fields.Many2one('itshn.bancos.conceptos', string='Concepto', required=True)
    etiqueta = fields.Char('Etiqueta')
    monto = fields.Float('Monto')
    tipo = fields.Selection(related='concepto_id.tipo', string='Tipo', readonly=True, store=True)
    company_id = fields.Many2one('res.company', string='Compañía', default=lambda self: self.env.company)
    debit = fields.Float(compute='_compute_debit_credit', string='Debito', store=True)
    credit = fields.Float(compute='_compute_debit_credit', string='Credito', store=True)
    analytic_distribution = fields.Json(inverse="_inverse_analytic_distribution")
    analytic_precision = fields.Integer(
        store=False,
        default=lambda self: self.env['decimal.precision'].precision_get("Percentage Analytic"),
    )

    def _inverse_analytic_distribution(self):
        pass
    
    @api.onchange('concepto_id')
    def _onchange_concepto_id(self):
        self.tipo = self.concepto_id.tipo if self.concepto_id else False
    
    @api.onchange('monto')
    def _onchange_monto(self):
        if self.tipo == 'credito':
            self.monto = abs(self.monto) * -1
    
    @api.depends('monto')
    def _compute_debit_credit(self):
        for record in self:
            if record.monto >= 0:
                record.debit = record.monto
                record.credit = 0
            else:
                record.debit = 0
                record.credit = -record.monto


class AccountAccount(models.Model):
    _inherit = 'account.account'
    
    es_banco = fields.Boolean(string="Es banco", default=False)
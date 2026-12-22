from odoo import _, api, fields, models
from odoo.exceptions import UserError


class StockRemission(models.Model):
    _name = 'stock.remission'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _description = "Remisión"
    _order = 'date desc, name desc, id desc'

    company_id = fields.Many2one(
        comodel_name='res.company', string='Company', required=True, index=True,
        default=lambda self: self.env.company
    )

    name = fields.Char(
        string='Number', required=True, readonly=True, copy=False, default='/'
    )
    partner_id = fields.Many2one(
        comodel_name='res.partner', readonly=True, tracking=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
        string='Direccion entega', change_default=True
    )

    ref = fields.Char(string="Referencia", copy=False,)

    date = fields.Date(required=True, index=True, readonly=True,
                       default=fields.Date.context_today)
    state = fields.Selection(
        selection=[
            ('draft', 'Borrador'),
            ('posted', 'Publicado'),
            ('cancel', 'Cancelado')
        ], required=True, readonly=True, copy=False, tracking=True, default='draft')
    user_id = fields.Many2one(
        comodel_name='res.users', copy=False, tracking=True, string='Usuario',
        default=lambda self: self.env.user
    )
    line_ids = fields.One2many(
        comodel_name='stock.remission.line', inverse_name='remission_id', string='Líneas',
        copy=True, readonly=True
    )
    narration = fields.Text(string="Notas",)
    serie_id = fields.Many2one("remission.serie", required=True, readonly=True,
                               )
    doc_origin_type = fields.Selection(
        selection=[
            ('outgoing', 'Entrega'),
            ('internal', 'Transferencia'),
            ('out_invoice', 'Factura'),
        ],
        string="Tipo Doc.Origen", required=True,
        readonly=True
    )
    picking_type_id = fields.Many2one("stock.picking.type", string="Operation Type", readonly=True,
                                      )
    origin_picking_ids = fields.Many2many("stock.picking", string="Picking", readonly=True)
    origin_invoice_ids = fields.Many2many("account.move", string="Invoices", readonly=True )

    def _l10n_hn_edi_validations(self):
        self.ensure_one()
        sequence = self.serie_id.sequence_id
        if not sequence:
            raise UserError(_('In order to validate the remission, is necessary assign a sequence in the serie.'))
        if not self.date:
            raise UserError(_('The date is required to HN to ensure that is valid.'))
        if sequence.l10n_hn_edi_cai_id.authorization_end_date < self.date:
            raise UserError(_('Fiscal date expired %s') % sequence.l10n_hn_edi_cai_id.authorization_end_date)
        if sequence.l10n_hn_edi_cai_id.authorization_date > self.date:
            raise UserError(_('Fiscal date expired %s ') % (sequence.l10n_hn_edi_cai_id.authorization_date))
        if sequence.l10n_hn_max_range_number < sequence.number_next_actual:
            raise UserError(_('Fiscal correlative expired %s') % sequence.l10n_hn_max_range_number)
        if sequence.number_next_actual < sequence.l10n_hn_min_range_number:
            raise UserError(_('Fiscal correlative expired %s ') % (sequence.l10n_hn_min_range_number))

    def action_post(self):
        for rec in self:
            rec._l10n_hn_edi_validations()
            rec.state = 'posted'
            rec.name = rec.serie_id.sequence_id.with_context(
                ir_sequence_date=rec.date).next_by_id() if rec.name == '/' else rec.name

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    def action_draft(self):
        for rec in self:
            rec.state = 'draft'

    def action_load_lines(self):
        for rec in self:
            rec.line_ids.sudo().unlink()
            if rec.doc_origin_type == 'out_invoice':
                lineas_factura_ids = rec.origin_invoice_ids.mapped('invoice_line_ids')
                for line in lineas_factura_ids:
                    vals = {
                        'remission_id': rec.id,
                        'account_move_id': line.id,
                    }
                    linea_remision = self.env['stock.remission.line'].sudo().create(vals)
                    linea_remision.onchange_stock_invoice_id()
            else:
                lineas_picking_ids = rec.origin_picking_ids.mapped('move_line_ids_without_package')
                for line in lineas_picking_ids:
                    vals = {
                        'remission_id': rec.id,
                        'stock_moveline_id': line.id,
                    }
                    linea_remision = self.env['stock.remission.line'].sudo().create(vals)
                    linea_remision.onchange_stock_invoice_id()


class StockRemissionLine(models.Model):
    _name = "stock.remission.line"
    _description = "Línieas Remisión"
    _order = "id asc"
    _check_company_auto = True

    remission_id = fields.Many2one('stock.remission', index=True, required=True, readonly=True,
                                   ondelete="cascade")
    doc_origin_type = fields.Selection(related='remission_id.doc_origin_type')
    company_id = fields.Many2one(related='remission_id.company_id', store=True, readonly=True)
    stock_moveline_id = fields.Many2one(comodel_name="stock.move.line", string="Producto Entrega")
    account_move_id = fields.Many2one(comodel_name="account.move.line", string="Producto Factura")
    product_id = fields.Many2one(comodel_name="product.product", string="Producto")
    sequence = fields.Integer(default=10)
    lote_serie = fields.Char(string='Lote/Serie')
    qty = fields.Float(string='Cantidad')
    cost = fields.Float(string='Costo')
    product_uom_id = fields.Many2one(comodel_name="uom.uom", string="Unidad Medida")

    @api.onchange('stock_moveline_id', 'account_move_id')
    def onchange_stock_invoice_id(self):
        for rec in self:
            if rec.doc_origin_type == 'out_invoice':
                line = rec.account_move_id
                rec.product_id = line.product_id
                rec.lote_serie = ''
                rec.qty = line.quantity
                rec.product_uom_id = line.product_uom_id
                rec.cost = rec.stock_moveline_id.move_id.costo
            else:
                line = rec.stock_moveline_id
                rec.product_id = line.product_id
                rec.lote_serie = line.lot_id.name
                rec.qty = line.qty_done
                rec.product_uom_id = line.product_uom_id
                rec.cost = rec.stock_moveline_id.move_id.costo


class RemissionSerie(models.Model):
    _name = "remission.serie"
    _description = "Series Remisión"
    _order = "id asc"
    _check_company_auto = True

    name = fields.Char(string="Nombre", required=True)
    sequence_id = fields.Many2one('ir.sequence', string='Secuencia', copy=False, required=True)
    company_id = fields.Many2one('res.company', index=True, default=lambda self: self.env.company)
    sequence = fields.Integer(default=10)

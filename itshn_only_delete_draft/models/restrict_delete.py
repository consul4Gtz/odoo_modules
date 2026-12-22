from odoo import api, models, _
from odoo.exceptions import UserError

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft(self):
        for record in self:
            if 'state' not in record._fields:
                raise UserError(_("Este registro no puede eliminarse porque no se puede verificar su estado."))
            if record.state != 'draft':
                raise UserError(_("Solo se puede eliminar una orden de compra en estado Borrador."))


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft(self):
        for record in self:
            if 'state' not in record._fields:
                raise UserError(_("Este registro no puede eliminarse porque no se puede verificar su estado."))
            if record.state != 'draft':
                raise UserError(_("Solo se puede eliminar una orden de venta en estado Borrador."))


class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft(self):
        for record in self:
            if 'state' not in record._fields:
                raise UserError(_("Este registro no puede eliminarse porque no se puede verificar su estado."))
            if record.state != 'draft':
                raise UserError(_("Solo se pueden eliminar registros en estado Borrador."))


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft(self):
        for record in self:
            if 'state' not in record._fields:
                raise UserError(_("Este registro no puede eliminarse porque no se puede verificar su estado."))
            if record.state != 'draft':
                raise UserError(_("Solo se pueden eliminar pagos en estado Borrador."))


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft(self):
        for record in self:
            if 'state' not in record._fields:
                raise UserError(_("Este registro no puede eliminarse porque no se puede verificar su estado."))
            if record.state != 'draft':
                raise UserError(_("Solo se pueden eliminar entregas/recepciones en estado Borrador."))
            
class StockMove(models.Model):
    _inherit = 'stock.move'

    @api.ondelete(at_uninstall=False)
    def _unlink_if_draft(self):
        for record in self:
            if 'state' not in record._fields:
                raise UserError(_("Este registro no puede eliminarse porque no se puede verificar su estado."))
            if record.state != 'draft':
                raise UserError(_("Solo se pueden eliminar movimientos de stock en estado Borrador."))




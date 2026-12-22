from odoo import models, fields, api

class VendorPurchasesReport(models.Model):
    _name = 'vendor.purchases.report'
    _description = 'Reporte de Compras por Proveedor'

    # Campos del reporte
    type = fields.Char(string="Tipo")  # 'Cargo' para facturas, 'Crédito' para notas de crédito
    document = fields.Char(string="Documento")
    accounting_date = fields.Date(string="Fecha de Contabilización")
    due_date = fields.Date(string="Fecha de Vencimiento")
    supplier = fields.Char(string="Proveedor")
    reference = fields.Char(string="Referencia")
    subtotal = fields.Float(string="Subtotal")
    tax_total = fields.Float(string="Impuesto")
    total = fields.Float(string="Total")
    payment_state = fields.Selection([
        ('not_paid', 'No Pagado'),
        ('in_payment', 'En Proceso de Pago'),
        ('paid', 'Pagado'),
        ('partial', 'Parcialmente Pagado'),
        ('reversed', 'Revertido'),
        ('blocked', 'Bloqueado'),
        ('invoicing_legacy', 'Aplicación de Facturación Legada')
    ], string="Estado de Pago")
    
    currency = fields.Many2one('res.currency', string="Moneda")
    currency_local_id = fields.Many2one('res.currency', string="Moneda Local")
    #amount_total_signed 

    # am.invoice_currency_rate as rate_invoice,
    # CASE 
    #                 WHEN A.rate_invoice NOT IN (0, 1) THEN A.exento / NULLIF(A.rate_invoice, 0) 
    #                 ELSE A.exento 
    #                 END
    @api.model
    def generate_report_data(self, start_date, end_date, company_id):
        query = """
            SELECT
                row_number() OVER () AS id,
                CASE
                    WHEN am.move_type = 'in_invoice' THEN 'Cargo'
                    WHEN am.move_type = 'in_refund' THEN 'Crédito'
                END AS type,
                am.name AS document,
                am.date AS accounting_date,
                am.invoice_date_due AS due_date,
                rp.name AS supplier,
                am.ref AS reference,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_untaxed  / NULLIF(am.invoice_currency_rate, 0) ) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)  -- solo cuando la moneda local es diferente a la moneda de la factura 
                    ELSE am.amount_untaxed * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                END AS subtotal,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_tax / NULLIF(am.invoice_currency_rate, 0) ) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END) -- solo cuando la moneda local es diferente a la moneda de la factura 
                    ELSE am.amount_tax * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                END AS tax_total,
                CASE 
                    WHEN  am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_total / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)-- solo cuando la moneda local es diferente a la moneda de la factura 
                    ELSE am.amount_total * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                END AS total,
                am.payment_state AS payment_state,
                am.currency_id AS currency,
                am.currency_local_id AS currency_local_id
            FROM account_move am
            LEFT JOIN res_partner rp ON am.partner_id = rp.id
            WHERE am.move_type IN ('in_invoice', 'in_refund')
              AND am.state = 'posted'
              AND am.invoice_date BETWEEN %s AND %s
              AND am.company_id = %s
            ORDER BY am.invoice_date DESC
        """

        self.env.cr.execute(query, (start_date, end_date, company_id))
        result = self.env.cr.dictfetchall()

        # Limpiar registros anteriores
        self.search([]).unlink()

        # Crear nuevos registros
        for record in result:
            self.create(record)

        return True


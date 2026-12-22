from odoo import models, fields, api

class ProductPurchasesReport(models.Model):
    _name = 'product.purchases.report'
    _description = 'Reporte de Compras por Producto'

    # Campos del reporte
    type = fields.Char(string="Tipo")  # 'Cargo' para facturas, 'Crédito' para notas de crédito
    document = fields.Char(string="Documento")
    accounting_date = fields.Date(string="Fecha de Contabilización")
    due_date = fields.Date(string="Fecha de Vencimiento")
    supplier = fields.Char(string="Proveedor")
    #reference = fields.Char(string="Referencia")
    product = fields.Char(string="Producto")
    reference = fields.Char(string="Referencia")
    quantity = fields.Float(string="Cantidad")
    price = fields.Float(string="Precio")
    subtotal = fields.Float(string="Subtotal")
    tax_total = fields.Float(string="Impuesto")
    debit = fields.Float(string="Débito")
    credit = fields.Float(string="Crédito")
    balance = fields.Float(string="Saldo")
    total_purchase = fields.Float(string="Total con Impuesto")
    currency = fields.Many2one('res.currency', string="Moneda")
    currency_local_id = fields.Many2one('res.currency', string="Moneda Local")
    uom_ratio = fields.Float(string="factor de UOM")
    category_id = fields.Many2one('product.category', string="Categoría de Producto")
     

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
                pp.default_code AS reference,
                COALESCE(pt.name ->> 'es_MX', pt.name ->> 'es_ES', pt.name ->> 'es_419', pt.name ->> 'en_US')  AS product,
                CASE --CUANDO EL FACTOR SEA DISTINTO DE 1
                    WHEN (1 / NULLIF(u.factor, 0)) != 1 THEN  (1 / NULLIF(u.factor, 0)) * aml.quantity * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                    ELSE aml.quantity * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                END AS quantity,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (aml.price_unit / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN (1 / NULLIF(u.factor, 0)) != 1 THEN (u.factor) ELSE 1 END)--validar que la cantidad sea ade
                    ELSE aml.price_unit * (CASE WHEN (1 / NULLIF(u.factor, 0)) != 1 THEN (u.factor) ELSE 1 END)
                END AS price,
                CASE
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (aml.price_total / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)  -- solo cuando la moneda local es diferente a la moneda de la factura
                    ELSE aml.price_total * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                END AS total_purchase,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (aml.price_subtotal / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                    ELSE aml.price_subtotal * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                END AS subtotal,
                CASE
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN ((aml.price_total - aml.price_subtotal) /NULLIF(am.invoice_currency_rate, 0) ) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
                    ELSE (aml.price_total - aml.price_subtotal) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END) 
                END AS tax_total,
                (1 / NULLIF(u.factor, 0)) AS uom_ratio,
                aml.debit AS debit,
                pt.categ_id AS category_id,
                aml.credit AS credit,
                aml.balance AS balance,
                am.currency_id AS currency,
                am.currency_local_id AS currency_local_id
            FROM account_move_line aml
            JOIN account_move am ON aml.move_id = am.id
            LEFT JOIN product_product pp ON aml.product_id = pp.id
            LEFT JOIN product_template pt ON pp.product_tmpl_id = pt.id
            LEFT JOIN res_partner rp ON am.partner_id = rp.id
            LEFT JOIN uom_uom u ON aml.product_uom_id = u.id
            WHERE am.move_type IN ('in_invoice', 'in_refund') AND am.state = 'posted' AND aml.product_id IS NOT NULL
              AND am.date BETWEEN %s AND %s
              AND am.company_id = %s
            ORDER BY am.date DESC
        """

        self.env.cr.execute(query, (start_date, end_date, company_id))
        result = self.env.cr.dictfetchall()

        # Limpiar registros anteriores
        self.search([]).unlink()

        # Crear nuevos registros
        for record in result:
            self.create(record)

        return True

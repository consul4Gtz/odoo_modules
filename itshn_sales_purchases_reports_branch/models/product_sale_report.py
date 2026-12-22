from odoo import models, fields, api

class ProductSaleReport(models.Model):
    _name = 'product.sale.report'
    _description = 'Reporte de ventas'

    # Campos del reporte
    line_id = fields.Integer(string="ID de la Línea")
    type = fields.Char(string="Tipo")  # 'Cargo' para facturas, 'Crédito' para notas de crédito
    invoice_id = fields.Many2one('account.move', string="Documento")
    accounting_date = fields.Date(string="Fecha de Contabilización")
    due_date = fields.Date(string="Fecha de Vencimiento")
    customer = fields.Many2one('res.partner', string="Cliente")
    product_id = fields.Many2one('product.product', string="Producto")
    internal_reference = fields.Char(string="Referencia Interna")
    quantity = fields.Float(string="Cantidad")
    price_unit = fields.Float(string="Precio Unitario")
    total = fields.Float(string="Total Venta")
    cost = fields.Float(string="Costo")
    gross_profit = fields.Float(string="Ganancia Bruta")
    gross_profit_percentage = fields.Float(string="Porcentaje de Ganancia")
    debit = fields.Float(string="Débito")
    credit = fields.Float(string="Crédito")
    balance = fields.Float(string="Saldo")
    company_id = fields.Many2one('res.company', string="Compañía")
    currency_id = fields.Many2one('res.currency', string="Moneda")
    currency_local_id = fields.Many2one('res.currency', string="Moneda Local")
    category_id = fields.Many2one('product.category', string="Categoría de Producto")
    document_name = fields.Char(
        string="Factura",
        compute="_compute_document_name",
        store=True,
    )
    #rama 
    branch_id = fields.Many2one(
        'res.branch', string="Rama", related='invoice_id.branch_id', store=True, readonly=True)
    

    @api.depends('invoice_id')
    def _compute_document_name(self):
        for record in self:
            record.document_name = record.invoice_id.name if record.invoice_id else ''

    @api.model
    def generate_report_data(self, start_date, end_date, company_id):
        """
        Genera los datos del reporte de ventas por producto según el rango de fechas y la compañía.
        """
        # Calcular los costos por línea de movimiento y almacenarlos en un diccionario
        # CASE 
        #             WHEN  am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_total / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)-- solo cuando la moneda local es diferente a la moneda de la factura 
        #             ELSE am.amount_total * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
        #         END AS total,
        self.env.cr.execute("""
            SELECT
                aml.id AS line_id, -- Identificador único de la línea
                aml.product_cost * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END) AS total_cost
            FROM account_move_line aml
            JOIN account_move am ON aml.move_id = am.id
            JOIN res_company rc ON rc.id = am.company_id
            WHERE am.move_type IN ('out_invoice', 'out_refund') -- Solo facturas y notas de crédito
            AND am.state = 'posted' -- Solo movimientos publicados
            AND am.date BETWEEN %s AND %s -- Rango de fechas
            AND am.company_id = %s -- Compañía específica
            AND aml.product_id IS NOT NULL -- Excluir líneas sin producto
        """, (start_date, end_date, company_id))

        cost_data = {row['line_id']: row['total_cost'] for row in self.env.cr.dictfetchall()}
         # CASE 
        #             WHEN  am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_total / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)-- solo cuando la moneda local es diferente a la moneda de la factura 
        #             ELSE am.amount_total * (CASE WHEN am.move_type = 'in_refund' THEN -1 ELSE 1 END)
        #         END AS total,
        # Obtener los datos del reporte con los costos precalculados
        query = """
            SELECT
                    row_number() OVER () AS id,
                    aml.id AS line_id,
                    CASE
                        WHEN am.move_type = 'out_invoice' THEN 'Cargo'
                        WHEN am.move_type = 'out_refund' THEN 'Crédito'
                    END AS type,
                    aml.move_id AS invoice_id,
                    am.date AS accounting_date,
                    am.invoice_date_due AS due_date,
                    am.partner_id AS customer,
                    aml.product_id AS product_id,
                    pt.default_code AS internal_reference,
                    CASE --CUANDO EL FACTOR SEA DISTINTO DE 1
                        WHEN (1 / NULLIF(u.factor, 0)) != 1 THEN  (1 / NULLIF(u.factor, 0)) * aml.quantity * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                        ELSE aml.quantity * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                    END AS quantity,
                    CASE 
                        WHEN am.invoice_currency_rate NOT IN (0, 1)THEN (aml.price_unit / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN (1 / NULLIF(u.factor, 0)) != 1 THEN (u.factor) ELSE 1 END)--validar que la cantidad sea ade
                        ELSE aml.price_unit * (CASE WHEN (1 / NULLIF(u.factor, 0)) != 1 THEN (u.factor) ELSE 1 END)
                    END AS price_unit,
                    CASE 
                        WHEN am.invoice_currency_rate NOT IN (0, 1)THEN (aml.price_subtotal / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                        ELSE aml.price_subtotal * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                    END AS total,
                    pt.categ_id AS category_id,
                    aml.debit AS debit,
                    aml.credit AS credit,
                    aml.balance AS balance,
                    aml.company_id AS company_id,
                    am.currency_id AS currency_id,
                    am.currency_local_id AS currency_local_id
                FROM account_move_line aml
                JOIN account_move am ON am.id = aml.move_id
                JOIN product_product pp ON pp.id = aml.product_id
                JOIN product_template pt ON pt.id = pp.product_tmpl_id
                JOIN res_company rc ON rc.id = aml.company_id
                LEFT JOIN uom_uom u ON aml.product_uom_id = u.id
                WHERE am.move_type IN ('out_invoice', 'out_refund')
                AND am.state = 'posted'
                AND aml.product_id IS NOT NULL
                AND aml.display_type = 'product'
                AND am.date BETWEEN %s AND %s
                AND aml.company_id = %s """
        self.env.cr.execute(query, (start_date, end_date, company_id))
        results = self.env.cr.dictfetchall()

        # Eliminar registros previos
        self.search([]).unlink()

        # Crear nuevos registros con el costo calculado
        for record in results:
            record['cost'] = cost_data.get(record['line_id'], 0.0)
            record['gross_profit'] = record['total'] - record['cost']
            if record['total'] != 0:
                record['gross_profit_percentage'] = (record['gross_profit'] / record['total']) * 100
                if record['total'] < 0:
                    record['gross_profit_percentage'] *= -1  # Ajuste para totales negativos
            else:
                record['gross_profit_percentage'] = 0
            self.create(record)

        return True


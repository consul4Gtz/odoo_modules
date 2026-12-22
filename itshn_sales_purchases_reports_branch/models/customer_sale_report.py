from odoo import models, fields, api

class CustomerSaleReport(models.Model):
    _name = 'itshn.customer.sale.report'
    _description = 'Reporte de ventas por cliente'

    # Campos del reporte
    type = fields.Char(string="Tipo")  # 'Cargo' para facturas, 'Crédito' para notas de crédito
    document = fields.Many2one('account.move', string="Document_")
    accounting_date = fields.Date(string="Fecha de Contabilización")
    due_date = fields.Date(string="Fecha de Vencimiento")
    customer = fields.Many2one('res.partner', string="Cliente")
    subtotal = fields.Float(string="Subtotal")
    tax_total = fields.Float(string="Impuesto")
    total = fields.Float(string="Total")
    cost = fields.Float(string="Costo")
    gross_profit = fields.Float(string="Ganancia Bruta")
    gross_profit_percentage = fields.Float(string="Porcentaje de Ganancia")
    payment_state = fields.Selection([
        ('not_paid', 'No Pagado'),
        ('in_payment', 'En Proceso de Pago'),
        ('paid', 'Pagado'),
        ('partial', 'Parcialmente Pagado'),
        ('reversed', 'Revertido'),
        ('blocked', 'Bloqueado'),
        ('invoicing_legacy', 'Aplicación de Facturación Legada')
    ], string="Estado de Pago")
    company_id = fields.Many2one('res.company', string="Compañía")
    currency_id = fields.Many2one('res.currency', string="Moneda")
    currency_local_id = fields.Many2one('res.currency', string="Moneda Local")  
    document_name = fields.Char(
        string="Documento",
        compute="_compute_document_name",
        store=True,
    )
    
    #branch
    branch_id = fields.Many2one(
        'res.branch', string="Rama", related='document.branch_id', store=True, readonly=True
    )

    @api.depends('document')
    def _compute_document_name(self):
        for record in self:
            record.document_name = record.document.name if record.document else ''

    @api.model
    def generate_report_data(self, start_date, end_date, company_id):
        """
        Genera los datos del reporte de ventas por cliente según el rango de fechas y la compañía.
        """
        # Calcular los costos por factura y almacenarlos en un diccionario
        self.env.cr.execute("""
            SELECT
                am.id AS document,
                (SUM((aml.product_cost * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)))) AS total_cost
            FROM account_move_line aml
            JOIN account_move am ON aml.move_id = am.id
            JOIN res_company rc ON rc.id = am.company_id --se usa la compania para obtener la moneda en caso sea distinto a la local se aplica la tasa de cambio a dolar 
            WHERE am.move_type IN ('out_invoice', 'out_refund')
              AND am.state = 'posted'
              AND am.date BETWEEN %s AND %s
              AND am.company_id = %s
              AND aml.product_id IS NOT NULL
            GROUP BY am.id, rc.currency_id
        """, (start_date, end_date, company_id))
        cost_data = {row['document']: row['total_cost'] for row in self.env.cr.dictfetchall()}

        # Obtener los datos del reporte con los costos precalculados
        query = """
            SELECT
                row_number() OVER () AS id,
                CASE
                    WHEN am.move_type = 'out_invoice' THEN 'Cargo'
                    WHEN am.move_type = 'out_refund' THEN 'Crédito'
                END AS type,
                am.id AS document,
                am.date AS accounting_date,
                am.invoice_date_due AS due_date,
                am.partner_id AS customer,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_untaxed / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)  -- solo cuando la moneda local es diferente a la moneda de la factura 
                    ELSE am.amount_untaxed * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                END AS subtotal,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_tax / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END) -- solo cuando la moneda local es diferente a la moneda de la factura 
                    ELSE am.amount_tax * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                END AS tax_total,
                CASE 
                    WHEN am.invoice_currency_rate NOT IN (0, 1) THEN (am.amount_total / NULLIF(am.invoice_currency_rate, 0)) * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)-- solo cuando la moneda local es diferente a la moneda de la factura 
                    ELSE am.amount_total * (CASE WHEN am.move_type = 'out_refund' THEN -1 ELSE 1 END)
                END AS total,
                am.payment_state AS payment_state,
                am.company_id AS company_id,
                am.id AS document,
                am.currency_id AS currency_id,
                am.currency_local_id AS currency_local_id
            FROM account_move am
            WHERE am.move_type IN ('out_invoice', 'out_refund')
              AND am.state = 'posted'
              AND am.date BETWEEN %s AND %s
              AND am.company_id = %s
              ORDER BY am.date DESC
        """
        self.env.cr.execute(query, (start_date, end_date, company_id))
        results = self.env.cr.dictfetchall()

        # Eliminar registros previos
        self.search([]).unlink()

        # Crear nuevos registros con el costo calculado
        for record in results:
            record['cost'] = cost_data.get(record['document'], 0.0)
            record['gross_profit'] = record['subtotal'] - record['cost']
            if record['subtotal'] != 0:
                record['gross_profit_percentage'] = (record['gross_profit'] / record['subtotal']) * 100
                # Si el total es negativo, multiplicar el porcentaje de ganancia bruta por -1
                if record['subtotal'] < 0:
                    record['gross_profit_percentage'] *= -1
            else:
                record['gross_profit_percentage'] = 0
            self.create(record)

        return True
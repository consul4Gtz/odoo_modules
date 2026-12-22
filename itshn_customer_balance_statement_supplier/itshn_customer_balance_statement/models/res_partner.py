from odoo import models, fields, api
import logging, datetime

_logger = logging.getLogger(__name__)

class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Método para obtener las facturas abiertas del cliente
    @api.model
    def get_open_invoices(self, company_id):
        """Obtiene las facturas abiertas del cliente para una compañía específica."""
        open_invoices = self.env['account.move'].search([
            ('partner_id', '=', self.id),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('company_id', '=', company_id)
        ], order="invoice_date_due desc")

        return open_invoices

    # Método para obtener las notas de crédito no pagadas
    @api.model
    def get_unpaid_credit_notes(self, company_id):
        """Obtiene las notas de crédito no pagadas del cliente para una compañía específica."""
        unpaid_credit_notes = self.env['account.move'].search([
            ('partner_id', '=', self.id),
            ('move_type', '=', 'out_refund'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('company_id', '=', company_id)
        ], order="invoice_date_due desc")

        return unpaid_credit_notes

    # Método para obtener los recibos de pago del cliente
    @api.model
    def get_payment_receipts(self, company_id):
        """Obtiene los recibos de pago del cliente para una compañía específica."""
        payment_receipts = self.env['account.payment'].search([
            ('partner_id', '=', self.id),
            ('payment_type', '=', 'inbound'),
            ('state', '=', 'posted'),
            ('is_reconciled', '=', False),
            ('company_id', '=', company_id)
        ], order="date desc")

        for payment in payment_receipts:
            aml_record = self.env['account.move.line'].search([
                ('partner_id', '=', payment.partner_id.id),
                ('move_name', '=', payment.name),
                ('credit', '=', payment.amount),
                ('company_id', '=', company_id)
            ], limit=1)

            if aml_record:
                amount_residual_neg = aml_record.amount_residual * -1
                if amount_residual_neg > 0:
                    payment.amount_residual = amount_residual_neg
            else:
                payment.amount_residual = payment.amount

        return payment_receipts
    
    #metodos para los datos de los proveedores:
    def get_open_bills(self, company_id):
        """Facturas de proveedor abiertas."""
        return self.env['account.move'].search([
            ('partner_id', '=', self.id),
            ('move_type', '=', 'in_invoice'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('company_id', '=', company_id)
        ], order="invoice_date_due desc")

    def get_unpaid_vendor_credit_notes(self, company_id):
        """Notas de crédito de proveedor no pagadas."""
        return self.env['account.move'].search([
            ('partner_id', '=', self.id),
            ('move_type', '=', 'in_refund'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('company_id', '=', company_id)
        ], order="invoice_date_due desc")

    def get_supplier_payments(self, company_id):
        """Pagos realizados a proveedores."""
        payments = self.env['account.payment'].search([
            ('partner_id', '=', self.id),
            ('payment_type', '=', 'outbound'),
            ('state', '=', 'posted'),
            ('is_reconciled', '=', False),
            ('company_id', '=', company_id)
        ], order="date desc")
        # puedes mantener la lógica de calcular residual
        return payments

# Método para imprimir el estado de cuenta de cliente
    def print_customer_balance_statement(self):
        current_company = self.env.company
        #_logger.info('Forcing company ID: BUTTTON %s', current_company.id)

        # Obtener los datos de la compañía actual
        company_name = current_company.name
        company_vat = current_company.vat
        company_street = current_company.street
        company_street2 = current_company.street2
        company_city = current_company.city
        company_state_id = current_company.state_id.name
        company_country_id = current_company.country_id.name
        company_email = current_company.email
        company_phone = current_company.phone
        # company_logo = current_company.logo
        
        #obtener los datos del cliente actual
        partner_name = self.name
        partner_vat = self.vat
        partner_street = self.street
        partner_contact_address_complete = ''
        partner_email = self.email
        partner_phone = self.phone
        currency_id_label = self.currency_id.currency_unit_label
        
#verificar si el campo contact_address_complete existe , en la version conmunity no existe
        if hasattr(self, 'contact_address_complete'):
            partner_contact_address_complete = self.contact_address_complete
        else:
            #en caso no existe se concatenan los cvalores de la direccion para mostrarlo  en el reporte
            address = self.street or ''
            if self.street2:
                address += ', ' + self.street2
            if self.city:
                address += ', ' + self.city
            if self.state_id:
                address += ', ' + self.state_id.name
            if self.country_id:
                address += ', ' + self.country_id.name
            partner_contact_address_complete = address
        
        open_inv=[]
        
        # Obtener facturas, notas de crédito y recibos de pago según la compañía actual
        open_invoices = self.get_open_invoices(current_company.id)
        unpaid_credit_notes = self.get_unpaid_credit_notes(current_company.id)
        payment_receipts_data = self.get_payment_receipts(current_company.id)
        # Preparar el contexto para enviar los datos al reporte
        
        # se formatean los datos de las facturas abiertas, para poder llamarlas en el reporte
        total_inv_amount_total = 0.0
        total_inv_amount_residual = 0.0
        today = datetime.date.today()
        for inv in open_invoices:
            due_date = inv.invoice_date_due
            days_overdue = (today - due_date).days if (today - due_date).days > 0 else 0
            open_inv.append({
                'invoice_date_due': inv.invoice_date_due,
                'invoice_date': inv.invoice_date,
                'name': inv.name,
                'amount_untaxed': inv.amount_untaxed,
                'amount_tax': inv.amount_tax,
                'amount_total': inv.amount_total,
                'amount_residual': inv.amount_residual,
                'days_overdue': days_overdue,
            })
            total_inv_amount_total += inv.amount_total
            total_inv_amount_residual += inv.amount_residual
            
        #se formatearan los datos de  las notas de crédito no pagadas, para poder llamarlas en el reporte
        credit_notes = []
        credit_note_total_amount = 0.0
        credit_note_total_amount_residual = 0.0
        for cn in unpaid_credit_notes:
            due_date = cn.invoice_date_due
            days_overdue = (today - due_date).days if (today - due_date).days > 0 else 0
            credit_notes.append({
                'invoice_date_due': cn.invoice_date_due,
                'invoice_date': cn.invoice_date,
                'name': cn.name,
                'amount_untaxed': cn.amount_untaxed,
                'amount_tax': cn.amount_tax,
                'amount_total': cn.amount_total,
                'amount_residual': cn.amount_residual,
                'days_overdue': days_overdue,
            })
            # Sumar los valores de amount_total y amount_residual
            credit_note_total_amount += cn.amount_total
            credit_note_total_amount_residual += cn.amount_residual
            
        # se formatearan los recibos de pago, para poder llamarlos en el reporte
        payment_receipts = []
        payments_total_amount = 0.0
        payments_total_amount_residual = 0.0
        
        # Formatear los datos de los recibos de pago
        for payment in payment_receipts_data:
            payment_receipts.append({
                'name': payment.name,
                'date': payment.date,
                'amount_untaxed': payment.amount - payment.amount_tax,
                'amount_tax': payment.amount_tax,
                'amount': payment.amount,
                'amount_residual': payment.amount_residual,
            })
            # Sumar los valores de amount y amount_residual
            payments_total_amount += payment.amount
            payments_total_amount_residual += payment.amount_residual
        
        # Calcular el balance final
        final_balance = total_inv_amount_residual - credit_note_total_amount_residual - payments_total_amount_residual

        
            
        data = {
            'company_name': company_name,
            'company_vat': company_vat,
            'company_street': company_street,
            'company_street2': company_street2,
            'company_city': company_city,
            'company_state_id': company_state_id,
            'company_country_id': company_country_id,
            'company_email': company_email,
            'company_phone': company_phone,
            #'company_logo': current_company.logo,
            'name': partner_name,
            'vat': partner_vat,
            'street': partner_street,
            'contact_address_complete': partner_contact_address_complete,
            'email': partner_email,
            'phone': partner_phone,
            'currency_id_label': currency_id_label,
            'open_invoices':   open_inv,
            'total_inv_amount_total': total_inv_amount_total,
            'total_inv_amount_residual': total_inv_amount_residual,
            'credit_notes': credit_notes,
            'credit_note_total_amount': credit_note_total_amount,
            'credit_note_total_amount_residual': credit_note_total_amount_residual,
            'payment_receipts': payment_receipts,
            'payments_total_amount': payments_total_amount,
            'payments_total_amount_residual': payments_total_amount_residual,
            'final_balance': final_balance,
        }

        # Retorna la acción del reporte con los datos preparados
        return self.env.ref('itshn_customer_balance_statement.action_customer_balance_report_template').report_action(self, data=data)
    
# Método para imprimir el estado de cuenta del proveedor 
    def print_supplier_balance_statement(self):
        current_company = self.env.company
        #_logger.info('Forcing company ID: BUTTTON %s', current_company.id)

        # Obtener los datos de la compañía actual
        company_name = current_company.name
        company_vat = current_company.vat
        company_street = current_company.street
        company_street2 = current_company.street2
        company_city = current_company.city
        company_state_id = current_company.state_id.name
        company_country_id = current_company.country_id.name
        company_email = current_company.email
        company_phone = current_company.phone
        # company_logo = current_company.logo
        
        #obtener los datos del cliente actual
        partner_name = self.name
        partner_vat = self.vat
        partner_street = self.street
        partner_contact_address_complete = ''
        partner_email = self.email
        partner_phone = self.phone
        currency_id_label = self.currency_id.currency_unit_label
        
#verificar si el campo contact_address_complete existe , en la version conmunity no existe
        if hasattr(self, 'contact_address_complete'):
            partner_contact_address_complete = self.contact_address_complete
        else:
            #en caso no existe se concatenan los cvalores de la direccion para mostrarlo  en el reporte
            address = self.street or ''
            if self.street2:
                address += ', ' + self.street2
            if self.city:
                address += ', ' + self.city
            if self.state_id:
                address += ', ' + self.state_id.name
            if self.country_id:
                address += ', ' + self.country_id.name
            partner_contact_address_complete = address
        
        open_inv=[]
        
        # Obtener facturas, notas de crédito y recibos de pago según la compañía actual
        open_invoices = self.get_open_bills(current_company.id)
        unpaid_credit_notes = self.get_unpaid_vendor_credit_notes(current_company.id)
        payment_receipts_data = self.get_supplier_payments(current_company.id)
        # Preparar el contexto para enviar los datos al reporte
        
        # se formatean los datos de las facturas abiertas, para poder llamarlas en el reporte
        total_inv_amount_total = 0.0
        total_inv_amount_residual = 0.0
        today = datetime.date.today()
        for inv in open_invoices:
            due_date = inv.invoice_date_due
            days_overdue = (today - due_date).days if (today - due_date).days > 0 else 0
            open_inv.append({
                'invoice_date_due': inv.invoice_date_due,
                'invoice_date': inv.invoice_date,
                'name': inv.name,
                'amount_untaxed': inv.amount_untaxed,
                'amount_tax': inv.amount_tax,
                'amount_total': inv.amount_total,
                'amount_residual': inv.amount_residual,
                'days_overdue': days_overdue,
            })
            total_inv_amount_total += inv.amount_total
            total_inv_amount_residual += inv.amount_residual
            
        #se formatearan los datos de  las notas de crédito no pagadas, para poder llamarlas en el reporte
        credit_notes = []
        credit_note_total_amount = 0.0
        credit_note_total_amount_residual = 0.0
        for cn in unpaid_credit_notes:
            due_date = cn.invoice_date_due
            days_overdue = (today - due_date).days if (today - due_date).days > 0 else 0
            credit_notes.append({
                'invoice_date_due': cn.invoice_date_due,
                'invoice_date': cn.invoice_date,
                'name': cn.name,
                'amount_untaxed': cn.amount_untaxed,
                'amount_tax': cn.amount_tax,
                'amount_total': cn.amount_total,
                'amount_residual': cn.amount_residual,
                'days_overdue': days_overdue,
            })
            # Sumar los valores de amount_total y amount_residual
            credit_note_total_amount += cn.amount_total
            credit_note_total_amount_residual += cn.amount_residual
            
        # se formatearan los recibos de pago, para poder llamarlos en el reporte
        payment_receipts = []
        payments_total_amount = 0.0
        payments_total_amount_residual = 0.0
        
        # Formatear los datos de los recibos de pago
        for payment in payment_receipts_data:
            payment_receipts.append({
                'name': payment.name,
                'date': payment.date,
                'amount_untaxed': payment.amount - payment.amount_tax,
                'amount_tax': payment.amount_tax,
                'amount': payment.amount,
                'amount_residual': payment.amount_residual,
            })
            # Sumar los valores de amount y amount_residual
            payments_total_amount += payment.amount
            payments_total_amount_residual += payment.amount_residual
        
        # Calcular el balance final
        final_balance = total_inv_amount_residual - credit_note_total_amount_residual - payments_total_amount_residual
        
        data = {
            'company_name': company_name,
            'company_vat': company_vat,
            'company_street': company_street,
            'company_street2': company_street2,
            'company_city': company_city,
            'company_state_id': company_state_id,
            'company_country_id': company_country_id,
            'company_email': company_email,
            'company_phone': company_phone,
            #'company_logo': current_company.logo,
            'name': partner_name,
            'vat': partner_vat,
            'street': partner_street,
            'contact_address_complete': partner_contact_address_complete,
            'email': partner_email,
            'phone': partner_phone,
            'currency_id_label': currency_id_label,
            'open_invoices':   open_inv,
            'total_inv_amount_total': total_inv_amount_total,
            'total_inv_amount_residual': total_inv_amount_residual,
            'credit_notes': credit_notes,
            'credit_note_total_amount': credit_note_total_amount,
            'credit_note_total_amount_residual': credit_note_total_amount_residual,
            'payment_receipts': payment_receipts,
            'payments_total_amount': payments_total_amount,
            'payments_total_amount_residual': payments_total_amount_residual,
            'final_balance': final_balance,
        }

        # Retorna la acción del reporte con los datos preparados
        return self.env.ref('itshn_customer_balance_statement.action_supplier_balance_report_template').report_action(self, data=data)
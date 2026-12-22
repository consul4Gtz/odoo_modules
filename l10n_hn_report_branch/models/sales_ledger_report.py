import ast
from babel.dates import format_datetime, format_date
from collections import defaultdict
from datetime import datetime, timedelta
import base64
import json
import random

from odoo import models, api, _, fields, Command, tools
from odoo.exceptions import UserError
from odoo.osv import expression
from odoo.release import version
from odoo.tools.misc import formatLang, format_date as odoo_format_date, get_lang

import logging

_logger = logging.getLogger(__name__)

class SalesLedgerReport(models.AbstractModel):
    _name = 'report.l10n_hn_report.sales_ledger_report_template'
    _description = 'Reporte de Libro de Ventas'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Genera los datos del libro de ventas"""
        company_id = data.get('company_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        branch_id = data.get('branch_id')
        branch_name = data.get('branch_name')

        # Obtener el logo y nombre de la empresa
        company = self.env['res.company'].browse(company_id)
        #company_logo = company.logo
        #company_name = company.name
        if not all([company_id, start_date, end_date]):
            _logger.error("❌ Parámetros inválidos: start_date=%s, end_date=%s, company_id=%s",
                          start_date, end_date, company_id)
            return {}


        # Obtener los datos de la consulta SQL con filtros de fecha y compañía
        # start_date = fields.Datetime.from_string(start_date)
        # end_date = fields.Datetime.from_string(end_date)
        
        # start_date = datetime.combine(start_date, time.min)  # 00:00:00
        # end_date = datetime.combine(end_date, time.max)  # 23:59:59
        
        query = f"""
            select A.id,
                A.id as move_id,
                A.type,
                A.fecha,
                A.factura,
                A.state,
                A.journal_id,
                A.company_id,
                A.currency_id,
                A.rate_invoice,
                A.empresa,
                A.rtn,
                case 
                when A.state != 'cancel'THEN 
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.exento / NULLIF(A.rate_invoice, 0) 
                    ELSE A.exento 
                    END 
                ELSE 0.00 end as exento,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.exonerado / NULLIF(A.rate_invoice, 0) 
                    ELSE A.exonerado  
                    END 
                else 0.00 end as exonerado,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.gravado / NULLIF(A.rate_invoice, 0) 
                    ELSE A.gravado  
                    END  
                else 0.00 end as gravado,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.gravado15  / NULLIF(A.rate_invoice, 0) 
                    ELSE A.gravado15   
                    END   
                else 0.00 end as gravado15,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.gravado18 / NULLIF(A.rate_invoice, 0) 
                    ELSE A.gravado18  
                    END   
                else 0.00 end as gravado18,
                case when A.state != 'cancel' then
                   CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.isv15  / NULLIF(A.rate_invoice, 0) 
                    ELSE A.isv15   
                    END  
                else 0.00 end as impuesto15,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.isv18  / NULLIF(A.rate_invoice, 0) 
                    ELSE A.isv18   
                    END   
                else 0.00 end as impuesto18,
                0 as no_tax_def,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.isvimp  / NULLIF(A.rate_invoice, 0) 
                    ELSE A.isvimp   
                    END  
                else 0.00 end as isvimp,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.exeimp / NULLIF(A.rate_invoice, 0) 
                    ELSE A.exeimp  
                    END  
                else 0.00 end as exeimp,
                case when A.state != 'cancel' then
                    CASE 
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.exexport / NULLIF(A.rate_invoice, 0) 
                    ELSE A.exexport  
                    END   
                else 0.00 end as exexport,
                0 as isvr10,
                0 as impuesto,
                case when A.state != 'cancel' then 
                    CASE
                    WHEN A.rate_invoice NOT IN (0, 1) THEN A.montototal / NULLIF(A.rate_invoice, 0)
                    ELSE A.montototal
                    END 
                else 0.00 end as total
            from
            (select t1.id,
            t1.type ,
            t1.fecha,
            t1.factura,
            t1.state ,
            t1.journal_id,
            t1.company_id,
            t1.currency_id,
            T1.rate_invoice,
            t1.empresa,
            t1.rtn,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            t1.exento *(-1)
            else
            t1.exento end end as exento, 
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            case when t1.moneda_id = 2 then
            (t1.montototal - t1.Gravado15)*(-1)
            else
            (t1.Gravado15ISV - t1.Gravado15)*(-1)
            end
            else
            case when t1.moneda_id = 2 
            then (t1.montototal - t1.Gravado15)
            else
            t1.Gravado15ISV - t1.Gravado15 end end end as isv15,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado18ISV - t1.Gravado18)*(-1)
            else
            t1.Gravado18ISV - t1.Gravado18 end end as isv18,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.isvimportacion)*(-1)
            else
            t1.isvimportacion end end as isvimp,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.exeimportacion)*(-1)
            else 
            case when t1.moneda_id = 2
            then (t1.exeimportacion / t1.moneda)
            else
            t1.exeimportacion end end end as exeimp,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.exexportaciones)*(-1)
            else 
            case when t1.moneda_id = 2
            then (t1.exexportaciones / t1.moneda)
            else
            t1.exexportaciones end end end as exexport,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado15 + t1.Gravado18)*(-1)
            else
            t1.Gravado15 + t1.Gravado18 end end as gravado,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado15)*(-1)
            else
            t1.Gravado15 end end as gravado15,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado18)*(-1)
            else
            t1.Gravado18 end end as gravado18,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.exonerado)*(-1)
            else
            t1.exonerado end end as exonerado,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.montototal)*(-1)
            else 
            t1.montototal end end as montototal
            from (select am.id,
                am.move_type as type,
                am.date as fecha,
                am.invoice_currency_rate as rate_invoice,
                CASE WHEN am.move_type = 'in_invoice'
                        THEN am.ref
                        else am.name end AS factura,
                am.state,
                am.journal_id,
                am.company_id,
                rc.currency_id,
                rp.name AS empresa,
                rp.vat AS rtn,
                (select case when aml.currency_id = 2 then case when am.move_type='out_refund' or am.move_type = 'in_invoice' then sum(aml.debit) else sum(aml.credit) end  else sum(aml.price_subtotal)end as gravado15
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and (at2."name"->>'es_GT' = 'ISV 15%' or at2."name"->>'es_GT' = 'ISC 15%') group by aml.currency_id) as Gravado15 ,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and (at2."name"->>'es_GT' = 'ISV 15%' or at2."name"->>'es_GT' = 'ISC 15%')) as Gravado15ISV,
                    (select sum(aml.price_subtotal)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and (at2."name"->>'es_GT' = 'ISV 18%' or at2."name"->>'es_GT' = 'ISC 18%')) as Gravado18 ,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and (at2."name"->>'es_GT' = 'ISV 18%' or at2."name"->>'es_GT' = 'ISC 18%')) as Gravado18ISV,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and (at2."name"->>'es_GT' = 'EXE' or at2."name"->>'es_GT' = 'EXEC')) as exento,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and (at2."name"->>'es_GT' = 'EXO' or at2."name"->>'es_GT' = 'EXOC')) as exonerado,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2.name->>'es_GT' = 'EXEIMP') as exeimportacion,
                    (select SUM(aml.price_total)
									from account_move_line aml
									left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
									left join account_tax at2 on amlatr.account_tax_id  = at2.id 
									where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2.name->>'es_GT' = 'EXEXPORT'  ) as exexportaciones,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name"->>'es_GT' = 'ISVIMP') as isvimportacion,
                    case when am.currency_id = 2
                    then 
                    case when am.move_type='out_refund' or am.move_type = 'in_invoice' then 
                    (am.amount_total_signed)*(-1)
                    else am.amount_total_signed
                    end
                    else 
                    am.amount_total end as montototal,
                    (select rcr.rate
                    from res_currency_rate rcr 
                    inner join account_move am2 on am2.currency_id = rcr.currency_id
                    where rcr.currency_id = am2.currency_id 
                    and am2."name" = am.name
                    limit 1) as moneda,
                    am.currency_id as moneda_id
            from account_move am
            left join res_partner as rp on am.partner_id = rp.id
            left join res_company as rc on am.company_id = rc.id
            left join account_journal as aj on am.journal_id = aj.id
            where coalesce (am.l10n_latam_document_type_id,0) <> 24 and aj.incluido_en_libros is True 
                AND am.move_type IN ('out_invoice', 'out_refund')
                AND am.date BETWEEN '{start_date}' AND '{end_date}' 
                AND am.company_id = {company_id}
                AND am.branch_id = {branch_id}
                and am.state in ('posted','cancel')) as t1) as A ORDER BY A.factura ASC
        """
        
        try:
            #self.env.cr.execute(query, params)
            self.env.cr.execute(query)
            sales_data = self.env.cr.dictfetchall()
                
        except Exception as e:
            _logger.error("🚨 Error ejecutando la consulta SQL: %s", e)
            return {}

        return {
            'start_date': start_date,
            'end_date': end_date,
            "branch_id": branch_id,
            "branch_name": branch_name,
            'sales_data': sales_data or [],
        }

# -*- coding:utf-8 -*-
from odoo import _, api, models
from odoo.tools import formatLang, format_date
from odoo.exceptions import UserError

class L10nHNSar(models.Model):
    _name = "l10n_hn.sar.libro"
    _inherit = "account.report.custom.handler"
    _description = "Libro de Ventas"

    @api.model
    def _get_options_domain(self, options):
        domain = super(L10nHNSar, self)._get_options_domain(options)

        if options.get('branch') and options.get('branch_ids'):
            domain += [
                ('branch_id','in',options.get('branch_ids') )
            ]

        return domain

    def _dynamic_lines_generator(self, report, options, all_column_groups_expression_totals, warnings=None):
        data_lines = self._get_lines(options, None)
        lines = [(0, line) for line in data_lines]
        return lines
    
    def _get_lines(self, options, line_id=None):
        context = self.env.context
        journal_type = options.get('journal_type', 'sale')
        credit_note = options.get('move_type', 'out_refund')
        date_from = options['date']['date_from']
        date_to = options['date']['date_to']
        empresa = options.get('selected_partner_ids')
        #company_ids = options.get('company_id')
        journal = options.get('name_journal_group')
        journals = options.get('journals')
        new_journals = []
        if journals:
            for line in journals:
                if line['type'] in ('sale', 'purchase'):
                    new_journals.append(line)
            options['journals'] = new_journals
        
        lines = []
        line_id = 0
        sign = 1.0 if credit_note == 'out_refund' else 1.0

        totals = {}.fromkeys(['gravado', 'gravado15', 'gravado18', 'exento', 'exonerado','exexport', 'impuesto15', 'impuesto18',
                              'total'], 0.0)
        domain = [('journal_id.type', '=', journal_type), ('company_id', '=', self.env.company.id)]
        domain += [('fecha', '>=', date_from), ('fecha', '<=', date_to)]
        
        #if company_ids:
        #domain += [('company_id', 'in', company_ids)]
        
        if empresa:
            domain += [('empresa', 'in', empresa)]
        # ➕ FILTRO POR SUCURSAL / BRANCH
        branch_ids = options.get('branch_ids')
        if branch_ids:
            # Odoo suele mandar los ids como strings, por si acaso.
            branch_ids = [int(b) for b in branch_ids]
            domain += [('branch_id', 'in', branch_ids)]
            
        if journal != 'Todos los diarios':
            journal_list = journal.split(',')
            journal_list = [line.strip() for line in journal_list]
            domain += [('journal_id.code', 'in', journal_list)]

        for rec in self.env['account.report.sar'].search_read(domain):
            totals['gravado15'] += rec['gravado15']
            totals['gravado18'] += rec['gravado18']
            totals['exento'] += rec['exento']
            totals['exexport'] += rec['exexport']
            totals['exonerado'] += rec['exonerado']
            totals['impuesto15'] += rec['impuesto15']
            totals['impuesto18'] += rec['impuesto18']
            totals['total'] += rec['total']

            if rec['type'] in ['in_invoice', 'in_refund']:
                caret_type = 'account.invoice.in'
            elif rec['type'] in ['out_invoice', 'out_refund']:
                caret_type = 'account.invoice.out'
            else:
                caret_type = 'account.move'

            # Redondeo de valores
            lines.append({
                'id': '~account.move~' + str(rec['id']),
                'name': rec['fecha'].strftime('%Y-%m-%d') if rec['fecha'] else '',
                'class': 'date',
                'level': 2,
                'model': 'account.move',
                'caret_options': caret_type,
                'columns': [
                    {'name': rec['factura'], 'class': 'texto'},
                    {'name': rec['sucursal'], 'class': 'texto'},
                    {'name': rec['empresa'], 'class': 'texto'},
                    {'name': rec['rtn'], 'class': 'texto'},
                    {'name': formatLang(self.env, sign * rec['gravado15'])},
                    {'name': formatLang(self.env, sign * rec['gravado18'])},
                    {'name': formatLang(self.env, sign * rec['exento'])},
                    {'name': formatLang(self.env, sign * rec['exexport'])},
                    {'name': formatLang(self.env, sign * rec['exonerado'])},
                    {'name': formatLang(self.env, sign * rec['impuesto15'])},
                    {'name': formatLang(self.env, sign * rec['impuesto18'])},
                    {'name': formatLang(self.env, sign * rec['total'])},
                ],
            })
        line_id += 1

        # Redondeo de totales
        totals_rounded = {key: round(value, 2) for key, value in totals.items()}

        # Línea de Totales
        lines.append({
            'id': '~total~' + str(line_id),
            'name': _('Total'),
            'class': 'o_account_reports_domain_total',
            'level': 0,
            'columns': [
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': formatLang(self.env, totals_rounded['gravado15'])},
                {'name': formatLang(self.env, totals_rounded['gravado18'])},
                {'name': formatLang(self.env, totals_rounded['exento'])},
                {'name': formatLang(self.env, totals_rounded['exexport'])},
                {'name': formatLang(self.env, totals_rounded['exonerado'])},
                {'name': formatLang(self.env, totals_rounded['impuesto15'])},
                {'name': formatLang(self.env, totals_rounded['impuesto18'])},
                {'name': formatLang(self.env, totals_rounded['total'])},
            ],
        })

        return lines

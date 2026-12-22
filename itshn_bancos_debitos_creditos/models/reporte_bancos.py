# -*- coding:utf-8 -*-
from odoo.tools.misc import format_date
from odoo.exceptions import UserError
from odoo import _, api, fields, models

class ReportBanco(models.Model):
    _name = "itshn_banco_reporte"
    _inherit = "account.report.custom.handler"
    _description = "Reporte Bancos"

    filter_date = {'mode': 'range', 'date_from': '', 'date_to': '', 'filter': 'this_month'}
    filter_search = True
    filter_tipo = True

    tipo = fields.Selection([
        ('credito', 'Crédito'),
        ('debito', 'Débito'),
    ], string="Tipo")

    def get_options(self, previous_options=None):
        # Extiende las opciones existentes con el filtro 'tipo'
        options = super(ReportBanco, self).get_options(previous_options)
        if 'tipo' not in options:
            options['tipo'] = None  # O establece un valor predeterminado
        # Aquí podrías agregar lógica adicional para definir las opciones disponibles para 'tipo'
        return options

    def _dynamic_lines_generator(self, report, options, all_column_groups_expression_totals):
        data_lines = self._get_lines(options, None)
        lines = [(0, line) for line in data_lines]
        return lines

    def _get_lines(self, options, line_id=None):
        context = self.env.context
        
        date_from = options['date']['date_from']
        date_to = options['date']['date_to']
        lines = []
        line_id = 0
        totals = {}.fromkeys(['monto'], 0.0)

        domain = []
        if date_from:
            domain += [('fecha', '>=', date_from)]
        if date_to:
            domain += [('fecha', '<=', date_to)]
        tipo_filter = options.get('tipo')
        if tipo_filter:
            domain.append(('tipo', '=', tipo_filter))

        for rec in self.env['report_banc_line'].search_read(domain):
            
            totals['monto'] += rec['monto']

            lines.append({
                'id': '~account.move~' + str(line_id),
                'class': 'date',
                'level': 2,
                'model': 'account.move',
                'columns': [
                    {'name': rec['fecha'], 'class': 'date'},
                    {'name': rec['descripcion'], 'class': 'text'},
                    {'name': rec['referencia'], 'class': 'text left-align'},
                    {'name': rec['banco'], 'class': 'text'},
                    {'name': rec['moneda'], 'class': 'text'},
                    {'name': rec['concepto'], 'class': 'text'},
                    {'name': rec['tipo'], 'class': 'text'},  # Asegúrate de que este campo 'tipo' exista en 'report_banc_line'
                    {'name': rec['etiqueta'], 'class': 'text'},
                    {'name': rec['monto']},
                    {'name': rec['etiqueta_analitica'], 'class': 'text'},
                ],
            })
        line_id += 1
        totals_rounded = {key: round(value, 2) for key, value in totals.items()}

        # Línea de Totales
        lines.append({
            'id': 'total',
            'name': _('Total'),
            'class': 'o_account_reports_domain_total',
            'level': 0,
            'columns': [
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': ''},
                {'name': totals_rounded['monto']},
                {'name': ''},
            ],
        })

        return lines

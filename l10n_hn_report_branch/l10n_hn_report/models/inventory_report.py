from odoo import models, api, fields
import logging
from datetime import datetime

_logger = logging.getLogger(__name__)

class InventoryReport(models.AbstractModel):
    _name = 'report.l10n_hn_report.inventory_report_template'
    _description = 'Reporte de Inventario'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Genera los datos del reporte de inventario inicial"""
        company_id = data.get('company_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        # Obtener el logo y nombre de la empresa
        company = self.env['res.company'].browse(company_id)
        company_logo = company.logo
        company_name = company.name

        # 1️⃣ Obtener el inventario inicial antes de la fecha de inicio
        #inventory_initial = self.compute_initial_inventory(company_id, start_date)
        
                # Depuración: Verificar si se están generando los datos correctamente
        #_logger.info("Datos de Inventario Inicial: %s", inventory_initial)
        
        # Obtener todos los productos y calcular el reporte completo
        inventory_data = self.compute_inventory_report(company_id, start_date, end_date)

        # Depuración: Verificar si se están generando los datos correctamente
       #_logger.info("Datos de Inventario Generados: %s", inventory_data)
        #variables totales
        total_products = len(inventory_data)

        total_initial_cost = sum(
            line['total_cost_initial'] for line in inventory_data
        )

        total_entries_cost = sum(
            line['entries_total_value'] for line in inventory_data
        )

        total_exits_cost = sum(
            line['exits_total_value'] for line in inventory_data
        )

        total_final_cost = sum(
            line['final_total_value'] for line in inventory_data
        )

        return {
            'company_logo': company_logo,
            'company_name': company_name,
            'start_date': start_date,
            'end_date': end_date,
            'inventory_data': inventory_data,
            # TOTALES YA CALCULADOS
            'total_products': total_products,
            'total_initial_cost': total_initial_cost,
            'total_entries_cost': total_entries_cost,
            'total_exits_cost': total_exits_cost,
            'total_final_cost': total_final_cost,
        }

    @api.model
    def compute_inventory_report(self, company_id, start_date, end_date):
        """
        Obtiene todos los productos y calcula:
        - Inventario Inicial (antes de start_date)
        - Entradas dentro del rango de fechas
        - Salidas dentro del rango de fechas
        - Saldo final
        """
        start_date = fields.Datetime.from_string(start_date)
        end_date = fields.Datetime.from_string(end_date)

        # 🔹 1️⃣ Obtener **todos** los productos pendiente agregar compañia , inlcuso los archivados
        products = self.env['product.product'].with_context(active_test=False).search([('type', '=', 'consu')])

        # 🔹 2️⃣ Inicializar la estructura de datos
        product_data = {
            p.id: {
                'product_name': (p.default_code or '') + ' ' + (p.name or ''),
                'initial_qty': 0.0,
                'initial_total_value': 0.0,
                'entries_qty': 0.0,
                'entries_total_value': 0.0,
                'exits_qty': 0.0,
                'exits_total_value': 0.0,
                'final_qty': 0.0,
                'final_total_value': 0.0
            } for p in products
        }

        Move = self.env['stock.move'].sudo()

        # dominio comun para movimientos
        base_domain = [
            ('company_id', '=', company_id),
            ('state', '=', 'done'),
        ]

        #inventario inicial
        initial_entries = Move.read_group(
            base_domain + [
                ('date', '<', start_date),
                ('location_dest_id.usage', '=', 'internal'),
                ('location_id.usage', '!=', 'internal'),
            ],
            ['product_uom_qty:sum', 'product_cost_move:sum'],
            ['product_id']
        )

#salidas iniciales
        initial_exits = Move.read_group(
            base_domain + [
                ('date', '<', start_date),
                ('location_id.usage', '=', 'internal'),
                ('location_dest_id.usage', '!=', 'internal'),
            ],
            ['product_uom_qty:sum', 'product_cost_move:sum'],
            ['product_id']
        )

        #mapeo con los productos 
        for line in initial_entries:
            #pid = self.env['product.product'].browse(line['product_id'][0]).product_tmpl_id.id
            pid = line['product_id'][0]
            if pid in product_data:
                product_data[pid]['initial_qty'] += line['product_uom_qty']
                product_data[pid]['initial_total_value'] += line['product_cost_move']

        for line in initial_exits:
            #pid = self.env['product.product'].browse(line['product_id'][0]).product_tmpl_id.id
            pid = line['product_id'][0]
            if pid in product_data:
                product_data[pid]['initial_qty'] -= line['product_uom_qty']
                product_data[pid]['initial_total_value'] -= line['product_cost_move']

        #dentro del periodo
        entries = Move.read_group(
            base_domain + [
                ('date', '>=', start_date),
                ('date', '<=', end_date),
                ('location_dest_id.usage', '=', 'internal'),
                ('location_id.usage', '!=', 'internal'),
            ],
            ['product_uom_qty:sum', 'product_cost_move:sum'],
            ['product_id']
        )

        for line in entries:
            #pid = self.env['product.product'].browse(line['product_id'][0]).product_tmpl_id.id
            pid = line['product_id'][0]
            if pid in product_data:
                product_data[pid]['entries_qty'] = line['product_uom_qty']
                product_data[pid]['entries_total_value'] = line['product_cost_move']

        # salidas del perriodo
        exits = Move.read_group(
            base_domain + [
                ('date', '>=', start_date),
                ('date', '<=', end_date),
                ('location_id.usage', '=', 'internal'),
                ('location_dest_id.usage', '!=', 'internal'),
            ],
            ['product_uom_qty:sum', 'product_cost_move:sum'],
            ['product_id']
        )

        for line in exits:
            #pid = self.env['product.product'].browse(line['product_id'][0]).product_tmpl_id.id
            pid = line['product_id'][0]
            if pid in product_data:
                product_data[pid]['exits_qty'] = line['product_uom_qty']
                product_data[pid]['exits_total_value'] = line['product_cost_move']


        # 🔹 6️⃣ Calcular el Saldo Final
        inventory_data = []

        for values in product_data.values():
            initial_qty = float(values['initial_qty'])
            initial_total_value = float(values['initial_total_value'])
            entries_qty = float(values['entries_qty'])
            entries_total_value = float(values['entries_total_value'])
            exits_qty = float(values['exits_qty'])
            exits_total_value = float(values['exits_total_value'])

            final_qty = initial_qty + entries_qty - exits_qty
            final_total_value = initial_total_value + entries_total_value - exits_total_value
            
            unit_cost_entry = (entries_total_value / entries_qty) if entries_qty else 0.0
            unit_cost_exit = (exits_total_value / exits_qty) if exits_qty else 0.0

            unit_cost_initial = (initial_total_value / initial_qty) if initial_qty else 0.0
            unit_cost_final = (final_total_value / final_qty) if final_qty else 0.0

            inventory_data.append({
                'product_name': values['product_name'],
                'quantity_initial': round(initial_qty, 2),
                'unit_cost_initial': round(unit_cost_initial,2),
                'total_cost_initial': round(initial_total_value, 2),
                'entries_qty': round(entries_qty, 2),
                'unit_cost_entry': round(unit_cost_entry,2),
                'entries_total_value': round(entries_total_value,2),
                'exits_qty': round(exits_qty, 2),
                'unit_cost_exit': round(-unit_cost_exit,2),
                'exits_total_value': round(-exits_total_value,2),
                'final_qty': round(final_qty,2),
                'unit_cost_final': round(unit_cost_final,2),
                'final_total_value': round(final_total_value,2),
            })
        
        return inventory_data
    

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

        return {
            'company_logo': company_logo,
            'company_name': company_name,
            'start_date': start_date,
            'end_date': end_date,
            'inventory_data': inventory_data,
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
        products = self.env['product.template'].with_context(active_test=False).search([('type', '=', 'consu')])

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

        # 🔹 3️⃣ Obtener movimientos antes de la fecha inicial (Inventario Inicial)
        stock_moves_initial = self.env['stock.move'].search([
            ('company_id', '=', company_id),
            ('state', '=', 'done'),
            ('date', '<', fields.Datetime.to_string(start_date)),
        ])

        for move in stock_moves_initial:
            product = move.product_id
            if product.product_tmpl_id.id in product_data:
                location_from_usage = move.location_id.usage
                location_to_usage = move.location_dest_id.usage

                # Ignorar movimientos internos (internal → internal)
                if location_from_usage == 'internal' and location_to_usage == 'internal':
                    continue

                # Si se mueve de 'internal' a 'inventory', es una salida (pérdida o desecho)
                if location_from_usage == 'internal' and location_to_usage == 'inventory':
                    qty = -move.product_uom_qty
                    total_cost = -move.product_cost_move
                else:
                    qty = move.product_uom_qty if location_to_usage == 'internal' else -move.product_uom_qty
                    total_cost = move.product_cost_move if location_to_usage == 'internal' else -move.product_cost_move

                # Actualizar la cantidad y el valor total inicial
                product_data[product.product_tmpl_id.id]['initial_qty'] += qty
                product_data[product.product_tmpl_id.id]['initial_total_value'] += total_cost

        # 🔹 4️⃣ Obtener Entradas dentro del rango de fechas
        stock_moves_entries = self.env['stock.move'].search([
            ('company_id', '=', company_id),
            ('state', '=', 'done'),
            ('date', '>=', fields.Datetime.to_string(start_date)),
            ('date', '<=', fields.Datetime.to_string(end_date)),
            ('location_dest_id.usage', '=', 'internal')  # Solo entradas
        ])

        for move in stock_moves_entries:
            product = move.product_id
            if product.product_tmpl_id.id in product_data:
                location_from_usage = move.location_id.usage
                location_to_usage = move.location_dest_id.usage

                # Ignorar movimientos internos (internal → internal)
                if location_from_usage == 'internal' and location_to_usage == 'internal':
                    continue
                
                qty = move.product_uom_qty
                total_cost = move.product_cost_move

                product_data[product.product_tmpl_id.id]['entries_qty'] += qty
                product_data[product.product_tmpl_id.id]['entries_total_value'] += total_cost

        # 🔹 5️⃣ Obtener Salidas dentro del rango de fechas
        stock_moves_exits = self.env['stock.move'].search([
            ('company_id', '=', company_id),
            ('state', '=', 'done'),
            ('date', '>=', fields.Datetime.to_string(start_date)),
            ('date', '<=', fields.Datetime.to_string(end_date)),
            ('location_id.usage', '=', 'internal'),
            ('location_dest_id.usage', 'in', ['customer', 'supplier', 'inventory'])  # Salidas
        ])

        for move in stock_moves_exits:
            product = move.product_id
            if product.product_tmpl_id.id in product_data:
                qty = move.product_uom_qty
                total_cost = move.product_cost_move

                product_data[product.product_tmpl_id.id]['exits_qty'] += qty
                product_data[product.product_tmpl_id.id]['exits_total_value'] += total_cost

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
                'quantity_initial': initial_qty,
                'unit_cost_initial': unit_cost_initial,
                'total_cost_initial': initial_total_value,
                'entries_qty': entries_qty,
                'unit_cost_entry': unit_cost_entry,
                'entries_total_value': entries_total_value,
                'exits_qty': exits_qty,
                'unit_cost_exit': -unit_cost_exit,
                'exits_total_value': -exits_total_value,
                'final_qty': final_qty,
                'unit_cost_final': unit_cost_final,
                'final_total_value': final_total_value,
            })
        
        return inventory_data
    

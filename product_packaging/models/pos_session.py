# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.osv.expression import AND, OR


class PosSession(models.Model):
    _inherit = 'pos.session'

    def _pos_ui_models_to_load(self):
        result = super()._pos_ui_models_to_load()
        # result.append('product.pricelist.item')
        result += ['product.pricelist.item', 'product.multi.barcode', 'product.template', 'pos.config']
        return result

    def _get_pos_ui_product_pricelist_item(self, params):
        return self.env['product.pricelist.item'].search_read(**params['search_params'])

    def _get_pos_ui_product_multi_barcode(self, params):
        return self.env['product.multi.barcode'].search_read(**params['search_params'])

    def _get_pos_ui_product_template(self, params):
        return self.env['product.template'].search_read(**params['search_params'])

    # def _get_pos_ui_pos_config(self, params):
    #     return self.env['pos.config'].search_read(**params['search_params'])[0]

    # def _get_pos_ui_product_pricelist(self, params):
    #     return self.env['product.pricelist'].search_read(**params['search_params'])

    def _loader_params_product_packaging(self):
        return {
            'search_params': {
                'domain': [],
                'fields': ['name', 'barcode', 'product_id', 'qty', 'product_uom_id'],
            },
        }

    def _loader_params_product_pricelist_item(self):
        return {
            'search_params': {
                'domain': [],
                'fields': ['sale_price', 'product_product_id'],
            },
        }

    def _loader_params_product_pricelist(self):
        return {
            'search_params': {
                'domain': [],
                'fields': ['name'],
            },
        }

    def _loader_params_product_multi_barcode(self):
        return {
            'search_params': {
                'domain': [],
                'fields': ['name', 'product_prod_id', 'product_packaging_id'],
            },
        }

    def _loader_params_product_template(self):
        return {
            'search_params': {
                'domain': [],
                'fields': ['name', 'product_multi_barcode_ids'],
            },
        }

    # def _loader_params_pos_config(self):
    #     params = super(PosSession, self)._loader_params_pos_config()
    #     params['search_params']['fields'].append('pos_pricelist_id')
    #     return params

    # def _loader_params_pos_config(self):
    #     return {
    #         'search_params': {
    #             'domain': [('id', '=', self.config_id.id)],
    #             'fields': ['pos_pricelist_id'],
    #         },
    #     }

    # def _get_pos_ui_pos_config(self, params):
    #     return self.env['pos.config'].search_read(**params['search_params'])[0]

    def _loader_params_product_product(self):
        result = super()._loader_params_product_product()
        # result['search_params']['fields'].append('packaging_ids')
        result['search_params']['fields'] += ['packaging_ids', 'product_multi_barcode_ids', 'barcode_list']
        return result

    def _product_pricelist_item_fields(self):
        fields = super()._product_pricelist_item_fields()
        fields += ['sale_price', 'applied_on']
        return fields

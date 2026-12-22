# -*- coding: utf-8 -*-
{
    'name': "Stock por Ubicación en Ventas",
    'summary': "Stock por Ubicación en Ventas",
    'description': """
    
    Stock por Ubicación en las lineas de Venta.

    """,
    'author': "Javier Salazar Carlos",
    'website': "http://sysneo.pe",
    'category': '',
    'version': '18.0',
    'depends': ['sale_stock', 'account'],
    'data': [
        'views/sale_view.xml',
        'views/account_move_views.xml',
        'views/stock_location_view.xml',
    ],
    'installable': True,
    'assets': {
        'web.assets_backend': [
            'sale_stock_by_warehouse/static/src/**/*',
        ],
    },
    'license': 'OPL-1',
}
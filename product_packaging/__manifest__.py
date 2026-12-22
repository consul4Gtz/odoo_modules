# -*- coding: utf-8 -*-

{
    'name': 'Product packaging',
    'summary': '',
    'description': ''' 
                    ''',
    'author': 'Ricardo Cuadros',
    'website': 'www.sysneo.pe',
    'category': '',
    'version': '',
    'sequence': 14,
    'depends': [
        'stock',
        'purchase',
        'sale',
        'point_of_sale',
        'account'
        ],
    'data': [
        'security/ir.model.access.csv',
        'views/pos_config.xml',
        'views/product_pricelist_item_views.xml',
        'views/product_template_view.xml',
        'views/sale_order_views.xml',
        'views/view_move_form.xml',
        'views/stock_picking_views.xml',
        'views/purchase_order_views.xml',
        'views/pos_order_views.xml',
    ],
    'qweb': [
        'static/src/xml/Popus/*.xml',
    ],
    'assets': {
        'point_of_sale.assets': [
            # '/product_packaging/static/src/js/Popus/ProductPackagingPopup.js',
            # 'product_packaging/static/src/js/**/*',
            # 'product_packaging/static/src/xml/Popus/*.xml',
            # 'product_packaging/static/src/xml/**/*',
            '/product_packaging/static/src/js/models.js',
            '/product_packaging/static/src/js/Popups/ProductPackagingPopup.js',
            # '/product_packaging/static/src/js/screens/ProductScreen/Orderline.js',
            '/product_packaging/static/src/js/screens/ProductScreen/ProductItem.js',
            '/product_packaging/static/src/js/screens/ProductScreen/ProductsWidget.js',
            '/product_packaging/static/src/js/db.js',
            '/product_packaging/static/src/js/screens/ProductScreen/ProductScreen.js',
            'product_packaging/static/src/xml/Popups/ProductPackagingPopup.xml',
            'product_packaging/static/src/xml/screens/ProductScreen/ProductItem.xml',
            'product_packaging/static/src/xml/screens/ProductScreen/Orderline.xml',
            'product_packaging/static/src/xml/screens/ReceiptScreen/OrderReceipt.xml',
        ],
    },
    'installable': True,

}

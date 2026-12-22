{
    'name': 'Custom End Consumer',
    'version': '1.0.0',
    'author': 'IT Solutions',
    'category': 'Accounting',
    'summary': 'Add special fields for end consumers in invoices.',
    'depends': ['account', 'sale'],
    "data": [
        "views/account_move_view.xml",
        "views/res_partner_view.xml",
        "views/sale_order_view.xml",
        "views/stock_picking_views.xml"
    ],
    'installable': True,
    'application': False,
}

# Copyright 2021 Vauxoo
# License LGPL-3 or later (http://www.gnu.org/licenses/lgpl).
{
    'name': 'Stock Remission',
    'summary': 'Stock Remission',
    'version': '19.1',
    'license': 'LGPL-3',
    'category': 'Accounting/Localizations/EDI',
    'author': 'IT Solutions,Vauxoo',
    'website': 'https://www.vauxoo.com',
    'depends': [
        'stock',
        'l10n_hn_edi',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/data.xml',
        'views/remission_view.xml',
    ],
    'demo': [
        'demo/l10n_hn_edi_cai_demo.xml',
    ],
    'installable': True,
}

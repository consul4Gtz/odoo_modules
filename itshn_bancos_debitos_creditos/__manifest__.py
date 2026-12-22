{
    'name': "Notas de debito y credito bancarias",
    'version': '2.0',
    'category': 'Accounting',
    'summary': 'Mantenimiento de conceptos bancarios para notas de debito y credito',
    'author': "IT Solutions",
    'website': "http://www.tuweb.com",
    'depends': ['account', 'analytic','account_reports'],
    'data': [
        'security/ir.model.access.csv',
        #'security/security.xml',
        'views/bancos_conceptos_view.xml',
        #'views/menu_report_banc.xml',
        #'views/assets.xml',
        'data/sequence_data.xml',
        #'reports/bancos_documento_report.xml',
    ],
    'installable': True,
    'license': 'LGPL-3',
    # 'assets': {
    #     'web.assets_backend': [
    #         'itshn_bancos_debitos_creditos/static/src/js/report_banc_style.js',
    #         'itshn_bancos_debitos_creditos/static/src/css/report_style.css',
    #     ],
    #     'web.assets_frontend': [
    #         'itshn_bancos_debitos_creditos/static/src/js/report_banc_style.js',
    #         'itshn_bancos_debitos_creditos/static/src/css/report_style.css',
    #     ],
    # }
 }

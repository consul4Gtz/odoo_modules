# Copyright 2021 Vauxoo
# License LGPL-3 or later (http://www.gnu.org/licenses/lgpl).
{
    'name': 'NH Fiscal Reports',
    'author': 'IT Solutions,Vauxoo',
    'website': 'https://www.vauxoo.com',
    'license': 'LGPL-3',
    'category': 'Accounting/Localizations/EDI',
    'version': '18.0',
    'depends': [
        'account_reports',
        'l10n_hn_edi',
        'branch',
        'branch_accounting_report',
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/report_paper_format.xml",
        "views/menu_sar_libro.xml",
        "views/sar_view.xml",
        "views/account_journals_view.xml",
        "views/purchases_ledger_report_wizard_views.xml",
        "views/sales_ledger_report_wizard_views.xml",
        "views/inventory_report_wizard_views.xml",
        "report/sales_ledger_report_action_template.xml",
        "report/purchases_ledger_report_action_template.xml",
        "report/inventory_report_action_template.xml",
        "views/menuitems.xml",
    ],
    'installable': True,
}

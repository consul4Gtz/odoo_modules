{
    'name': 'Nomina HN',
    'version': '1.0',
    'summary': 'Generacion de calculo de nominas y liquidaciones de empleados',
    'description': 'Generacion de calculo de nominas y liquidaciones de empleados',
    'category': 'Human Resources',
    'author': 'ITSHN',
    'depends': ['base', 'hr', 'itshn_payrollhn_settings'],
    'images': [
        'static/description/icon.png',
        ],
    "data": [
        "data/contract_sequence.xml",
        "data/period_sequence.xml",
        "data/payslip_sequence.xml",
        "security/security.xml",
        "security/ir.model.access.csv",
        #"views/contract_kanban_view.xml",
        "views/itshn_contract_views.xml",
        "views/itshn_payroll_calculation_views.xml",
        "views/itshn_payroll_deduction_views.xml",
        "views/itshn_payroll_income_views.xml",
        "views/itshn_payslip_views.xml",
        "views/payroll_period.xml",
        "views/payroll_structure.xml",
        "views/menus_views.xml"
    ],
    'assets': {
        'web.assets_backend': [
            'itshn_payrollhn/static/src/css/dashboard_views.css',
            'itshn_payrollhn/static/src/js/payroll_dashboard.js',
            'itshn_payrollhn/static/src/xml/dashboard.xml',
        ],
    },
    'license': 'AGPL-3',
    'installable': True,
    'application': True,
}

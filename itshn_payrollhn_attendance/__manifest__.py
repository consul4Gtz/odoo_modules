{
    'name': 'Asistencia HN ',
    'version': '1.0',
    'summary': 'Control de asistencias de empleados',
    'description': 'Control de asistencias de empleados',
    'category': 'Human Resources',
    'author': 'ITSHN',
    'depends': ['base', 'hr', 'itshn_payrollhn_settings'],
    'images': [
        'static/description/icon.png',
        ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/itshn_attendance_views.xml",
        "views/menus_views.xml",
        #"data/contract_sequence.xml"
    ],
    'license': 'AGPL-3',
    'installable': True,
    'application': True,
}

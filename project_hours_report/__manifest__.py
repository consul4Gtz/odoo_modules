{
    'name': 'Project Hours Report',
    'version': '1.0',
    'category': 'Project',
    'summary': 'Adds printable report for task hours in project management',
    'author': 'IT Solutions',
    'depends': ['project'],
    'data': [
        'views/project_task_views.xml',
        'report/task_hours_report_template.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}

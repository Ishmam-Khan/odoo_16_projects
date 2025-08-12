{
    'name': 'Client Visit Module',
    'version': '1.0',
    'summary': 'Track client visits by salespersons',
    'author': 'Ishmam Khan',
    'category': 'Sales',
    'depends': ['base', 'sale', 'contacts', 'crm'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/create_visit_menu.xml',
        'data/sequence.xml',
        'views/client_visit_views.xml',
        'views/client_visit_config_views.xml'
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
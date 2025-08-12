{
    'name': 'Delivery Schedule Module',
    'version': '16.0',
    'summary': 'Manage and schedule deliveries based on sales orders',
    'author': 'Ishmam',
    'category': 'Sales',
    'depends': ['sale_management', 'stock', 'mir_sales', 'sale'],
    'data': [
        'security/ir.model.access.csv',
        'security/groups.xml',
        'security/delivery_schedule_rules.xml',
        'data/delivery_schedule_sequence.xml',
        'data/email_template.xml',
        'data/ir_cron.xml',
        'views/delivery_schedule_views.xml',
        'views/delivery_schedule_search_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3'
}

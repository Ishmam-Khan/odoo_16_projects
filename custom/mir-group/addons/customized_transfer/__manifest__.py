{
    'name': 'Customized Transfer',
    'version': '1.0',
    'author': 'Ishmam',
    'category': 'Inventory',
    'depends': ['stock'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'views/transfer_view.xml',

    ],
    'installable': True,
    'application': True,
}

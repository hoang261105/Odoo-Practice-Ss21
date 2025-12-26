# -*- coding: utf-8 -*-
{
    'name': "hotel_manager",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base'],

    # always loaded
    'data': [
        'security/hotel_groups.xml',
        'security/record_rules.xml',
        'security/ir.model.access.csv',
        'views/booking_views.xml',
        'views/customer_views.xml',
        'views/room_views.xml',
        'views/menu.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'application': True,
    'installable': True,
    'license': "LGPL-3"
}


{
    'name': 'Field Trigger Tree',
    'version': '1.0',
    'summary': """ Send field trigger tree information to a FastAPI endpoint.""",
    'author': 'Reinaldo J. Menendez',
    'website': 'https://github.com/rejamen',
    'depends': ['base'],
    'data': [
        "data/ir_config_parameter.xml",
        "views/ir_model_fields.xml",
    ],
    'application': True,
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}

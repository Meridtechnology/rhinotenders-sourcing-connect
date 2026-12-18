{
    "name": "RhinoTenders Sourcing Connect",
    "version": "16.0.1.0.0",
    "category": "Purchases",
    "summary": "Official Odoo 16/17/18 connector for RhinoTenders Sourcing Connect ERP",
    "author": "SARL Merid Technology (RhinoTenders)",
    "website": "https://sourcing.rhinotenders.com/integration",
    "depends": ["purchase"],
    "images": ["static/description/banner.png"],
    "data": [
        "security/ir.model.access.csv",
        "views/rhino_connect_views.xml",
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}

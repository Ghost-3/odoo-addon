{
    "name": "test_addon",
    "summary": """test addon""",
    "author": "Ghost",
    "website": "https://www.example.com",
    "category": "Sales",
    "version": "18.0.1.0.0",
    "depends": ["sale", "hr"],
    "data": [
        "views/sale_order_view.xml",
        "views/report_sale_order.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}

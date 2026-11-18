# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryAsset(models.Model):
    _name = 'library.asset'
    _description = 'Library Asset & Equipment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'asset_type asc, name asc'

    name = fields.Char(string='Asset Name', required=True, tracking=True)
    asset_code = fields.Char(string='Asset Tag / Code', copy=False, default=lambda self: 'AST-NEW', tracking=True)
    
    asset_type = fields.Selection([
        ('computer', 'Computers & Terminals'),
        ('network', 'Internet Package & Networking'),
        ('printer_scanner', 'Printers & Photocopiers'),
        ('barcode_rfid', 'Barcode Scanners & RFID'),
        ('av_equipment', 'Audio-Visual & Multimedia'),
        ('furniture', 'Furniture & Shelving'),
        ('electrical', 'Electrical & Infrastructure'),
        ('other', 'Other Asset'),
    ], string='Asset Type', default='computer', required=True, tracking=True)

    status = fields.Selection([
        ('operational', 'Operational / Active'),
        ('maintenance', 'Under Maintenance'),
        ('in_storage', 'In Storage / Spare'),
        ('retired', 'Decommissioned / Disposed'),
    ], string='Status', default='operational', required=True, tracking=True)

    brand = fields.Char(string='Brand / Manufacturer', tracking=True)
    model_name = fields.Char(string='Model / Package Name', tracking=True)
    serial_number = fields.Char(string='Serial Number / Account No', tracking=True)
    location = fields.Char(string='Location / Room', default='Main Reading Hall', tracking=True)
    department_id = fields.Many2one('library.department', string='Section / Department', tracking=True)
    custodian_id = fields.Many2one('res.users', string='Custodian / Assigned To', default=lambda self: self.env.user, tracking=True)

    # Financial & Purchase
    purchase_date = fields.Date(string='Purchase / Subscription Date', default=fields.Date.context_today)
    warranty_date = fields.Date(string='Warranty / Renewal Date')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.ref('base.LKR', raise_if_not_found=False) or self.env.company.currency_id)
    cost_price = fields.Monetary(string='Asset Cost (Rs.)', currency_field='currency_id')
    monthly_fee = fields.Monetary(string='Monthly Fee (Rs.)', currency_field='currency_id', help='Monthly package or rental fee if applicable')

    # Network / Internet Package Specifics
    service_provider = fields.Char(string='Service Provider', help='e.g. SLT Mobitel, Dialog Axiata, Starlink')
    network_speed = fields.Char(string='Package Bandwidth / Speed', help='e.g. 100 Mbps Unlimited, 60 GB Monthly 4G')
    ip_address = fields.Char(string='IP Address / Gateway')
    mac_address = fields.Char(string='MAC Address')

    # Technical Specifications (e.g. RAM, Storage, CPU)
    specifications = fields.Text(string='Technical Specifications', help='e.g. Intel Core i5, 16GB RAM, 512GB SSD, Windows 11')
    image = fields.Image(string='Asset Photo', max_width=1024, max_height=1024)
    notes = fields.Html(string='Maintenance Log & Remarks')
    color = fields.Integer(string='Color Index')
    active = fields.Boolean(string='Active', default=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('asset_code') or vals.get('asset_code') == 'AST-NEW':
                seq = self.env['ir.sequence'].next_by_code('library.asset') or 'AST-'
                vals['asset_code'] = seq
        return super().create(vals_list)

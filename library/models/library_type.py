# -*- coding: utf-8 -*-
from odoo import models, fields, api
import re

class LibraryType(models.Model):
    _name = 'library.type'
    _description = 'Library Type / Branch'
    _order = 'sequence asc, name asc'

    name = fields.Char(string='Library Name', required=True, index=True)
    code = fields.Char(string='Code', index=True)
    sequence = fields.Integer(string='Sequence', default=10)
    institution_type = fields.Selection([
        ('school', 'School'),
        ('university', 'University / Higher Ed'),
        ('public', 'Public Library'),
        ('all', 'All Institutions'),
    ], string='Institution Type', default='school')
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    book_ids = fields.One2many('library.book', 'library_type_id', string='Books')
    book_count = fields.Integer(string='Book Count', compute='_compute_book_count')

    @api.depends('book_ids')
    def _compute_book_count(self):
        for rec in self:
            rec.book_count = len(rec.book_ids)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code') and vals.get('name'):
                slug = re.sub(r'[^a-zA-Z0-9]+', '_', vals['name']).strip('_').lower()
                vals['code'] = slug
        return super().create(vals_list)


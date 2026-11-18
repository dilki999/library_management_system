# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryPublisher(models.Model):
    _name = 'library.publisher'
    _description = 'Book Publisher'
    _order = 'name asc'

    name = fields.Char(string='Publisher Name', required=True, index=True)
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')
    website = fields.Char(string='Website')
    address = fields.Text(string='Address')
    book_ids = fields.One2many('library.book', 'publisher_id', string='Published Books')
    book_count = fields.Integer(string='Book Count', compute='_compute_book_count')

    @api.depends('book_ids')
    def _compute_book_count(self):
        for rec in self:
            rec.book_count = len(rec.book_ids)

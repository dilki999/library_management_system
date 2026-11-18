# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryLanguage(models.Model):
    _name = 'library.language'
    _description = 'Book Language'
    _order = 'sequence asc, name asc'

    name = fields.Char(string='Language', required=True, index=True)
    code = fields.Char(string='Language Code', index=True)
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)
    book_ids = fields.One2many('library.book', 'language_id', string='Books')
    book_count = fields.Integer(string='Book Count', compute='_compute_book_count')

    @api.depends('book_ids')
    def _compute_book_count(self):
        for rec in self:
            rec.book_count = len(rec.book_ids)

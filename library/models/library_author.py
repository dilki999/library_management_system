# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryAuthor(models.Model):
    _name = 'library.author'
    _description = 'Book Author'
    _order = 'name asc'

    name = fields.Char(string='Author Name', required=True, index=True)
    biography = fields.Text(string='Biography')
    born_date = fields.Date(string='Date of Birth')
    death_date = fields.Date(string='Date of Death')
    image = fields.Image(string='Author Photo', max_width=1024, max_height=1024)
    book_ids = fields.Many2many(
        'library.book',
        'library_book_author_rel',
        'author_id',
        'book_id',
        string='Books'
    )
    book_count = fields.Integer(string='Book Count', compute='_compute_book_count')

    @api.depends('book_ids')
    def _compute_book_count(self):
        for rec in self:
            rec.book_count = len(rec.book_ids)

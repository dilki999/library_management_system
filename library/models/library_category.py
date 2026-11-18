# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryCategory(models.Model):
    _name = 'library.category'
    _description = 'Book Category'
    _order = 'name asc'

    name = fields.Char(string='Category Name', required=True)
    code = fields.Char(string='Category Code')
    shelf_number = fields.Char(string='Shelf Number', copy=False, help='Unique shelf or rack number allocated for this category in the library (e.g. Shelf 1, Shelf 2, Rack A-1).')
    collection_type = fields.Selection([
        ('all', 'All Sections'),
        ('physical', 'Library (Physical)'),
        ('electronic', 'E-Library (Digital)'),
    ], string='Library Section', default='all')
    description = fields.Text(string='Description')

    @api.constrains('shelf_number')
    def _check_unique_shelf_number(self):
        for record in self:
            if record.shelf_number:
                val = str(record.shelf_number).strip().lower()
                duplicate = self.search([('id', '!=', record.id)])
                for other in duplicate:
                    if other.shelf_number and str(other.shelf_number).strip().lower() == val:
                        raise models.ValidationError(
                            f"Shelf Number '{record.shelf_number}' is already assigned to category '{other.name}'. "
                            f"Each book category must have a unique Shelf Number!"
                        )
    book_ids = fields.One2many('library.book', 'category_id', string='Books')
    ambition_ids = fields.Many2many(
        'library.ambition',
        'library_ambition_category_rel',
        'category_id',
        'ambition_id',
        string='Career Ambitions',
    )
    interest_ids = fields.Many2many(
        'library.interest',
        'library_interest_category_rel',
        'category_id',
        'interest_id',
        string='Interests & Hobbies',
    )
    
    book_count = fields.Integer(string='Book Titles', compute='_compute_category_stats')
    total_copies_count = fields.Integer(string='Total Copies', compute='_compute_category_stats')
    available_copies_count = fields.Integer(string='Available Copies', compute='_compute_category_stats')
    active_loans_count = fields.Integer(string='Active Loans', compute='_compute_category_stats')

    @api.depends('book_ids', 'book_ids.total_qty', 'book_ids.available_qty', 'book_ids.issued_qty')
    def _compute_category_stats(self):
        for record in self:
            record.book_count = len(record.book_ids)
            record.total_copies_count = int(sum(record.book_ids.mapped('total_qty') or [0]))
            record.available_copies_count = int(sum(record.book_ids.mapped('available_qty') or [0]))
            record.active_loans_count = int(sum(record.book_ids.mapped('issued_qty') or [0]))

    def action_view_category_books(self):
        self.ensure_one()
        return {
            'name': f"Books in {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'kanban,list,form',
            'domain': [('category_id', '=', self.id)],
            'context': {'default_category_id': self.id},
        }

    def action_view_category_active_loans(self):
        self.ensure_one()
        return {
            'name': f"Active Loans in {self.name}",
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrow',
            'view_mode': 'list,kanban,form',
            'domain': [('book_category_id', '=', self.id), ('state', 'in', ['issued', 'expired'])],
            'context': {'default_book_category_id': self.id},
        }

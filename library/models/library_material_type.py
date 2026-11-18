# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryMaterialType(models.Model):
    _name = 'library.material.type'
    _description = 'Library Material Type'
    _order = 'sequence asc, name asc'

    name = fields.Char(string='Material Type', required=True, index=True)
    code = fields.Char(string='Code', index=True)
    sequence = fields.Integer(string='Sequence', default=10)
    collection_type = fields.Selection([
        ('both', 'All Sections'),
        ('physical', 'Library (Physical)'),
        ('electronic', 'E-Library (Digital)'),
    ], string='Library Section', default='both', help='Scope of this material type (Physical, Digital, or Both).')
    is_teacher_material = fields.Boolean(
        string='Teacher Material',
        default=False,
        help='Indicates whether this material type is primarily intended for teachers and educators.'
    )
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    book_ids = fields.One2many('library.book', 'material_type_id', string='Books')
    book_count = fields.Integer(string='Book Count', compute='_compute_book_count')

    @api.depends('book_ids')
    def _compute_book_count(self):
        for rec in self:
            rec.book_count = len(rec.book_ids)

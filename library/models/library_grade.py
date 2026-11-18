# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryGrade(models.Model):
    _name = 'library.grade'
    _description = 'School Grade'
    _order = 'sequence, name'

    name = fields.Char(string='Grade', required=True)
    code = fields.Char(string='Code')
    sequence = fields.Integer(string='Sequence', default=10)
    section_id = fields.Many2one(
        'library.department',
        string='School Section',
        domain="[('institution_type', '=', 'school')]",
        ondelete='cascade',
    )
    library_unit = fields.Selection(
        related='section_id.library_unit',
        string='Library Unit',
        store=True,
    )
    active = fields.Boolean(string='Active', default=True)

    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'Grade name must be unique!'),
    ]

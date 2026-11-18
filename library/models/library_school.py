# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibrarySchool(models.Model):
    _name = 'library.school'
    _description = 'Institution / Organization / Branch'
    _order = 'name asc'

    name = fields.Char(string='Institution Name', required=True)
    code = fields.Char(string='Code')
    institution_type = fields.Selection([
        ('school', 'Government / Public School'),
        ('private_school', 'Private / International School'),
        ('university', 'University / Campus / College'),
        ('public_library', 'Public / National Library Branch'),
        ('institute', 'Higher Education / Training Institute'),
        ('other', 'Other Organization')
    ], string='Category / Type', default='private_school', required=True, index=True)
    address = fields.Text(string='Address')
    phone = fields.Char(string='Contact Phone')
    email = fields.Char(string='Contact Email')
    principal_name = fields.Char(string='Head of Institution / Principal / Director')
    image = fields.Image(string='Logo / Crest', max_width=1024, max_height=1024)
    active = fields.Boolean(string='Active', default=True)

    member_ids = fields.One2many('library.member', 'school_id', string='Enrolled Members / Students')
    member_count = fields.Integer(string='Members Count', compute='_compute_member_count', store=True)

    degree_program_ids = fields.One2many('library.degree.program', 'university_id', string='Degree Programs')
    allowed_degree_program_ids = fields.Many2many('library.degree.program', 'library_school_allowed_degree_rel', 'school_id', 'degree_id', string='Active Degree Programs')
    degree_program_count = fields.Integer(string='Degree Programs Count', compute='_compute_degree_program_count', store=True)

    @api.depends('member_ids')
    def _compute_member_count(self):
        for record in self:
            record.member_count = len(record.member_ids)

    @api.depends('degree_program_ids')
    def _compute_degree_program_count(self):
        for record in self:
            record.degree_program_count = len(record.degree_program_ids)

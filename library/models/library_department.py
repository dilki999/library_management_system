# -*- coding: utf-8 -*-
from odoo import models, fields, api

class LibraryDepartment(models.Model):
    _name = 'library.department'
    _description = 'Library Department or Section'
    _order = 'institution_type asc, name asc'

    INSTITUTION_TYPE_SELECTION = [
        ('school', 'School Section'),
        ('university', 'University Faculty'),
        ('public', 'Public Library Division'),
    ]

    name = fields.Char(string='Name', required=True)
    code = fields.Char(string='Code')
    institution_type = fields.Selection(
        INSTITUTION_TYPE_SELECTION,
        string='Institution Type',
        default='university',
        required=True,
    )
    library_unit_access = fields.Selection([
        ('junior_only', 'Junior Library Only'),
        ('both', 'Both Junior & Senior Library'),
    ], string='Library Access Tier', default='both', help='Specifies if students in this section can only borrow from Junior Library or both Junior & Senior Library.')
    library_unit = fields.Selection([
        ('junior', 'Junior Library'),
        ('senior', 'Senior Library'),
    ], string='Library Unit', compute='_compute_library_unit', store=True, readonly=False)

    @api.depends('library_unit_access', 'institution_type', 'name', 'code')
    def _compute_library_unit(self):
        for record in self:
            if record.institution_type == 'school':
                code_up = (record.code or '').strip().upper()
                name_low = (record.name or '').strip().lower()
                if record.library_unit_access == 'junior_only' or code_up in ['PRE_GRADE', 'LOWER_PRIMARY', 'UPPER_PRIMARY', 'EYFS', 'LPRIM', 'UPRIM'] or any(k in name_low for k in ['early', 'primary', 'junior', 'eyfs', 'kindergarten', 'nursery', 'playgroup', 'pre_grade']):
                    record.library_unit = 'junior'
                else:
                    record.library_unit = 'senior'
            else:
                record.library_unit = False
    head_person = fields.Char(string='Head of Section or Department')
    contact_email = fields.Char(string='Contact Email')
    contact_phone = fields.Char(string='Contact Phone')
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)

    member_ids = fields.One2many('library.member', 'department_id', string='Members')
    member_count = fields.Integer(string='Members Count', compute='_compute_member_count', store=True)

    @api.depends('member_ids')
    def _compute_member_count(self):
        for record in self:
            record.member_count = len(record.member_ids)

# -*- coding: utf-8 -*-
import logging
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _

_logger = logging.getLogger(__name__)


class LibraryMember(models.Model):
    _inherit = 'library.member'

    @api.model
    def _auto_sync_school_members(self):
        """On-demand auto-sync for any unlinked students or staff records."""
        # 1. Sync unlinked students
        if 'ilma.student' in self.env:
            students = self.env['ilma.student'].sudo().search([])
            for student in students:
                existing = self.sudo().search([('ilma_student_id', '=', student.id)], limit=1)
                if not existing:
                    try:
                        student._sync_to_library_member()
                    except Exception as e:
                        _logger.warning("Auto-sync student %s error: %s", student.id, e)

        # 2. Sync unlinked employees
        if 'hr.employee' in self.env:
            employees = self.env['hr.employee'].sudo().search([])
            for emp in employees:
                existing = self.sudo().search([('employee_id', '=', emp.id)], limit=1)
                if not existing:
                    try:
                        emp._sync_to_library_member()
                    except Exception as e:
                        _logger.warning("Auto-sync employee %s error: %s", emp.id, e)

    @api.model
    def action_force_sync_all_school_members(self):
        """Force a full sync of all school students and staff into library members."""
        student_count = 0
        emp_count = 0

        if 'ilma.student' in self.env:
            students = self.env['ilma.student'].sudo().search([])
            for student in students:
                try:
                    student._sync_to_library_member()
                    student_count += 1
                except Exception as e:
                    _logger.warning("Force sync student %s error: %s", student.id, e)

        if 'hr.employee' in self.env:
            employees = self.env['hr.employee'].sudo().search([])
            for emp in employees:
                try:
                    emp._sync_to_library_member()
                    emp_count += 1
                except Exception as e:
                    _logger.warning("Force sync employee %s error: %s", emp.id, e)

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('School Synchronization Complete'),
                'message': _('Successfully synchronized %s students and %s staff/teachers into Library Members.') % (student_count, emp_count),
                'type': 'success',
                'sticky': False,
            }
        }


class IlmaStudent(models.Model):
    _inherit = 'ilma.student'

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not self.env.context.get('skip_library_sync'):
            for student in records:
                try:
                    student._sync_to_library_member()
                except Exception as e:
                    _logger.warning("Error syncing student %s to library: %s", student.id, e)
        return records

    def write(self, vals):
        res = super().write(vals)
        if not self.env.context.get('skip_library_sync'):
            relevant_fields = {
                'student_full_name', 'name', 'student_number', 'grade_id',
                'class_id', 'active', 'image_1920', 'address', 'comm_email',
                'parent_email', 'comm_mobile', 'parent_phone', 'admission_date'
            }
            if not vals or any(f in vals for f in relevant_fields):
                for student in self:
                    try:
                        student._sync_to_library_member()
                    except Exception as e:
                        _logger.warning("Error syncing student %s to library: %s", student.id, e)
        return res

    def _sync_to_library_member(self):
        self.ensure_one()
        Member = self.env['library.member'].sudo().with_context(skip_library_sync=True)
        School = self.env['library.school'].sudo()
        Grade = self.env['library.grade'].sudo()
        Dept = self.env['library.department'].sudo()

        school = School.search([('code', '=', 'ILMA')], limit=1)
        if not school:
            school = School.search([('name', 'ilike', 'ILMA')], limit=1)
        if not school:
            school = School.search([], limit=1)

        std_number = (self.student_number or '').strip()
        if not std_number or std_number == '/':
            std_number = f"STU-{self.id:04d}"

        student_name = self.student_full_name or self.name or f"Student {std_number}"

        # 1. Find existing member
        member = Member.search([('ilma_student_id', '=', self.id)], limit=1)
        if not member and std_number:
            member = Member.search([
                ('student_id_number', '=', std_number),
                ('member_category', '=', 'student'),
            ], limit=1)
        if not member and student_name:
            member = Member.search([
                ('name', '=ilike', student_name),
                ('member_category', '=', 'student'),
            ], limit=1)

        # 2. Resolve Grade, Department, Tier
        lib_grade = False
        lib_dept = False
        target_grade_sel = False
        tier = 'junior'

        grade_name = (self.grade_id.name or '').strip() if self.grade_id else ''
        if grade_name:
            lib_grade = Grade.search([('name', '=ilike', grade_name)], limit=1)
            if not lib_grade:
                alt_name = grade_name.replace('Year', 'Grade') if 'Year' in grade_name else grade_name.replace('Grade', 'Year')
                lib_grade = Grade.search([('name', '=ilike', alt_name)], limit=1)
            if not lib_grade:
                digits = ''.join(c for c in grade_name if c.isdigit())
                if digits:
                    lib_grade = Grade.search(['|', ('code', '=', f"Y{digits}"), ('code', '=', f"G{digits}")], limit=1)

        if lib_grade:
            lib_dept = lib_grade.section_id
            if lib_grade.library_unit:
                tier = lib_grade.library_unit
            elif lib_dept and lib_dept.library_unit:
                tier = lib_dept.library_unit

        # Try matching section directly if dept not resolved
        if not lib_dept and hasattr(self, 'section_id') and self.section_id and self.section_id.name:
            lib_dept = Dept.search([('name', 'ilike', self.section_id.name), ('institution_type', '=', 'school')], limit=1)
            if lib_dept and lib_dept.library_unit:
                tier = lib_dept.library_unit

        # Fallback tier resolution
        gn_lower = grade_name.lower()
        if any(k in gn_lower for k in ['nursery', 'pre-grade', 'playgroup', 'kindergarten', 'eyfs', 'year 1', 'year 2', 'year 3', 'year 4', 'year 5', 'grade 1', 'grade 2', 'grade 3', 'grade 4', 'grade 5']):
            tier = 'junior'
        elif any(k in gn_lower for k in ['year 6', 'year 7', 'year 8', 'year 9', 'year 10', 'year 11', 'year 12', 'year 13', 'grade 6', 'grade 7', 'grade 8', 'grade 9', 'grade 10', 'grade 11', 'grade 12', 'grade 13', 'middle', 'secondary', 'senior']):
            tier = 'senior'

        # Grade selection field in library.member
        allowed_grades = dict(Member._fields['grade'].selection)
        if grade_name in allowed_grades:
            target_grade_sel = grade_name
        elif lib_grade and lib_grade.name in allowed_grades:
            target_grade_sel = lib_grade.name
        else:
            target_grade_sel = 'Grade 1' if tier == 'junior' else 'Grade 10'

        # Determine section (A, B, C, D) from class_id
        sec = 'A'
        if hasattr(self, 'class_id') and self.class_id and self.class_id.name:
            cls_name = self.class_id.name.upper()
            for char in ['A', 'B', 'C', 'D']:
                if char in cls_name:
                    sec = char
                    break

        join_d = self.admission_date or (self.create_date.date() if self.create_date else fields.Date.context_today(self))
        exp_d = join_d + relativedelta(years=3)

        email = getattr(self, 'comm_email', False) or getattr(self, 'parent_email', False) or False
        phone = getattr(self, 'comm_mobile', False) or getattr(self, 'parent_phone', False) or False

        vals = {
            'ilma_student_id': self.id,
            'name': student_name,
            'student_id_number': std_number,
            'member_number': std_number,
            'member_category': 'student',
            'institution_type': 'school',
            'school_id': school.id if school else False,
            'school_name': "ILMA International Girls' School",
            'grade_id': lib_grade.id if lib_grade else False,
            'grade': target_grade_sel,
            'department_id': lib_dept.id if lib_dept else False,
            'class_section': sec,
            'library_tier': tier,
            'state': 'active' if self.active else 'draft',
            'max_borrow_limit': 3,
            'email': email,
            'phone': phone,
            'address': self.address or False,
        }
        if self.image_1920:
            vals['avatar_image'] = self.image_1920

        if member:
            member.write(vals)
            _logger.info("Updated library.member for student: %s (%s)", student_name, std_number)
        else:
            vals['joined_date'] = join_d
            vals['expiry_date'] = exp_d
            Member.create(vals)
            _logger.info("Created library.member for student: %s (%s)", student_name, std_number)


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not self.env.context.get('skip_library_sync'):
            for emp in records:
                try:
                    emp._sync_to_library_member()
                except Exception as e:
                    _logger.warning("Error syncing employee %s to library: %s", emp.id, e)
        return records

    def write(self, vals):
        res = super().write(vals)
        if not self.env.context.get('skip_library_sync'):
            relevant_fields = {
                'name', 'x_staff_number', 'x_title', 'x_staff_type',
                'work_email', 'work_phone', 'mobile_phone', 'image_1920',
                'active', 'x_section_id', 'x_subject_ids', 'job_title', 'job_id'
            }
            if not vals or any(f in vals for f in relevant_fields):
                for emp in self:
                    try:
                        emp._sync_to_library_member()
                    except Exception as e:
                        _logger.warning("Error syncing employee %s to library: %s", emp.id, e)
        return res

    def _sync_to_library_member(self):
        self.ensure_one()
        Member = self.env['library.member'].sudo().with_context(skip_library_sync=True)
        StaffCode = self.env['library.staff.code'].sudo()
        School = self.env['library.school'].sudo()
        Dept = self.env['library.department'].sudo()

        school = School.search([('code', '=', 'ILMA')], limit=1)
        if not school:
            school = School.search([('name', 'ilike', 'ILMA')], limit=1)
        if not school:
            school = School.search([], limit=1)

        staff_num = (getattr(self, 'x_staff_number', None) or '').strip()
        if not staff_num or staff_num in ('/', 'New'):
            staff_num = f"EMP-{self.id:04d}"

        tid = staff_num
        full_name = self.name or f"Staff #{self.id}"

        # 1. Find existing member
        member = Member.search([('employee_id', '=', self.id)], limit=1)
        if not member and staff_num:
            member = Member.search([
                ('employee_code', '=', staff_num),
                ('member_category', 'in', ['teacher', 'staff']),
            ], limit=1)
        if not member and full_name:
            member = Member.search([
                ('name', '=ilike', full_name),
                ('member_category', 'in', ['teacher', 'staff']),
            ], limit=1)

        # 2. Staff code in library.staff.code
        code_rec = StaffCode.search([('name', '=', staff_num)], limit=1)
        if not code_rec and staff_num:
            code_rec = StaffCode.create({
                'name': staff_num,
                'description': full_name,
            })

        # 3. Category & Role
        staff_type = getattr(self, 'x_staff_type', 'academic')
        category = 'teacher' if staff_type in ('academic', False) else 'staff'

        # 4. Department
        lib_dept = False
        sec = getattr(self, 'x_section_id', False)
        if sec and sec.name:
            lib_dept = Dept.search([('name', 'ilike', sec.name), ('institution_type', '=', 'school')], limit=1)
        if not lib_dept:
            lib_dept = Dept.search([('code', '=', 'USEC')], limit=1)

        # 5. Educator Title & Teaching Subject
        title_val = getattr(self, 'x_title', False)
        if title_val and title_val not in dict(Member._fields['educator_title'].selection):
            title_val = False

        subject_val = False
        if hasattr(self, 'x_subject_ids') and self.x_subject_ids:
            first_subj = self.x_subject_ids[0].name.lower()
            allowed_subjs = dict(Member._fields['teaching_subject'].selection)
            for k in allowed_subjs:
                if k in first_subj or first_subj in k:
                    subject_val = k
                    break

        join_d = getattr(self, 'x_joined_date', False) or (self.create_date.date() if self.create_date else fields.Date.context_today(self))
        exp_d = fields.Date.context_today(self) + relativedelta(years=2)

        vals = {
            'employee_id': self.id,
            'name': full_name,
            'member_category': category,
            'institution_type': 'school',
            'school_id': school.id if school else False,
            'school_name': "ILMA International Girls' School",
            'department_id': lib_dept.id if lib_dept else False,
            'employee_code': staff_num,
            'staff_code_id': code_rec.id if code_rec else False,
            'student_id_number': tid,
            'member_number': tid,
            'state': 'active' if self.active else 'draft',
            'max_borrow_limit': 10,
            'email': self.work_email or False,
            'phone': self.work_phone or self.mobile_phone or getattr(self, 'x_land_line', False) or False,
        }
        if title_val:
            vals['educator_title'] = title_val
        if subject_val:
            vals['teaching_subject'] = subject_val
        if self.image_1920:
            vals['avatar_image'] = self.image_1920

        if member:
            member.write(vals)
            _logger.info("Updated library.member for employee: %s (%s)", full_name, staff_num)
        else:
            vals['joined_date'] = join_d
            vals['expiry_date'] = exp_d
            Member.create(vals)
            _logger.info("Created library.member for employee: %s (%s)", full_name, staff_num)

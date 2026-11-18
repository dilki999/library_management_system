import sys
sys.path.insert(0, r'C:\Odoo\odoo-19')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', r'C:\Odoo\odoo-19\odoo.conf'])
registry = Registry('ilma_dev')

GRADES_CONFIG = [
    {'name': 'Nursery', 'code': 'NUR', 'seq': 10, 'sec_code': 'pre_grade', 'old_names': ['Nursery']},
    {'name': 'Pre-Grade', 'code': 'PG', 'seq': 20, 'sec_code': 'pre_grade', 'old_names': ['Pre-grade', 'Pre-Grade', 'Kindergarten', 'Playgroup']},
    {'name': 'Year 1', 'code': 'Y1', 'seq': 30, 'sec_code': 'lower_primary', 'old_names': ['year1', 'Year 1', 'Grade 1']},
    {'name': 'Year 2', 'code': 'Y2', 'seq': 40, 'sec_code': 'lower_primary', 'old_names': ['year2', 'Year 2', 'Grade 2']},
    {'name': 'Year 3', 'code': 'Y3', 'seq': 50, 'sec_code': 'lower_primary', 'old_names': ['year3', 'Year 3', 'Grade 3']},
    {'name': 'Year 4', 'code': 'Y4', 'seq': 60, 'sec_code': 'upper_primary', 'old_names': ['year4', 'Year 4', 'Grade 4']},
    {'name': 'Year 5', 'code': 'Y5', 'seq': 70, 'sec_code': 'upper_primary', 'old_names': ['year5', 'Year 5', 'Grade 5']},
    {'name': 'Year 6', 'code': 'Y6', 'seq': 80, 'sec_code': 'middle', 'old_names': ['year6', 'Year 6', 'Grade 6']},
    {'name': 'Year 7', 'code': 'Y7', 'seq': 90, 'sec_code': 'middle', 'old_names': ['year7', 'Year 7', 'Grade 7']},
    {'name': 'Year 8', 'code': 'Y8', 'seq': 100, 'sec_code': 'middle', 'old_names': ['year8', 'Year 8', 'Grade 8']},
    {'name': 'Year 9', 'code': 'Y9', 'seq': 110, 'sec_code': 'senior', 'old_names': ['year9', 'Year 9', 'Grade 9']},
    {'name': 'Year 10', 'code': 'Y10', 'seq': 120, 'sec_code': 'senior', 'old_names': ['year 10', 'year10', 'Year 10', 'Grade 10']},
    {'name': 'Year 11', 'code': 'Y11', 'seq': 130, 'sec_code': 'senior', 'old_names': ['year 11', 'year11', 'Year 11', 'Grade 11']},
    {'name': 'Year 12', 'code': 'Y12', 'seq': 140, 'sec_code': 'post_senior', 'old_names': ['year 12', 'year12', 'Year 12', 'Grade 12']},
    {'name': 'Year 13', 'code': 'Y13', 'seq': 150, 'sec_code': 'post_senior', 'old_names': ['year 13', 'year13', 'Year 13', 'Grade 13']},
]

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    Dept = env['library.department']
    Grade = env['library.grade']
    Member = env['library.member']
    Borrow = env['library.borrow']
    Class = env['library.class']
    
    print("=== Syncing 15 Exact Grades into library.grade ===")
    
    sections_by_code = {d.code: d for d in Dept.search([('institution_type', '=', 'school')])}
    
    processed_grade_ids = []
    
    for g_data in GRADES_CONFIG:
        sec = sections_by_code.get(g_data['sec_code'])
        target_name = g_data['name']
        
        # Search existing grade
        gr = Grade.search([('name', '=', target_name)], limit=1)
        if not gr:
            gr = Grade.search([('name', 'in', g_data['old_names'])], limit=1)
            
        vals = {
            'name': target_name,
            'code': g_data['code'],
            'sequence': g_data['seq'],
            'section_id': sec.id if sec else False,
            'active': True,
        }
        
        if gr:
            gr.write(vals)
            print(f"Updated Grade: {gr.name} (Code: {gr.code}, Seq: {gr.sequence}, Section: {sec.name if sec else 'None'})")
        else:
            gr = Grade.create(vals)
            print(f"Created Grade: {gr.name} (Code: {gr.code}, Seq: {gr.sequence}, Section: {sec.name if sec else 'None'})")
            
        processed_grade_ids.append(gr.id)
        
        # Update members that had old names
        members = Member.search([('grade', 'in', g_data['old_names'])])
        if members:
            members.write({'grade': target_name, 'grade_id': gr.id})
            print(f"  Updated {len(members)} member(s) to grade '{target_name}'")
            
        # Update borrows that had old names
        borrows = Borrow.search([('borrow_grade', 'in', g_data['old_names'])])
        if borrows:
            borrows.write({'borrow_grade': target_name, 'borrow_grade_id': gr.id})
            print(f"  Updated {len(borrows)} borrow(s) to grade '{target_name}'")

    # Remove or archive unused grades not in the 15
    unused_grades = Grade.search([('id', 'not in', processed_grade_ids)])
    for ug in unused_grades:
        print(f"Archiving unused grade: {ug.name}")
        ug.write({'active': False})
        
    print("\n=== Syncing Classes into library.class ===")
    # Sync classes from ilma.school.class if available
    if 'ilma.school.class' in env:
        ilma_classes = env['ilma.school.class'].search([])
        for ic in ilma_classes:
            # find matching library.grade
            grade_name = ic.grade_id.name if ic.grade_id else ''
            matching_grade = False
            for gc in GRADES_CONFIG:
                if grade_name in gc['old_names'] or grade_name == gc['name']:
                    matching_grade = Grade.search([('name', '=', gc['name'])], limit=1)
                    break
            if not matching_grade:
                matching_grade = Grade.search([('name', '=', 'Year 9')], limit=1)
                
            c_rec = Class.search([('name', '=', ic.name), ('grade_id', '=', matching_grade.id)], limit=1)
            c_vals = {
                'name': ic.name,
                'grade_id': matching_grade.id,
                'stream': ic.stream if ic.stream in ['cambridge', 'national', 'pregrade'] else 'cambridge',
                'class_teacher_id': ic.class_teacher_id.id if ic.class_teacher_id else False,
                'active': True,
            }
            if c_rec:
                c_rec.write(c_vals)
                print(f"Updated Class: {c_rec.name} for Grade {matching_grade.name}")
            else:
                c_rec = Class.create(c_vals)
                print(f"Created Class: {c_rec.name} for Grade {matching_grade.name}")

    cr.commit()
    print("\nAll 15 Grades and Classes configured and synced successfully!")

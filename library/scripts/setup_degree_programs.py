import sys, os
sys.path.insert(0, '.')
import odoo
from odoo.modules.registry import Registry
from odoo import api, SUPERUSER_ID

odoo.tools.config.parse_config(['-c', 'odoo.conf'])
registry = Registry('DATABASE')

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    # 1. Ensure all common university faculties exist
    faculties_data = [
        ('Faculty of Computing & Information Technology', 'FCT', 'Computing, Software Engineering, AI, and Data Science'),
        ('Faculty of Business & Management', 'BUS', 'Business Administration, Marketing, Accounting, and HRM'),
        ('Faculty of Engineering', 'ENG', 'Civil, Mechanical, Electrical, and Electronic Engineering'),
        ('Faculty of Medicine (Medical)', 'MED', 'Medicine, Surgery, and Health Sciences'),
        ('Faculty of Applied Sciences', 'SCI', 'Physical and Biological Sciences, Mathematics'),
        ('Faculty of Law', 'LAW', 'Legal Studies, Commercial, and International Law'),
        ('Faculty of Humanities & Social Sciences', 'HSS', 'Languages, Sociology, and Economics'),
        ('Faculty of Architecture & Design', 'ARC', 'Architecture, Interior Design, and Quantity Surveying'),
    ]
    
    dept_map = {}
    for name, code, desc in faculties_data:
        dept = env['library.department'].search([('name', '=', name), ('institution_type', '=', 'university')], limit=1)
        if not dept:
            dept = env['library.department'].create({
                'name': name,
                'code': code,
                'institution_type': 'university',
                'description': desc,
            })
            print(f"Created Faculty: {dept.name}")
        dept_map[code] = dept
        dept_map[name] = dept

    # Helper to find school
    def get_uni(search_str):
        return env['library.school'].search([('name', 'ilike', search_str), ('institution_type', 'in', ('university', 'institute'))], limit=1)

    nsbm = get_uni('NSBM')
    sliit = get_uni('SLIIT')
    iit = get_uni('Informatics')
    nibm = get_uni('NIBM')
    cinec = get_uni('CINEC')
    horizon = get_uni('Horizon')
    uoc = get_uni('Colombo')
    uop = get_uni('Peradeniya')
    uom = get_uni('Moratuwa')
    usj = get_uni('Jayewardenepura')

    degrees_dataset = [
        # =========================================================================
        # 1. NSBM GREEN UNIVERSITY
        # =========================================================================
        (nsbm, 'FCT', 'BSc (Hons) in Software Engineering', 'NSBM-SE', 'undergraduate', 4.0),
        (nsbm, 'FCT', 'BSc (Hons) in Computer Science', 'NSBM-CS', 'undergraduate', 4.0),
        (nsbm, 'FCT', 'BSc (Hons) in Data Science', 'NSBM-DS', 'undergraduate', 4.0),
        (nsbm, 'FCT', 'BSc (Hons) in Cyber Security', 'NSBM-CYB', 'undergraduate', 4.0),
        (nsbm, 'FCT', 'BSc (Hons) in Computer Networks', 'NSBM-CN', 'undergraduate', 4.0),
        (nsbm, 'FCT', 'BSc (Hons) in Management Information Systems (MIS)', 'NSBM-MIS', 'undergraduate', 3.0),
        (nsbm, 'FCT', 'BSc (Hons) in Artificial Intelligence', 'NSBM-AI', 'undergraduate', 4.0),
        (nsbm, 'BUS', 'BSc in Business Management (HRM)', 'NSBM-BM-HRM', 'undergraduate', 3.0),
        (nsbm, 'BUS', 'BSc in Business Management (Marketing)', 'NSBM-BM-MKT', 'undergraduate', 3.0),
        (nsbm, 'BUS', 'BSc in Business Management (Logistics & Supply Chain)', 'NSBM-BM-LOG', 'undergraduate', 3.0),
        (nsbm, 'BUS', 'BSc (Hons) in Accounting & Finance', 'NSBM-AF', 'undergraduate', 4.0),
        (nsbm, 'BUS', 'Master of Business Administration (MBA)', 'NSBM-MBA', 'postgraduate', 2.0),
        (nsbm, 'ENG', 'BSc (Hons) in Electrical & Electronic Engineering', 'NSBM-EEE', 'undergraduate', 4.0),
        (nsbm, 'ENG', 'BSc (Hons) in Mechatronic Engineering', 'NSBM-MTR', 'undergraduate', 4.0),
        (nsbm, 'ENG', 'BSc (Hons) in Civil Engineering', 'NSBM-CIV', 'undergraduate', 4.0),
        (nsbm, 'SCI', 'BSc (Hons) in Biomedical Science', 'NSBM-BIO', 'undergraduate', 4.0),

        # =========================================================================
        # 2. SLIIT (Sri Lanka Institute of Information Technology)
        # =========================================================================
        (sliit, 'FCT', 'BSc (Hons) in Information Technology - Software Engineering', 'SLIIT-IT-SE', 'undergraduate', 4.0),
        (sliit, 'FCT', 'BSc (Hons) in Information Technology - Cyber Security', 'SLIIT-IT-CS', 'undergraduate', 4.0),
        (sliit, 'FCT', 'BSc (Hons) in Information Technology - Data Science', 'SLIIT-IT-DS', 'undergraduate', 4.0),
        (sliit, 'FCT', 'BSc (Hons) in Information Technology - Network Engineering', 'SLIIT-IT-NE', 'undergraduate', 4.0),
        (sliit, 'FCT', 'BSc (Hons) in Information Technology - Interactive Media', 'SLIIT-IT-IM', 'undergraduate', 4.0),
        (sliit, 'FCT', 'BSc (Hons) in Information Technology - Artificial Intelligence', 'SLIIT-IT-AI', 'undergraduate', 4.0),
        (sliit, 'BUS', 'BBA (Hons) in Business Management', 'SLIIT-BBA-BM', 'undergraduate', 4.0),
        (sliit, 'BUS', 'BBA (Hons) in Accounting & Finance', 'SLIIT-BBA-AF', 'undergraduate', 4.0),
        (sliit, 'BUS', 'BBA (Hons) in Marketing Management', 'SLIIT-BBA-MM', 'undergraduate', 4.0),
        (sliit, 'BUS', 'BBA (Hons) in Human Capital Management', 'SLIIT-BBA-HCM', 'undergraduate', 4.0),
        (sliit, 'ENG', 'BSc (Eng) Hons in Civil Engineering', 'SLIIT-ENG-CIV', 'undergraduate', 4.0),
        (sliit, 'ENG', 'BSc (Eng) Hons in Electrical & Electronic Engineering', 'SLIIT-ENG-EEE', 'undergraduate', 4.0),
        (sliit, 'ENG', 'BSc (Eng) Hons in Mechanical Engineering', 'SLIIT-ENG-MECH', 'undergraduate', 4.0),
        (sliit, 'ENG', 'BSc (Eng) Hons in Mechatronic Engineering', 'SLIIT-ENG-MTR', 'undergraduate', 4.0),
        (sliit, 'HSS', 'Bachelor of Education (Hons) in English', 'SLIIT-BED', 'undergraduate', 4.0),

        # =========================================================================
        # 3. IIT (Informatics Institute of Technology)
        # =========================================================================
        (iit, 'FCT', 'BEng (Hons) in Software Engineering (Univ of Westminster)', 'IIT-SE', 'undergraduate', 4.0),
        (iit, 'FCT', 'BSc (Hons) in Computer Science (Univ of Westminster)', 'IIT-CS', 'undergraduate', 3.0),
        (iit, 'FCT', 'BSc (Hons) in Artificial Intelligence & Data Science', 'IIT-AI-DS', 'undergraduate', 3.0),
        (iit, 'FCT', 'BSc (Hons) in Cyber Security & Forensics', 'IIT-CYB', 'undergraduate', 3.0),
        (iit, 'BUS', 'BSc (Hons) in Business Information Systems (BIS)', 'IIT-BIS', 'undergraduate', 3.0),
        (iit, 'BUS', 'BSc (Hons) in Business Data Analytics', 'IIT-BDA', 'undergraduate', 3.0),
        (iit, 'BUS', 'BA (Hons) in Business Management', 'IIT-BM', 'undergraduate', 3.0),
        (iit, 'FCT', 'MSc in Advanced Software Engineering', 'IIT-MSC-SE', 'postgraduate', 2.0),

        # =========================================================================
        # 4. NIBM - The City University
        # =========================================================================
        (nibm, 'FCT', 'BSc (Hons) in Computing (Coventry University)', 'NIBM-COMP', 'undergraduate', 3.0),
        (nibm, 'FCT', 'BSc (Hons) in Network Computing', 'NIBM-NET', 'undergraduate', 3.0),
        (nibm, 'FCT', 'BSc (Hons) in Data Science', 'NIBM-DS', 'undergraduate', 3.0),
        (nibm, 'FCT', 'Higher National Diploma in Software Engineering (HNDSE)', 'NIBM-HNDSE', 'diploma', 2.0),
        (nibm, 'BUS', 'BSc (Hons) in Management and Human Resources', 'NIBM-HRM', 'undergraduate', 3.0),
        (nibm, 'BUS', 'BSc (Hons) in International Business', 'NIBM-IB', 'undergraduate', 3.0),
        (nibm, 'BUS', 'Master of Business Administration (MBA)', 'NIBM-MBA', 'postgraduate', 2.0),
        (nibm, 'ARC', 'BA (Hons) in Creative Multimedia', 'NIBM-MULT', 'undergraduate', 3.0),

        # =========================================================================
        # 5. CINEC CAMPUS
        # =========================================================================
        (cinec, 'ENG', 'BSc (Hons) in Marine Engineering', 'CINEC-MAR-ENG', 'undergraduate', 4.0),
        (cinec, 'ENG', 'BSc (Hons) in Mechanical Engineering', 'CINEC-MECH', 'undergraduate', 4.0),
        (cinec, 'ENG', 'BSc (Hons) in Mechatronics Engineering', 'CINEC-MTR', 'undergraduate', 4.0),
        (cinec, 'ENG', 'BSc (Hons) in Civil Engineering', 'CINEC-CIV', 'undergraduate', 4.0),
        (cinec, 'BUS', 'BSc (Hons) in International Transportation & Logistics', 'CINEC-LOG', 'undergraduate', 4.0),
        (cinec, 'BUS', 'BBA (Hons) in Supply Chain Management', 'CINEC-SCM', 'undergraduate', 4.0),
        (cinec, 'FCT', 'BSc (Hons) in Software Engineering', 'CINEC-SE', 'undergraduate', 4.0),
        (cinec, 'FCT', 'BSc (Hons) in Information Technology', 'CINEC-IT', 'undergraduate', 4.0),

        # =========================================================================
        # 6. HORIZON CAMPUS
        # =========================================================================
        (horizon, 'FCT', 'BSc (Hons) in Information Technology', 'HOR-IT', 'undergraduate', 4.0),
        (horizon, 'FCT', 'BSc (Hons) in Computer Science', 'HOR-CS', 'undergraduate', 4.0),
        (horizon, 'BUS', 'Bachelor of Business Management (Hons)', 'HOR-BBM', 'undergraduate', 4.0),
        (horizon, 'BUS', 'BSc (Hons) in Marketing', 'HOR-MKT', 'undergraduate', 3.0),
        (horizon, 'LAW', 'Bachelor of Laws (LLB)', 'HOR-LLB', 'undergraduate', 3.0),

        # =========================================================================
        # 7. UNIVERSITY OF COLOMBO
        # =========================================================================
        (uoc, 'FCT', 'BSc (Hons) in Computer Science (UCSC)', 'UOC-UCSC-CS', 'undergraduate', 4.0),
        (uoc, 'FCT', 'BSc (Hons) in Software Engineering (UCSC)', 'UOC-UCSC-SE', 'undergraduate', 4.0),
        (uoc, 'FCT', 'BSc (Hons) in Information Systems (UCSC)', 'UOC-UCSC-IS', 'undergraduate', 4.0),
        (uoc, 'MED', 'MBBS (Bachelor of Medicine and Bachelor of Surgery)', 'UOC-MBBS', 'undergraduate', 5.0),
        (uoc, 'LAW', 'Bachelor of Laws (LLB Hons)', 'UOC-LLB', 'undergraduate', 4.0),
        (uoc, 'BUS', 'BBA (Hons) in Accounting & Finance', 'UOC-BBA-AF', 'undergraduate', 4.0),
        (uoc, 'BUS', 'BBA (Hons) in Human Resource Management', 'UOC-BBA-HRM', 'undergraduate', 4.0),
        (uoc, 'SCI', 'BSc (Hons) in Mathematics & Statistics', 'UOC-MATH', 'undergraduate', 4.0),

        # =========================================================================
        # 8. UNIVERSITY OF PERADENIYA
        # =========================================================================
        (uop, 'ENG', 'BSc (Eng) Hons in Computer Engineering', 'UOP-ENG-CP', 'undergraduate', 4.0),
        (uop, 'ENG', 'BSc (Eng) Hons in Electrical & Electronic Engineering', 'UOP-ENG-EE', 'undergraduate', 4.0),
        (uop, 'ENG', 'BSc (Eng) Hons in Civil Engineering', 'UOP-ENG-CE', 'undergraduate', 4.0),
        (uop, 'ENG', 'BSc (Eng) Hons in Mechanical Engineering', 'UOP-ENG-ME', 'undergraduate', 4.0),
        (uop, 'MED', 'MBBS (Bachelor of Medicine & Surgery)', 'UOP-MBBS', 'undergraduate', 5.0),
        (uop, 'SCI', 'BSc (Hons) in Computer Science', 'UOP-SCI-CS', 'undergraduate', 4.0),
        (uop, 'BUS', 'BBA (Hons) in Management Studies', 'UOP-BBA', 'undergraduate', 4.0),

        # =========================================================================
        # 9. UNIVERSITY OF MORATUWA
        # =========================================================================
        (uom, 'FCT', 'BSc (Hons) in Information Technology (IT)', 'UOM-FIT-IT', 'undergraduate', 4.0),
        (uom, 'FCT', 'BSc (Hons) in IT & Management (ITM)', 'UOM-FIT-ITM', 'undergraduate', 4.0),
        (uom, 'FCT', 'BSc (Hons) in Artificial Intelligence (AI)', 'UOM-FIT-AI', 'undergraduate', 4.0),
        (uom, 'ENG', 'BSc (Eng) Hons in Computer Science & Engineering (CSE)', 'UOM-ENG-CSE', 'undergraduate', 4.0),
        (uom, 'ENG', 'BSc (Eng) Hons in Electronic & Telecommunication (ENTC)', 'UOM-ENG-ENTC', 'undergraduate', 4.0),
        (uom, 'ENG', 'BSc (Eng) Hons in Civil Engineering', 'UOM-ENG-CIV', 'undergraduate', 4.0),
        (uom, 'ENG', 'BSc (Eng) Hons in Mechanical Engineering', 'UOM-ENG-MECH', 'undergraduate', 4.0),
        (uom, 'ARC', 'BSc (Hons) in Architecture', 'UOM-ARC', 'undergraduate', 5.0),

        # =========================================================================
        # 10. UNIVERSITY OF SRI JAYEWARDENEPURA
        # =========================================================================
        (usj, 'FCT', 'BSc (Hons) in Computer Science', 'USJ-CS', 'undergraduate', 4.0),
        (usj, 'FCT', 'BSc (Hons) in Software Engineering', 'USJ-SE', 'undergraduate', 4.0),
        (usj, 'FCT', 'BSc (Hons) in Data Science', 'USJ-DS', 'undergraduate', 4.0),
        (usj, 'BUS', 'BSc (Hons) in Accounting', 'USJ-ACC', 'undergraduate', 4.0),
        (usj, 'BUS', 'BSc (Hons) in Business Administration', 'USJ-BA', 'undergraduate', 4.0),
        (usj, 'ENG', 'BSc (Eng) Hons in Computer Engineering', 'USJ-ENG-CE', 'undergraduate', 4.0),
        (usj, 'MED', 'MBBS (Bachelor of Medicine and Bachelor of Surgery)', 'USJ-MBBS', 'undergraduate', 5.0),
    ]

    count_created = 0
    count_updated = 0

    for uni, dept_code, name, code, level, duration in degrees_dataset:
        if not uni:
            continue
        dept = dept_map.get(dept_code)
        
        deg = env['library.degree.program'].search([
            ('university_id', '=', uni.id),
            ('name', '=', name)
        ], limit=1)
        
        vals = {
            'name': name,
            'code': code,
            'university_id': uni.id,
            'department_id': dept.id if dept else False,
            'degree_level': level,
            'duration_years': duration,
            'active': True,
        }
        
        if not deg:
            deg = env['library.degree.program'].create(vals)
            count_created += 1
            print(f"Created: [{uni.name}] -> {name}")
        else:
            deg.write(vals)
            count_updated += 1
            print(f"Updated: [{uni.name}] -> {name}")

    cr.commit()
    print(f"\nDegree Program Setup Completed! Created: {count_created}, Updated: {count_updated}")

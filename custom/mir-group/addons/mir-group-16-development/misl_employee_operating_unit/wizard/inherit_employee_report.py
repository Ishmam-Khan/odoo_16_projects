import datetime

from odoo import models, fields, api, _


class EmployeeReport(models.TransientModel):
    _inherit = 'employee.report'

    department_id = fields.Many2one('hr.department', string='Department',
                                    domain="['|', ('company_id', '=', False), ('company_id', '=', company_id), '|', ('operating_unit_id', '=', operating_unit_id), ('operating_unit_id', '=', False)]")
    section_id = fields.Many2one('hr.section',
                                 string='Section',
                                 domain="['|', ('company_id', '=', company_id), ('company_id', '=', False), '|', ('department_id', '=', department_id), ('department_id', '=', False), '|', ('operating_unit_id', '=', operating_unit_id), ('operating_unit_id', '=', False)]")
    operating_unit_id = fields.Many2one('operating.unit', string='Operating Unit',
                                        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    def _build_contexts(self, data):
        company_id = data['form']['company_id'][0]
        query = """
        select he.id as eid,
               he.emp_id as emp_id,
               he.name as emp_name,
               hj.name as designation,
               he.first_contract_date as joining_date,
               he.birthday as birthday,
               op.name as op_unit,
               hc.wage as salary,
               he.bank_name as bank_name,
               he.account_no as acc_no,
               he.bank_branch_name as branch_name,
               he.work_email as w_email,
               he.work_phone as w_phone,
               he.insurance_id as insurance
        from hr_employee he
        left join hr_job hj on hj.id = he.job_id
        left join operating_unit op on op.id = he.operating_unit_id
        left join hr_contract hc on hc.id = he.contract_id
        where he.active=True and he.company_id=%s
        """ % company_id

        if data['form'].get('operating_unit_id'):
            operating_unit_id = data['form']['operating_unit_id'][0]
            query += """AND he.operating_unit_id=%s""" % operating_unit_id

        if data['form'].get('department_id'):
            department_id = data['form']['department_id'][0]
            query += """AND he.department_id=%s""" % department_id

        if data['form'].get('section_id'):
            section_id = data['form']['section_id'][0]
            query += """AND he.section_id=%s""" % section_id

        if data['form'].get('district'):
            district = data['form']['district'][0]
            query += """AND he.state_id=%s""" % district

        if data['form'].get('job_status') and data['form'].get('job_status') != 'all':
            job_status = data['form']['job_status']
            query += """AND he.job_status=%s""" % ("'" + job_status + "'")

        if data['form'].get('religion') and data['form'].get('religion') != 'all':
            religion = data['form']['religion']
            query += """AND he.religion=%s""" % ("'" + religion + "'")

        if data['form'].get('blood_group'):
            blood_group = data['form']['blood_group'][0]
            query += """AND he.group=%s""" % blood_group

        if data['form'].get('gender') and data['form'].get('gender') != 'all':
            gender = data['form']['gender']
            query += """AND he.gender=%s""" % ("'" + gender + "'")

        if data['form'].get('marital') and data['form'].get('marital') != 'all':
            marital = data['form']['marital']
            query += """AND he.marital=%s""" % ("'" + marital + "'")

        if data['form'].get('salary_from') > 0 or data['form'].get('salary_to') > 0:
            query += """AND hc.wage >= %s AND hc.wage <= %s """ % (
            data['form'].get('salary_from'), data['form'].get('salary_to'))

        if data['form'].get('designation_ids') and len(data['form'].get('designation_ids')) > 0:
            designation_ids = data['form']['designation_ids']
            if len(designation_ids) == 1:
                query += """AND he.job_id = %s""" % str(designation_ids[0])
            else:
                query += """AND he.job_id in %s""" % str(tuple(designation_ids))

        self.env.cr.execute(query)
        row_lines = self.env.cr.dictfetchall()
        if len(data['form'].get('tag_ids')):
            row_lines = [r for r in row_lines if len(list(set(data['form'].get('tag_ids')).intersection(
                self.sudo().env['hr.employee'].browse(r['eid']).category_ids.ids))) > 0]
        return row_lines

from odoo import api, fields, models


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    sick_leave = fields.Float(string="Sick Leave")
    emergency_leave = fields.Float(string="Emergency Leave")
    special_leave = fields.Float(string="Special Leave")
    annual_leave = fields.Float(string="Annual Leave")
    resignation_date = fields.Date(string="Resignation Date")
    remarks = fields.Text(string="Remarks")
    air_ticket_eligibility = fields.Boolean(string="Air Ticket Eligibility")
    air_ticket_amount = fields.Float(string="Air Ticket Amount")
    security_deposit_fund = fields.Float(string="Security Deposit Fund")
    days_worked = fields.Float(string="Number of Days Worked")
    days_absent = fields.Float(string="Number of Days Absent")
    is_final_settlement = fields.Boolean(string="Is Final Settlement?", default=False)
    extra_salary_payment = fields.Float(string="Extra Salary Payment")
    is_eligible_for_gratuity = fields.Boolean(string="Is Eligible for Gratuity?", default=False)
    eligible_for_security_deposit_fund = fields.Boolean(string="Is Eligible for Security Deposit Fund?", default=False)
    extra_salary_payment_from = fields.Date(string="From")
    extra_salary_payment_to = fields.Date(string="To")
    extra_salary_payment_days = fields.Float(string="Number of Days")
    payslip_remarks = fields.Text(string="Payslip Remarks")

    def print_payslip(self):
        return self.env.ref('misl_payroll.action_report_payslip').report_action(self)

    def print_final_settlement(self):
        return self.env.ref('misl_payroll.action_report_final_settlement').report_action(self)

    def terminate_contract(self):
        for rec in self:
            rec.contract_id.state = 'close'

    def get_salary_computation_lines(self):
        salary_details = {}
        basic = self.line_ids.filtered(lambda l: l.code == 'BASIC')
        basic_remuneration = self.contract_id.wage
        allowance = self.line_ids.filtered(
            lambda l: l.category_id.code == 'ALW' and l.salary_rule_id.code != 'OT1' and l.salary_rule_id.code != 'OT2')
        overtime1 = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'OT1')
        overtime2 = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'OT2')
        pasi = self.line_ids.filtered(lambda l: l.category_id.code == 'DED' and l.salary_rule_id.code != 'SAR')
        advance_salary = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'SAR')
        gratuity = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'GRT')
        leave_salary = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'LSR')
        air_ticket = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'AT')
        gross = self.line_ids.filtered(lambda l: l.category_id.code == 'GROSS')
        net = self.line_ids.filtered(lambda l: l.category_id.code == 'NET')
        extra_salary_payment = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'ESP')
        security_deposit_fund = self.line_ids.filtered(lambda l: l.salary_rule_id.code == 'SDF')

        salary_details['basic_remuneration'] = {
            'name': 'Basic Remuneration',
            'amount': basic_remuneration if basic_remuneration else 0
        }

        salary_details['basic'] = {
            'name': 'Basic',
            'amount': basic[0].total if basic else 0
        }
        salary_details['allowance'] = [{'name': a.name, 'amount': a.total} for a in allowance]
        salary_details['overtime1'] = {
            'name': 'OT1',
            'amount': overtime1[0].total if overtime1 else 0
        }
        salary_details['overtime2'] = {
            'name': 'OT2',
            'amount': overtime2[0].total if overtime2 else 0
        }
        salary_details['pasi'] = [{'name': p.name, 'amount': p.total} for p in pasi]
        total_pasi = sum(q['amount'] for q in salary_details['pasi'])
        salary_details['advance_salary'] = {
            'name': 'Advance Salary',
            'amount': advance_salary[0].total if advance_salary else 0
        }

        total_deduction = total_pasi + salary_details['advance_salary']['amount']

        salary_details['no_of_allowances'] = len(allowance)
        salary_details['no_of_pasi'] = len(pasi)

        total_salary = salary_details['basic']['amount'] + sum(q['amount'] for q in salary_details['allowance'])
        salary_details['total_salary'] = {
            'name': 'Total Salary',
            'amount': total_salary if total_salary else 0
        }

        remuneration_total = salary_details['basic_remuneration']['amount'] + self.contract_id.x_studio_pa + self.contract_id.x_studio_hra + self.contract_id.x_studio_trp + self.contract_id.x_studio_special_all + self.contract_id.x_studio_separation_all + self.contract_id.x_studio_hardship_all + self.contract_id.x_studio_hra_special_all + self.contract_id.x_studio_extra_duty_all + self.contract_id.x_studio_shift_allowance_2 + self.contract_id.x_studio_education_all + self.contract_id.x_studio_other_all + self.contract_id.x_studio_duqm_allowance + self.contract_id.x_studio_allowances_all + self.contract_id.x_studio_desert_all + self.contract_id.x_studio_cola
        salary_details['remuneration_total'] = {
            'name': 'Remuneration Total',
            'amount': remuneration_total if remuneration_total else 0
        }

        total_salary_with_overtime = total_salary + salary_details['overtime1']['amount'] + salary_details['overtime2'][
            'amount']

        salary_details['total_salary_with_overtime'] = {
            'name': 'Total Salary with Overtime',
            'amount': total_salary_with_overtime if total_salary_with_overtime else 0
        }

        salary_details['total_deduction'] = {
            'name': 'Total Deduction',
            'amount': total_deduction if total_deduction else 0
        }

        salary_details['gratuity'] = {
            'name': 'Gratuity',
            'amount': gratuity[0].total if self.is_eligible_for_gratuity and gratuity else 0
        }

        salary_details['leave_salary'] = {
            'name': 'Leave Salary',
            'amount': leave_salary[0].total if leave_salary else 0
        }

        salary_details['air_ticket'] = {
            'name': 'Air Ticket',
            'amount': air_ticket[0].total if air_ticket else 0
        }

        salary_details['security_deposit_fund'] = {
            'name': 'Security Deposit Fund',
            'amount': security_deposit_fund[0].total if security_deposit_fund else 0
        }

        salary_details['extra_salary_payment'] = {
            'name': 'Extra Salary Payment',
            'amount': extra_salary_payment[0].total if extra_salary_payment else 0
        }

        total_salary_payment = salary_details['total_salary']['amount'] + salary_details['extra_salary_payment'][
            'amount']
        salary_details['total_salary_payment'] = {
            'name': 'Total Salary Payment',
            'amount': total_salary_payment if total_salary_payment else 0
        }

        settlement_total_payable = total_salary_with_overtime + salary_details['extra_salary_payment']['amount'] + \
                                   salary_details['security_deposit_fund']['amount'] + \
                                   salary_details['gratuity']['amount'] + salary_details['leave_salary']['amount'] + \
                                   salary_details['total_deduction']['amount'] + salary_details['air_ticket']['amount']

        salary_details['settlement_total_payable'] = {
            'name': 'Settlement Total Payable',
            'amount': settlement_total_payable if settlement_total_payable else 0
        }

        salary_details['gross'] = {
            'name': 'Gross',
            'amount': gross[0].total if gross else 0
        }
        salary_details['net'] = {
            'name': 'Net',
            'amount': net[0].total if net else 0
        }

        miscellaneous = salary_details['security_deposit_fund']['amount'] + salary_details['extra_salary_payment'][
            'amount']
        salary_details['miscellaneous'] = {
            'name': 'Miscellaneous',
            'amount': miscellaneous if miscellaneous else 0
        }

        return salary_details

    def get_worked_days(self):
        worked_days = {}
        days = self.worked_days_line_ids.filtered(lambda l: l.work_entry_type_id.code == 'WORK100')

        worked_days['days'] = {
            'name': 'Worked Days',
            'no_of_days': days[0].number_of_days if days else 0
        }

        return worked_days

    def button_register_payslip_payment(self):
        return {
            'name': "Payment Payslip",
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'payslip.payment.wizard',
            'view_id': self.env.ref('misl_payroll.view_payslip_payment_wizard_form').id,
            'target': 'new',
        }

    def action_payslip_draft(self):
        res = super(HrPayslip, self).action_payslip_draft()
        for rec in self:
            if rec.move_id:
                rec.move_id.button_draft()

        return res

    def batch_payslip_draft(self):
        for rec in self:
            rec.action_payslip_draft()

    def action_payslip_send(self):
        self.ensure_one()
        mail_template = self.env.ref('misl_payroll.email_template_payslip', raise_if_not_found=False)
        ctx = {
            'default_model': 'hr.payslip',
            'default_res_id': self.id,
            'default_use_template': bool(mail_template),
            'default_template_id': mail_template.id if mail_template else None,
            'default_composition_mode': 'comment',
            'default_email_layout_xmlid': 'mail.mail_notification_layout_with_responsible_signature',
            'force_email': True,
        }
        return {
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'mail.compose.message',
            'views': [(False, 'form')],
            'view_id': False,
            'target': 'new',
            'context': ctx,
        }

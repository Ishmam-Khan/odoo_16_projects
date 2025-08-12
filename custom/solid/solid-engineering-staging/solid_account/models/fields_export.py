from datetime import datetime
from odoo.fields import Date

DATE_FORMAT = '%d/%m/%Y'


def convert_to_export(self, value, record):
    if not value:
        return ''
    date_value = self.from_string(value)
    if record._name == 'account.move':
        return date_value.strftime(DATE_FORMAT)
        # return datetime.strptime(formatted_date_string, DATE_FORMAT)
    return date_value


Date.convert_to_export = convert_to_export

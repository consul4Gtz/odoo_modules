from odoo import models, fields

class ProjectTask(models.Model):
    _inherit = 'project.task'

    def get_user_company(self):
        return self.env.user.company_id
    
    cliente_id = fields.Many2one('res.partner', string="Cliente", help="Cliente asociado a la tarea")
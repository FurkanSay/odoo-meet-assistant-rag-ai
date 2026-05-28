from odoo import models, fields, api
from odoo.exceptions import UserError


class TaskSubtask(models.Model):
    _name = 'task.subtask'
    _description = 'Task Subtask'
    _order = 'sequence asc'

    name = fields.Char(string='Alt Görev', required=True)
    sequence = fields.Integer(string='Sıra', default=10)
    is_done = fields.Boolean(string='Tamamlandı', default=False)
    task_id = fields.Many2one('task.task', string='Ana Görev', ondelete='cascade')

    def write(self, vals):
        result = super().write(vals)
        if vals.get('is_done'):
            self._check_previous_subtasks()
        return result

    def _check_previous_subtasks(self):
        for rec in self:
            pending_before = self.env['task.subtask'].search([
                ('task_id', '=', rec.task_id.id),
                ('sequence', '<', rec.sequence),
                ('is_done', '=', False),
            ])
            if pending_before:
                raise UserError(f'Önce "{pending_before[0].name}" tamamlanmalı!')

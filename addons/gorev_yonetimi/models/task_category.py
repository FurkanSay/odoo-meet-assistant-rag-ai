from odoo import models, fields


class TaskCategory(models.Model):
    _name = 'task.category'
    _description = 'Task Category'

    name = fields.Char(string='Kategori Adı', required=True)
    color = fields.Integer(string='Renk')
    task_ids = fields.One2many('task.task', 'category_id', string='Görevler')
    task_count = fields.Integer(string='Görev Sayısı', compute='_compute_task_count')

    def _compute_task_count(self):
        for rec in self:
            rec.task_count = len(rec.task_ids)

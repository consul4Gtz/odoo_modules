from odoo import api, models

class RuleSyncMixin(models.AbstractModel):
    _name = 'rule.sync.mixin'
    _description = 'Rule Synchronization Mixin'

    # ------------------------------------------------------------------
    # CREATE - Batch safe
    #el siguiente modelo nos ayudara a la creacion edicion y eliminacion en automatico con la estructura de nomina 
    # ------------------------------------------------------------------
    def _sync_rule_on_create_batch(self, created_records, rule_type):
        Rule = self.env['itshn.structure.rule']
        for rec in created_records:
            Rule.create({
                'structure_id': rec.structure_id.id,
                'name': rec._get_rule_name(),
                'code': rec._get_rule_code(),
                'type': rule_type,
                'origin_model': rec._name,
                'origin_id': rec.id,
                'sequence': rec.sequence or 1,
            })

    # ------------------------------------------------------------------
    # WRITE - Updates master rule
    # ------------------------------------------------------------------
    def _sync_rule_on_write(self, rule_type):
        Rule = self.env['itshn.structure.rule']
        for rec in self:
            rule = Rule.search([
                ('origin_model', '=', rec._name),
                ('origin_id', '=', rec.id),
            ], limit=1)

            if rule:
                rule.write({
                    'structure_id': rec.structure_id.id,
                    'name': rec._get_rule_name(),
                    'code': rec._get_rule_code(),
                    'type': rule_type,
                    'sequence': rec.sequence or 1,
                })

    # ------------------------------------------------------------------
    # UNLINK - Delete master rule
    # ------------------------------------------------------------------
    def _sync_rule_on_unlink(self):
        Rule = self.env['itshn.structure.rule']
        for rec in self:
            Rule.search([
                ('origin_model', '=', rec._name),
                ('origin_id', '=', rec.id),
            ]).unlink()


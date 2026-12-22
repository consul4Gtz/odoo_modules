from odoo import models, fields, api

class ItshnStructureRule(models.Model):
    _name = 'itshn.structure.rule'
    _description = 'Unified Payroll Structure Rule'
    _order = 'structure_id, type, sequence'
    # ------------------------------------------------------------------
    # Campos básicos, este modulo se usara en la seccion de contabilidad cada registro desde la estructura creara un registro a este modelo
    # ------------------------------------------------------------------

    structure_id = fields.Many2one(
        'itshn.payroll.structure',
        string='Payroll Structure',
        required=True,
        ondelete='cascade',
    )

    name = fields.Char(
        string='Name',
        required=True,
    )

    code = fields.Char(
        string='Code',
        required=True,
    )

    type = fields.Selection(
        [
            ('base', 'Base'),
            ('income', 'Income'),
            ('deduction', 'Deduction'),
            ('provision', 'Provision'),
            ('liquidation', 'Liquidation'),
        ],
        string='Type',
        required=True,
    )

    sequence = fields.Integer(
        string='Sequence',
        default=1
    )

    # ------------------------------------------------------------------
    # Referencia al origen (para sincronización)
    # ------------------------------------------------------------------

    origin_model = fields.Char(
        string='Origin Model',
        help='Technical model where this rule comes from (rel table).'
    )

    origin_id = fields.Integer(
        string='Origin Record ID',
        help='ID of the record in the origin model.'
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )


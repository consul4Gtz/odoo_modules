from odoo import fields, models, tools


class ReportBancoLine(models.Model):
    _name = "report_banc_line"
    _description =" Reporte debito y credito bancario"
    _auto = False


    descripcion = fields.Char(readonly=True)
    referencia = fields.Char(readonly=True)
    fecha = fields.Date(readonly=True)
    banco = fields.Char(readonly=True)
    moneda = fields.Char(readonly=True)
    concepto = fields.Char(readonly=True)
    tipo = fields.Char(readonly=True)
    etiqueta = fields.Char(readonly=True)
    monto = fields.Float(readonly=True)
    etiqueta_analitica = fields.Char(readonly=True)

    def init(self):
        cr = self.env.cr
        tools.drop_view_if_exists(cr, self._table)
        query = """SELECT 
    ibl.id,
    ibd.name AS descripcion,
    ibd.referencia AS referencia,
    ibd.fecha AS fecha,
    aa.name AS banco,
    rc.name AS moneda,
    ibc.name AS concepto,
    ibl.tipo AS tipo,
    ibl.etiqueta AS etiqueta,
    ibl.monto AS monto,
    string_agg(aaa.name, ', ') AS etiqueta_analitica
FROM itshn_bancos_documento ibd
LEFT JOIN account_account aa ON aa.id = ibd.cuenta_id 
LEFT JOIN res_currency rc ON rc.id = ibd.moneda_id  
LEFT JOIN itshn_bancos_linea ibl ON ibl.documento_id = ibd.id 
LEFT JOIN itshn_bancos_conceptos ibc ON ibc.id = ibl.concepto_id 
LEFT JOIN account_analytic_account_itshn_bancos_linea_rel aaaiblr ON aaaiblr.itshn_bancos_linea_id = ibl.id
LEFT JOIN account_analytic_account aaa ON aaa.id = aaaiblr.account_analytic_account_id
where ibd.estado !='cancelado'
GROUP BY ibl.id, ibd.name, ibd.referencia, ibd.fecha, aa.name, rc.name, ibc.name, ibl.tipo, ibl.etiqueta, ibl.monto
"""
        sql = """CREATE or REPLACE VIEW %s as (%s)""" % (self._table, query)
        cr.execute(sql)

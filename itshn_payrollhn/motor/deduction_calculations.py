# -*- coding: utf-8 -*-

def calcular_ihss(contrato, periodo):
    """
    Cálculo IHSS como una sola deducción.
    Suma los aportes del empleado para IVM, EM y RP.
    """

    salario = contrato.salary_monthly or 0.0

    # Obtener parámetros IHSS activos
    ICP = contrato.env['ir.config_parameter'].sudo()
    ihss_id = ICP.get_param('itshn_payroll.ihss_id')
    if not ihss_id:
        return 0.0

    ihss_param = contrato.env['itshn.payroll.ihss'].browse(int(ihss_id))
    if not ihss_param or not ihss_param.estado:
        return 0.0
    
    total_deduccion = 0.0

    for linea in ihss_param.tabla_ihss_ids:
        porc = linea.porcentaje_empleado or 0.0

        # Base depende del concepto
        if linea.concepto == 'IVM':
            base = min(salario, ihss_param.salario_minimo_IVM)
        elif linea.concepto == 'EM':
            base = min(salario, ihss_param.salario_minimo_EM)
        else:  # RP
            base = salario

        total_deduccion += base * (porc / 100.0)

    return total_deduccion


def rap_employee(contract, period):
    """
    Cálculo RAP empleado:
    - Si salario mensual <= techo RAP → 0
    - Si salario mensual > techo RAP:
        (salario - techo) * 1.5%
    Retorna valor NEGATIVO (deducción)
    """

    company = contract.company_id

    # Obtener RAP activo desde Ajustes
    ICP = contract.env['ir.config_parameter'].sudo()
    rap_id = ICP.get_param('itshn_payroll.rap_id')

    if not rap_id:
        return 0.0  # RAP no configurado

    rap = contract.env['itshn.payroll.rap'].browse(int(rap_id))
    if not rap.exists():
        return 0.0

    salary = contract.salary_monthly or 0.0
    techo = rap.techo or 0.0

    # Condición principal
    if salary <= techo:
        return 0.0

    excedente = salary - techo

    # 1.5 %
    rap_amount = excedente * 0.015

    # Deducción → negativo
    return rap_amount
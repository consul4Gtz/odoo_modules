# -*- coding: utf-8 -*-
from . import base_calculations as bc
from . import deduction_calculations as dc

process_mapping = {
    # Sueldos
    'salary_monthly': bc.calcular_sueldo_mensual,
    'salary_biweekly': bc.calcular_sueldo_quincenal,
    'salary_daily': bc.calcular_sueldo_diario,
    'salary_hour': bc.calcular_sueldo_hora,

    # Horas Extra (por ahora 0)
    'he25': bc.calcular_he25,
    'he50': bc.calcular_he50,
    'he75': bc.calcular_he75,
    'he100': bc.calcular_he100,
    
    #deducciones
    'ihss': dc.calcular_ihss,
    'rap': dc.rap_employee,
}

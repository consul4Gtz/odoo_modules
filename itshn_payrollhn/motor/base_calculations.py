# -*- coding: utf-8 -*-

def calcular_sueldo_mensual(contrato, periodo):
    """ Retorna el salario mensual del contrato """
    return contrato.salary_monthly or 0.0


def calcular_sueldo_quincenal(contrato, periodo):
    """ Retorna el salario quincenal del contrato """
    return contrato.salary_biweekly or 0.0


def calcular_sueldo_diario(contrato, periodo):
    """ Retorna el salario diario del contrato """
    return contrato.salary_daily or 0.0


def calcular_sueldo_hora(contrato, periodo):
    """ Retorna el valor de la salario por hora del contrato """
    if contrato.salary_per_hour:
        return contrato.salary_per_hour
    return 0.0


# HORAS EXTRA — Por el momento todos devolverán 0
def calcular_he25(contrato, periodo):
    return 0.0


def calcular_he50(contrato, periodo):
    return 0.0


def calcular_he75(contrato, periodo):
    return 0.0


def calcular_he100(contrato, periodo):
    return 0.0

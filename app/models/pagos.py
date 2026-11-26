from enum import StrEnum


class ResultadoConfirmacion(StrEnum):
    PAGADO = "pagado"
    YA_PAGADO = "ya_pagado"
    REVISAR = "revisar"
    SIN_LIQUIDACION = "sin_liquidacion"

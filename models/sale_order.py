"""
Этот модуль расширяет стандартную модель заказа на продажу (Sale Order),
добавляя дополнительную бизнес-логику и новые поля.
"""

import random
import string
from enum import StrEnum
from typing import TYPE_CHECKING

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class OrderState(StrEnum):
    """Перечисление для статусов заказа на продажу."""

    DRAFT = "draft"
    SALE = "sale"
    SENT = "sent"


def _get_random_string(_) -> str:
    """Генерирует случайную строку из 10 строчных букв.

    Args:
        _ (Any): Аргумент `self`, передаваемый Odoo, но не используемый в функции.

    Returns:
        str: Случайно сгенерированная строка.
    """
    return "".join(random.choice(string.ascii_lowercase) for _ in range(10))


class SaleOrder(models.Model):
    """
    Расширение стандартной модели `sale.order`.
    """

    _inherit = "sale.order"

    # Блок для статического анализатора, чтобы он "видел" поля из родительской модели.
    if TYPE_CHECKING:
        state: fields.Selection
        order_line: fields.One2many
        amount_total: fields.Monetary
        date_order: fields.Datetime

    responsible_for_issue_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Ответственный за выдачу товара",
        required=True,
        tracking=True,
        help="Сотрудник, ответственный за физическую выдачу товара со склада.",
    )

    new_field = fields.Char(
        string="New Field",
        default=_get_random_string,
        size=30,
        help="Дополнительное текстовое поле с динамическим поведением.",
    )

    new_field_invisible = fields.Boolean(compute="_compute_new_field_attrs")
    new_field_readonly = fields.Boolean(compute="_compute_new_field_attrs")

    @api.depends("state")
    def _compute_new_field_attrs(self):
        """Вычисляет видимость и доступность поля `new_field` в зависимости от статуса заказа."""
        for record in self:
            record.new_field_invisible = record.state == OrderState.SALE
            record.new_field_readonly = record.state == OrderState.SENT

    @api.onchange("order_line", "date_order")
    def _onchange_order_line_or_date(self):
        """
        Обновляет `new_field` "на лету" при изменении строк заказа или даты.
        Значение формируется как "Дата + Общая сумма".
        Выполняется только если в заказе есть строки.
        """
        if not self.order_line or not self.date_order:
            return

        date_str = self.date_order.strftime("%d/%m/%Y %H:%M:%S")
        self.new_field = f"{date_str} + {self.amount_total:.2f}"

    @api.constrains("new_field")
    def _check_new_field_length(self):
        """Проверяет при сохранении, что длина `new_field` не превышает 30 символов."""
        for record in self:
            if record.new_field and len(record.new_field) > 30:
                raise ValidationError("Длина текста должна быть меньше 30 символов!")

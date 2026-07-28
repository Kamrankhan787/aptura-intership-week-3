"""
PayrollRepository Implementation.
"""

from typing import List, Optional
from repositories.base_repository import BaseRepository
from models.payroll import Payroll

class PayrollRepository(BaseRepository[Payroll]):
    """Data Access Object for Payroll ledger entities."""

    def _map_row(self, row) -> Payroll:
        return Payroll(
            payroll_id=row["payroll_id"],
            employee_id=row["employee_id"],
            pay_period_month=row["pay_period_month"],
            pay_period_year=row["pay_period_year"],
            basic_salary=row["basic_salary"],
            overtime_pay=row["overtime_pay"],
            bonus=row["bonus"],
            allowance=row["allowance"],
            gross_salary=row["gross_salary"],
            tax_deduction=row["tax_deduction"],
            late_deduction=row["late_deduction"],
            leave_deduction=row["leave_deduction"],
            other_deductions=row["other_deductions"],
            total_deductions=row["total_deductions"],
            net_salary=row["net_salary"],
            status=row["status"],
            employee_name=f"{row['first_name']} {row['last_name']}" if "first_name" in row.keys() else None,
            emp_code=row["emp_code"] if "emp_code" in row.keys() else None,
            department_name=row["department_name"] if "department_name" in row.keys() else None,
            processed_at=row["processed_at"],
            paid_at=row["paid_at"],
            created_at=row["created_at"]
        )

    @staticmethod
    def _base_select_query() -> str:
        return """
            SELECT p.*, e.first_name, e.last_name, e.emp_code, d.name AS department_name
            FROM Payroll p
            JOIN Employees e ON p.employee_id = e.employee_id
            LEFT JOIN Departments d ON e.department_id = d.department_id
        """

    def get_by_id(self, payroll_id: int) -> Optional[Payroll]:
        query = f"{self._base_select_query()} WHERE p.payroll_id = ?;"
        row = self.db.execute_one(query, (payroll_id,))
        return self._map_row(row) if row else None

    def get_by_employee_and_period(self, employee_id: int, month: int, year: int) -> Optional[Payroll]:
        query = f"{self._base_select_query()} WHERE p.employee_id = ? AND p.pay_period_month = ? AND p.pay_period_year = ?;"
        row = self.db.execute_one(query, (employee_id, month, year))
        return self._map_row(row) if row else None

    def get_all(self) -> List[Payroll]:
        query = f"{self._base_select_query()} ORDER BY p.pay_period_year DESC, p.pay_period_month DESC, p.payroll_id DESC;"
        rows = self.db.execute_query(query)
        return [self._map_row(row) for row in rows]

    def get_by_period(self, month: int, year: int) -> List[Payroll]:
        query = f"{self._base_select_query()} WHERE p.pay_period_month = ? AND p.pay_period_year = ? ORDER BY e.employee_id ASC;"
        rows = self.db.execute_query(query, (month, year))
        return [self._map_row(row) for row in rows]

    def get_total_monthly_payout(self, month: int, year: int) -> float:
        query = "SELECT SUM(net_salary) as total FROM Payroll WHERE pay_period_month = ? AND pay_period_year = ?;"
        row = self.db.execute_one(query, (month, year))
        return float(row["total"]) if row and row["total"] else 0.0

    def create(self, pay: Payroll) -> int:
        query = """
            INSERT INTO Payroll (employee_id, pay_period_month, pay_period_year, basic_salary,
                                overtime_pay, bonus, allowance, gross_salary, tax_deduction,
                                late_deduction, leave_deduction, other_deductions, total_deductions,
                                net_salary, status, processed_at, paid_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?);
        """
        params = (
            pay.employee_id, pay.pay_period_month, pay.pay_period_year, pay.basic_salary,
            pay.overtime_pay, pay.bonus, pay.allowance, pay.gross_salary, pay.tax_deduction,
            pay.late_deduction, pay.leave_deduction, pay.other_deductions, pay.total_deductions,
            pay.net_salary, pay.status, pay.paid_at
        )
        return self.db.execute_non_query(query, params)

    def update(self, pay: Payroll) -> bool:
        query = """
            UPDATE Payroll
            SET basic_salary = ?, overtime_pay = ?, bonus = ?, allowance = ?,
                gross_salary = ?, tax_deduction = ?, late_deduction = ?,
                leave_deduction = ?, other_deductions = ?, total_deductions = ?,
                net_salary = ?, status = ?, paid_at = ?
            WHERE payroll_id = ?;
        """
        params = (
            pay.basic_salary, pay.overtime_pay, pay.bonus, pay.allowance,
            pay.gross_salary, pay.tax_deduction, pay.late_deduction,
            pay.leave_deduction, pay.other_deductions, pay.total_deductions,
            pay.net_salary, pay.status, pay.paid_at, pay.payroll_id
        )
        return self.db.execute_non_query(query, params) > 0

    def delete(self, payroll_id: int) -> bool:
        return self.db.execute_non_query("DELETE FROM Payroll WHERE payroll_id = ?;", (payroll_id,)) > 0

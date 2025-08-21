import sqlite3
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any
import json

class FinancialStatementAnalyzer:
    def __init__(self, db_path: str = "financial_statements.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        """Create database tables for financial statements"""
        cursor = self.conn.cursor()
        
        # Balance Sheet table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS balance_sheet (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                period_end_date DATE NOT NULL,
                cash_and_equivalents REAL DEFAULT 0,
                accounts_receivable REAL DEFAULT 0,
                inventory REAL DEFAULT 0,
                total_current_assets REAL DEFAULT 0,
                property_plant_equipment REAL DEFAULT 0,
                total_assets REAL DEFAULT 0,
                accounts_payable REAL DEFAULT 0,
                short_term_debt REAL DEFAULT 0,
                total_current_liabilities REAL DEFAULT 0,
                long_term_debt REAL DEFAULT 0,
                total_liabilities REAL DEFAULT 0,
                stockholders_equity REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Income Statement table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS income_statement (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                period_start_date DATE NOT NULL,
                period_end_date DATE NOT NULL,
                revenue REAL DEFAULT 0,
                cost_of_goods_sold REAL DEFAULT 0,
                gross_profit REAL DEFAULT 0,
                operating_expenses REAL DEFAULT 0,
                operating_income REAL DEFAULT 0,
                interest_expense REAL DEFAULT 0,
                income_before_tax REAL DEFAULT 0,
                tax_expense REAL DEFAULT 0,
                net_income REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Cash Flow Statement table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cash_flow_statement (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                period_start_date DATE NOT NULL,
                period_end_date DATE NOT NULL,
                net_income REAL DEFAULT 0,
                depreciation REAL DEFAULT 0,
                accounts_receivable_change REAL DEFAULT 0,
                inventory_change REAL DEFAULT 0,
                accounts_payable_change REAL DEFAULT 0,
                operating_cash_flow REAL DEFAULT 0,
                capital_expenditures REAL DEFAULT 0,
                investing_cash_flow REAL DEFAULT 0,
                debt_proceeds REAL DEFAULT 0,
                debt_repayment REAL DEFAULT 0,
                dividends_paid REAL DEFAULT 0,
                financing_cash_flow REAL DEFAULT 0,
                net_cash_flow REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def insert_balance_sheet(self, data: Dict[str, Any]) -> int:
        """Insert balance sheet data into database"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO balance_sheet (
                company_name, period_end_date, cash_and_equivalents, 
                accounts_receivable, inventory, total_current_assets,
                property_plant_equipment, total_assets, accounts_payable,
                short_term_debt, total_current_liabilities, long_term_debt,
                total_liabilities, stockholders_equity
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['company_name'], data['period_end_date'],
            data['cash_and_equivalents'], data['accounts_receivable'],
            data['inventory'], data['total_current_assets'],
            data['property_plant_equipment'], data['total_assets'],
            data['accounts_payable'], data['short_term_debt'],
            data['total_current_liabilities'], data['long_term_debt'],
            data['total_liabilities'], data['stockholders_equity']
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def insert_income_statement(self, data: Dict[str, Any]) -> int:
        """Insert income statement data into database"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO income_statement (
                company_name, period_start_date, period_end_date, revenue,
                cost_of_goods_sold, gross_profit, operating_expenses,
                operating_income, interest_expense, income_before_tax,
                tax_expense, net_income
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['company_name'], data['period_start_date'], data['period_end_date'],
            data['revenue'], data['cost_of_goods_sold'], data['gross_profit'],
            data['operating_expenses'], data['operating_income'],
            data['interest_expense'], data['income_before_tax'],
            data['tax_expense'], data['net_income']
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def insert_cash_flow_statement(self, data: Dict[str, Any]) -> int:
        """Insert cash flow statement data into database"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO cash_flow_statement (
                company_name, period_start_date, period_end_date, net_income,
                depreciation, accounts_receivable_change, inventory_change,
                accounts_payable_change, operating_cash_flow, capital_expenditures,
                investing_cash_flow, debt_proceeds, debt_repayment,
                dividends_paid, financing_cash_flow, net_cash_flow
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['company_name'], data['period_start_date'], data['period_end_date'],
            data['net_income'], data['depreciation'], data['accounts_receivable_change'],
            data['inventory_change'], data['accounts_payable_change'],
            data['operating_cash_flow'], data['capital_expenditures'],
            data['investing_cash_flow'], data['debt_proceeds'],
            data['debt_repayment'], data['dividends_paid'],
            data['financing_cash_flow'], data['net_cash_flow']
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def analyze_balance_sheet(self, company_name: str, period_end_date: str) -> Dict[str, float]:
        """Analyze balance sheet metrics"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM balance_sheet 
            WHERE company_name = ? AND period_end_date = ?
        ''', (company_name, period_end_date))
        
        row = cursor.fetchone()
        if not row:
            return {}
        
        columns = [desc[0] for desc in cursor.description]
        data = dict(zip(columns, row))
        
        # Calculate financial ratios
        metrics = {}
        
        # Liquidity ratios
        if data['total_current_liabilities'] > 0:
            metrics['current_ratio'] = data['total_current_assets'] / data['total_current_liabilities']
            metrics['quick_ratio'] = (data['cash_and_equivalents'] + data['accounts_receivable']) / data['total_current_liabilities']
        
        # Leverage ratios
        if data['total_assets'] > 0:
            metrics['debt_to_assets'] = data['total_liabilities'] / data['total_assets']
            metrics['equity_ratio'] = data['stockholders_equity'] / data['total_assets']
        
        if data['stockholders_equity'] > 0:
            metrics['debt_to_equity'] = data['total_liabilities'] / data['stockholders_equity']
        
        # Asset composition
        if data['total_assets'] > 0:
            metrics['current_assets_pct'] = data['total_current_assets'] / data['total_assets'] * 100
            metrics['ppe_pct'] = data['property_plant_equipment'] / data['total_assets'] * 100
        
        return metrics
    
    def analyze_income_statement(self, company_name: str, period_end_date: str) -> Dict[str, float]:
        """Analyze income statement metrics"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM income_statement 
            WHERE company_name = ? AND period_end_date = ?
        ''', (company_name, period_end_date))
        
        row = cursor.fetchone()
        if not row:
            return {}
        
        columns = [desc[0] for desc in cursor.description]
        data = dict(zip(columns, row))
        
        metrics = {}
        
        # Profitability ratios
        if data['revenue'] > 0:
            metrics['gross_margin'] = (data['gross_profit'] / data['revenue']) * 100
            metrics['operating_margin'] = (data['operating_income'] / data['revenue']) * 100
            metrics['net_margin'] = (data['net_income'] / data['revenue']) * 100
            metrics['cost_of_goods_sold_pct'] = (data['cost_of_goods_sold'] / data['revenue']) * 100
            metrics['operating_expenses_pct'] = (data['operating_expenses'] / data['revenue']) * 100
        
        # Tax rate
        if data['income_before_tax'] > 0:
            metrics['effective_tax_rate'] = (data['tax_expense'] / data['income_before_tax']) * 100
        
        return metrics
    
    def analyze_cash_flow_statement(self, company_name: str, period_end_date: str) -> Dict[str, float]:
        """Analyze cash flow statement metrics"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM cash_flow_statement 
            WHERE company_name = ? AND period_end_date = ?
        ''', (company_name, period_end_date))
        
        row = cursor.fetchone()
        if not row:
            return {}
        
        columns = [desc[0] for desc in cursor.description]
        data = dict(zip(columns, row))
        
        metrics = {}
        
        # Cash flow ratios
        if data['net_income'] > 0:
            metrics['operating_cf_to_net_income'] = data['operating_cash_flow'] / data['net_income']
        
        # Cash flow composition
        total_cf = abs(data['operating_cash_flow']) + abs(data['investing_cash_flow']) + abs(data['financing_cash_flow'])
        if total_cf > 0:
            metrics['operating_cf_pct'] = (data['operating_cash_flow'] / total_cf) * 100
            metrics['investing_cf_pct'] = (data['investing_cash_flow'] / total_cf) * 100
            metrics['financing_cf_pct'] = (data['financing_cash_flow'] / total_cf) * 100
        
        # Free cash flow
        metrics['free_cash_flow'] = data['operating_cash_flow'] - data['capital_expenditures']
        
        return metrics
    
    def get_comprehensive_analysis(self, company_name: str, period_end_date: str) -> Dict[str, Any]:
        """Get comprehensive financial analysis for a company"""
        analysis = {
            'company_name': company_name,
            'period_end_date': period_end_date,
            'balance_sheet_analysis': self.analyze_balance_sheet(company_name, period_end_date),
            'income_statement_analysis': self.analyze_income_statement(company_name, period_end_date),
            'cash_flow_analysis': self.analyze_cash_flow_statement(company_name, period_end_date)
        }
        return analysis
    
    def close(self):
        """Close database connection"""
        self.conn.close()
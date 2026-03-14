"""
Excel Service
Handles import/export of data to/from Excel files
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from io import BytesIO
import xlsxwriter
from datetime import datetime


class ExcelService:
    """Service for Excel operations"""

    @staticmethod
    def export_allocations_to_excel(allocations: List[Dict[str, Any]],
                                    goal_info: Dict[str, Any],
                                    summary: Dict[str, Any]) -> BytesIO:
        """
        Export goal allocations to Excel file with formatting

        Args:
            allocations: List of allocation dictionaries
            goal_info: Goal information
            summary: Summary statistics

        Returns:
            BytesIO object containing Excel file
        """
        output = BytesIO()

        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            workbook = writer.book

            # Formats
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1,
                'align': 'center',
                'valign': 'vcenter'
            })

            currency_format = workbook.add_format({
                'num_format': 'R$ #,##0.00',
                'border': 1
            })

            percent_format = workbook.add_format({
                'num_format': '0.00%',
                'border': 1
            })

            number_format = workbook.add_format({
                'num_format': '#,##0.00',
                'border': 1
            })

            # Goal Information Sheet
            info_sheet = workbook.add_worksheet('Goal Information')
            info_sheet.write('A1', 'Goal Details', header_format)
            info_sheet.write('A2', 'Goal Name:')
            info_sheet.write('B2', goal_info.get('name', ''))
            info_sheet.write('A3', 'Description:')
            info_sheet.write('B3', goal_info.get('description', ''))
            info_sheet.write('A4', 'Target Value:')
            info_sheet.write('B4', goal_info.get('target_value', 0), currency_format)
            info_sheet.write('A5', 'Unit:')
            info_sheet.write('B5', goal_info.get('unit', ''))
            info_sheet.write('A6', 'Start Date:')
            info_sheet.write('B6', str(goal_info.get('start_date', '')))
            info_sheet.write('A7', 'End Date:')
            info_sheet.write('B7', str(goal_info.get('end_date', '')))

            info_sheet.set_column('A:A', 20)
            info_sheet.set_column('B:B', 30)

            # Allocations Sheet
            df_allocations = pd.DataFrame(allocations)
            df_allocations.to_excel(writer, sheet_name='Allocations', index=False, startrow=1)

            alloc_sheet = writer.sheets['Allocations']

            for col_num, value in enumerate(df_allocations.columns.values):
                alloc_sheet.write(0, col_num, value, header_format)

            alloc_sheet.set_column('A:A', 12)
            alloc_sheet.set_column('B:C', 15)
            alloc_sheet.set_column('D:D', 20)
            alloc_sheet.set_column('E:E', 20)
            alloc_sheet.set_column('F:F', 15)

            # Summary Sheet
            summary_sheet = workbook.add_worksheet('Summary')
            summary_sheet.write('A1', 'Allocation Summary', header_format)

            row = 2
            for key, value in summary.items():
                summary_sheet.write(f'A{row}', key.replace('_', ' ').title())
                if isinstance(value, (int, float)):
                    if 'percentage' in key.lower():
                        summary_sheet.write(f'B{row}', value / 100, percent_format)
                    elif 'value' in key.lower() or 'allocated' in key.lower() or 'variance' in key.lower():
                        summary_sheet.write(f'B{row}', value, currency_format)
                    else:
                        summary_sheet.write(f'B{row}', value, number_format)
                else:
                    summary_sheet.write(f'B{row}', str(value))
                row += 1

            summary_sheet.set_column('A:A', 25)
            summary_sheet.set_column('B:B', 20)

        output.seek(0)
        return output

    @staticmethod
    def import_entities_from_excel(file_content: bytes) -> List[Dict[str, Any]]:
        """
        Import entities from Excel file

        Args:
            file_content: Excel file content as bytes

        Returns:
            List of entity dictionaries
        """
        df = pd.read_excel(BytesIO(file_content))

        required_columns = ['id', 'name']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"Missing required column: {col}")

        entities = df.to_dict('records')

        for entity in entities:
            for key, value in entity.items():
                if pd.isna(value):
                    entity[key] = None

        return entities

    @staticmethod
    def export_metrics_to_excel(metrics: List[Dict[str, Any]]) -> BytesIO:
        """
        Export metrics to Excel with analysis

        Args:
            metrics: List of metrics dictionaries

        Returns:
            BytesIO object containing Excel file
        """
        output = BytesIO()
        df = pd.DataFrame(metrics)

        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            workbook = writer.book

            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1,
                'align': 'center'
            })

            df.to_excel(writer, sheet_name='Metrics', index=False, startrow=1)

            worksheet = writer.sheets['Metrics']

            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)

            worksheet.autofit()

            if 'value' in df.columns:
                stats_sheet = workbook.add_worksheet('Statistics')
                stats = df['value'].describe()

                stats_sheet.write('A1', 'Metric Statistics', header_format)
                for idx, (stat, value) in enumerate(stats.items(), start=2):
                    stats_sheet.write(f'A{idx}', stat)
                    stats_sheet.write(f'B{idx}', value)

        output.seek(0)
        return output

    @staticmethod
    def create_template_excel(template_type: str) -> BytesIO:
        """
        Create Excel template for data import

        Args:
            template_type: Type of template (entities, metrics, goals)

        Returns:
            BytesIO object containing template Excel file
        """
        output = BytesIO()

        templates = {
            'entities': {
                'columns': ['id', 'name', 'code', 'capacity', 'weight', 'description'],
                'sample_data': [
                    [101, 'Sales North', 'SN', 1.2, 0.30, 'Northern region sales'],
                    [102, 'Sales South', 'SS', 1.0, 0.25, 'Southern region sales'],
                    [103, 'Sales East', 'SE', 0.9, 0.25, 'Eastern region sales'],
                    [104, 'Sales West', 'SW', 0.8, 0.20, 'Western region sales']
                ]
            },
            'metrics': {
                'columns': ['entity_id', 'entity_name', 'metric_name', 'value', 'unit', 'period_start', 'period_end'],
                'sample_data': [
                    [101, 'Sales North', 'Monthly Sales', 85000, 'BRL', '2024-01-01', '2024-01-31'],
                    [102, 'Sales South', 'Monthly Sales', 75000, 'BRL', '2024-01-01', '2024-01-31']
                ]
            },
            'goals': {
                'columns': ['name', 'description', 'target_value', 'unit', 'start_date', 'end_date'],
                'sample_data': [
                    ['Annual Sales', 'Total sales target', 1000000, 'BRL', '2024-01-01', '2024-12-31']
                ]
            }
        }

        template = templates.get(template_type, templates['entities'])

        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            workbook = writer.book
            worksheet = workbook.add_worksheet('Data')

            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1,
                'align': 'center'
            })

            for col_num, column in enumerate(template['columns']):
                worksheet.write(0, col_num, column, header_format)

            for row_num, row_data in enumerate(template['sample_data'], start=1):
                for col_num, cell_value in enumerate(row_data):
                    worksheet.write(row_num, col_num, cell_value)

            worksheet.autofit()

        output.seek(0)
        return output

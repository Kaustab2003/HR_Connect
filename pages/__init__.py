"""
Pages module for HR Connect Pro+
This module contains all the page components for the application.
"""

# Import page modules using importlib to handle numeric prefixes
import importlib
import os

# Get the directory of this file
_pages_dir = os.path.dirname(os.path.abspath(__file__))

# Import each page module
page_1_Admin_Dashboard = importlib.import_module('pages.1_Admin_Dashboard')
page_2_Employee_Management = importlib.import_module('pages.2_Employee_Management')
page_3_Leave_Management = importlib.import_module('pages.3_Leave_Management')
page_4_Attendance = importlib.import_module('pages.4_Attendance')
page_5_Payroll = importlib.import_module('pages.5_Payroll')
page_6_Documents = importlib.import_module('pages.6_Documents')

__all__ = [
    'page_1_Admin_Dashboard',
    'page_2_Employee_Management',
    'page_3_Leave_Management',
    'page_4_Attendance',
    'page_5_Payroll',
    'page_6_Documents',
]


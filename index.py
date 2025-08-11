"""
Replit deployment entry point - simplified approach
"""
import os
os.environ.setdefault('PORT', '5000')

# Direct execution of the main application
exec(open('main.py').read())
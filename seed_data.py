"""Seed the database with an initial admin user and sample data."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.services.auth_service import AuthService


def seed():
    app = create_app()

    with app.app_context():
        # Create admin user if not exists
        existing = app.auth_service.store.find_by_field('users', 'email', 'admin@lmsplus.com')
        if existing:
            print('Admin user already exists. Skipping.')
            return

        user, errors = app.auth_service.create_user(
            data={
                'email': 'admin@lmsplus.com',
                'name': 'Admin User',
                'role': 'admin',
            },
            password='admin123',
        )
        if errors:
            print(f'Error creating admin: {errors}')
            return

        print(f'Admin user created: admin@lmsplus.com / admin123')
        print(f'User ID: {user["id"]}')

        # Create a sample enterprise
        enterprise, errors = app.enterprise_service.create({
            'name': 'Acme Corp',
            'contact_email': 'hr@acme.com',
            'contact_phone': '+1-555-0100',
            'address': '123 Main St, San Francisco, CA',
            'plan': 'premium',
            'plan_details': {
                'max_employees': 50,
                'max_sessions_per_month': 20,
                'start_date': '2026-01-01',
                'end_date': '2026-12-31',
            },
        })
        if enterprise:
            print(f'Sample enterprise created: {enterprise["name"]}')

            # Create sample employees
            emp1, _ = app.employee_service.create({
                'enterprise_id': enterprise['id'],
                'first_name': 'Jane',
                'last_name': 'Doe',
                'email': 'jane.doe@acme.com',
                'role_title': 'Senior Backend Engineer',
                'department': 'Engineering',
                'skills': ['python', 'aws', 'microservices'],
            })
            emp2, _ = app.employee_service.create({
                'enterprise_id': enterprise['id'],
                'first_name': 'John',
                'last_name': 'Smith',
                'email': 'john.smith@acme.com',
                'role_title': 'ML Engineer',
                'department': 'Data Science',
                'skills': ['python', 'tensorflow', 'llm'],
            })
            if emp1:
                print(f'  Employee: {emp1["first_name"]} {emp1["last_name"]}')
            if emp2:
                print(f'  Employee: {emp2["first_name"]} {emp2["last_name"]}')

            # Create a sample session
            employee_ids = []
            if emp1:
                employee_ids.append(emp1['id'])
            if emp2:
                employee_ids.append(emp2['id'])

            session, _ = app.session_service.create({
                'enterprise_id': enterprise['id'],
                'title': 'Introduction to LLM Fine-Tuning',
                'description': 'Hands-on workshop covering LoRA, QLoRA, and full fine-tuning approaches.',
                'topic_tags': ['llm', 'fine-tuning', 'ai'],
                'scheduled_date': '2026-03-01',
                'scheduled_time': '10:00',
                'duration_minutes': 120,
                'location': 'Zoom',
                'materials_url': '',
                'max_participants': 20,
                'assigned_employee_ids': employee_ids,
            })
            if session:
                print(f'  Session: {session["title"]}')

        print('\nSeed complete!')


if __name__ == '__main__':
    seed()

class DashboardService:
    def __init__(self, store):
        self.store = store

    def get_admin_stats(self) -> dict:
        enterprises = self.store.read_all('enterprises')
        employees = self.store.read_all('employees')
        sessions = self.store.read_all('sessions')
        progress = self.store.read_all('progress')

        upcoming = [s for s in sessions if s.get('status') == 'scheduled']
        completed = [s for s in sessions if s.get('status') == 'completed']

        return {
            'total_enterprises': len(enterprises),
            'total_employees': len(employees),
            'total_sessions': len(sessions),
            'upcoming_sessions': len(upcoming),
            'completed_sessions': len(completed),
            'total_progress_records': len(progress),
        }

    def get_enterprise_stats(self, enterprise_id: str) -> dict:
        employees = self.store.find_by_field('employees', 'enterprise_id', enterprise_id)
        sessions = self.store.find_by_field('sessions', 'enterprise_id', enterprise_id)
        progress = self.store.find_by_field('progress', 'enterprise_id', enterprise_id)

        upcoming = [s for s in sessions if s.get('status') == 'scheduled']

        return {
            'total_employees': len(employees),
            'total_sessions': len(sessions),
            'upcoming_sessions': len(upcoming),
            'total_progress_records': len(progress),
        }

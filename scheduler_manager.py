from apscheduler.schedulers.background import BackgroundScheduler


class SchedulerManager:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()

    def add_job(self, func, trigger='interval', **kwargs):
        return self.scheduler.add_job(func, trigger, **kwargs)
